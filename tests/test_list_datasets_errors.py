"""``list_datasets`` não pode engolir falhas do CKAN (sync saía 0 sem baixar nada)."""

from __future__ import annotations

import logging

import pytest
from quantilica.core.exceptions import CkanError

from tesouro_direto_fetcher import plugin


class _FailingCkan:
    def __init__(self, *_a, **_k) -> None:
        pass

    def package_show(self, _group: str):
        raise CkanError("CKAN request failed for package_show: connection reset")


class _OkCkan:
    def __init__(self, *_a, **_k) -> None:
        pass

    def package_show(self, _group: str):
        return {
            "resources": [
                {"name": "a", "url": "https://x/a.csv", "format": "CSV"},
                {"name": "b", "url": "https://x/b.pdf", "format": "PDF"},
            ]
        }


def test_falha_do_ckan_propaga_e_registra(monkeypatch, caplog) -> None:
    monkeypatch.setattr("quantilica.core.ckan.CkanClient", _FailingCkan)
    with caplog.at_level(logging.ERROR), pytest.raises(CkanError, match="reset"):
        plugin.list_datasets("vendas-do-tesouro-direto")
    assert any("vendas-do-tesouro-direto" in r.getMessage() for r in caplog.records)


def test_lista_apenas_csv(monkeypatch) -> None:
    monkeypatch.setattr("quantilica.core.ckan.CkanClient", _OkCkan)
    entries = plugin.list_datasets("g")
    assert [e["id"] for e in entries] == ["a"]


def _ckan_com(resources: list[dict]):
    class _Ckan:
        def __init__(self, *_a, **_k) -> None:
            pass

        def package_show(self, _group: str):
            return {"resources": resources}

    return _Ckan


def _lista(monkeypatch, resources: list[dict]) -> list[dict]:
    monkeypatch.setattr("quantilica.core.ckan.CkanClient", _ckan_com(resources))
    return plugin.list_datasets("g")


def test_formato_sem_diferenciar_maiusculas_nem_espacos(monkeypatch) -> None:
    entries = _lista(
        monkeypatch,
        [
            {"name": "a", "url": "https://x/a", "format": "csv"},
            {"name": "b", "url": "https://x/b", "format": " Csv "},
            {"name": "c", "url": "https://x/c", "format": "text/csv"},
        ],
    )
    assert [e["id"] for e in entries] == ["a", "b", "c"]


def test_formato_none_ou_ausente_nao_levanta_e_cai_na_extensao(monkeypatch) -> None:
    entries = _lista(
        monkeypatch,
        [
            {"name": "a", "url": "https://x/a.csv", "format": None},
            {"name": "b", "url": "https://x/b.CSV?download=1"},  # sem a chave format
            {"name": "c", "url": "https://x/c", "format": None},  # sem como saber
        ],
    )
    assert [e["id"] for e in entries] == ["a", "b"]


def test_extensao_csv_so_vale_com_rotulo_vazio(monkeypatch, caplog) -> None:
    with caplog.at_level(logging.WARNING):
        entries = _lista(
            monkeypatch,
            [
                {"name": "a", "url": "https://x/a.csv", "format": ""},
                # rótulo de outro formato: o .csv da URL não vale (dicionário)
                {"name": "dic", "url": "https://x/dicionario.csv", "format": "XLSX"},
                {"name": "meta", "url": "https://x/metadados.csv", "format": "DADOS"},
            ],
        )
    assert [e["id"] for e in entries] == ["a"]
    assert entries[0]["ext"] == "csv"
    (aviso,) = [r.getMessage() for r in caplog.records if r.levelno >= logging.WARNING]
    assert "metadados.csv" in aviso and "dicionario.csv" in aviso  # ignorados, avisados


def test_arquivos_compactados_ignorados_vao_a_info(monkeypatch, caplog) -> None:
    with caplog.at_level(logging.INFO):
        entries = _lista(
            monkeypatch,
            [
                {"name": "a", "url": "https://x/a.csv", "format": "CSV"},
                {"name": "base completa", "url": "https://x/b.gz", "format": "GZ"},
                {"name": "z", "url": "https://x/z.7z", "format": "7z"},
                {"name": "t", "url": "https://x/t.tar", "format": "TAR"},
                {"name": "g", "url": "https://x/g.gz", "format": "gzip"},
            ],
        )
    assert [e["id"] for e in entries] == ["a"]
    logs = [(r.levelno, r.getMessage()) for r in caplog.records]
    assert not [m for lvl, m in logs if lvl >= logging.WARNING]
    assert any("base completa" in m and lvl == logging.INFO for lvl, m in logs)


def test_documentacao_ignorada_vai_a_info_sem_warning(monkeypatch, caplog) -> None:
    with caplog.at_level(logging.INFO):
        entries = _lista(
            monkeypatch,
            [
                {"name": "a", "url": "https://x/a.csv", "format": "CSV"},
                {"name": "dicionario", "url": "https://x/d.pdf", "format": "PDF"},
            ],
        )
    assert [e["id"] for e in entries] == ["a"]
    logs = [(r.levelno, r.getMessage()) for r in caplog.records]
    assert not [m for lvl, m in logs if lvl >= logging.WARNING]
    assert any("dicionario" in m and lvl == logging.INFO for lvl, m in logs)


def test_recurso_de_rotulo_desconhecido_ignorado_avisa(monkeypatch, caplog) -> None:
    with caplog.at_level(logging.WARNING):
        entries = _lista(
            monkeypatch,
            [
                {"name": "a", "url": "https://x/a.csv", "format": "CSV"},
                {"name": "b", "url": "https://x/b", "format": "DADOS"},
            ],
        )
    assert [e["id"] for e in entries] == ["a"]
    (aviso,) = [r.getMessage() for r in caplog.records if r.levelno >= logging.WARNING]
    assert "b" in aviso and "DADOS" in aviso and "https://x/b" in aviso


def test_nenhum_csv_com_recursos_avisa_os_formatos_vistos(monkeypatch, caplog) -> None:
    with caplog.at_level(logging.WARNING):
        entries = _lista(
            monkeypatch,
            [{"name": "a", "url": "https://x/a", "format": "PDF"}],
        )
    assert entries == []
    (aviso,) = [r.getMessage() for r in caplog.records if r.levelno >= logging.WARNING]
    assert "0 CSV selecionado" in aviso and "'PDF'" in aviso


def test_recurso_sem_url_e_ignorado_com_aviso(monkeypatch, caplog) -> None:
    with caplog.at_level(logging.WARNING):
        entries = _lista(monkeypatch, [{"name": "a", "format": "CSV"}])
    assert entries == []
    assert any(
        "Grupo g" in r.getMessage() and "'CSV'" in r.getMessage()
        for r in caplog.records
        if r.levelno >= logging.WARNING
    )
