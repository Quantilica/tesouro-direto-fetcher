"""Catálogo do Tesouro Direto: grupos do CKAN, apelidos e seleção dos CSVs.

O catálogo dos conjuntos é estático (seis datasets do portal de dados abertos) e a
lista de arquivos de cada conjunto vem do CKAN na execução. Os testes travam a
declaração dos grupos, os apelidos e o critério que decide o que é CSV a baixar,
sem rede.
"""

from __future__ import annotations

import pytest

from tesouro_direto_fetcher import plugin
from tesouro_direto_fetcher.constants import (
    DATASET_BUYBACKS,
    DATASET_INVESTORS,
    DATASET_MINT_STOCK,
    DATASET_OPERATIONS,
    DATASET_PRICES_RATES,
    DATASET_SALES,
)

_DATASETS = {
    DATASET_PRICES_RATES,
    DATASET_OPERATIONS,
    DATASET_INVESTORS,
    DATASET_MINT_STOCK,
    DATASET_BUYBACKS,
    DATASET_SALES,
}


def test_groups_tem_os_seis_datasets_do_portal() -> None:
    assert set(plugin.GROUPS) == _DATASETS
    for dataset_id, info in plugin.GROUPS.items():
        assert info["name"], f"{dataset_id}: grupo sem nome"


def test_apelidos_apontam_para_grupos_conhecidos() -> None:
    for alias, destinos in plugin.GROUP_ALIASES.items():
        assert destinos, f"{alias}: apelido vazio"
        assert set(destinos) <= set(plugin.GROUPS), alias


def test_apelido_all_cobre_todos_os_grupos() -> None:
    assert set(plugin.GROUP_ALIASES["all"]) == set(plugin.GROUPS)


@pytest.mark.parametrize(
    "resource",
    [
        {"name": "a", "url": "https://x/a.csv", "format": "CSV"},
        {"name": "b", "url": "https://x/b.csv", "format": "csv"},
        {"name": "c", "url": "https://x/c.csv", "format": "TEXT/CSV"},
        {"name": "d", "url": "https://x/d.csv"},
        {"name": "e", "url": "https://x/e.csv?token=1", "format": ""},
    ],
)
def test_csv_e_selecionado(resource: dict[str, object]) -> None:
    assert plugin.is_csv_resource(resource)


@pytest.mark.parametrize(
    "resource",
    [
        {"name": "a", "url": "https://x/a.pdf", "format": "PDF"},
        {"name": "b", "url": "https://x/b.csv", "format": "PDF"},
        {"name": "c", "url": "https://x/c.zip", "format": "ZIP"},
        {"name": "d", "url": "https://x/d.pdf"},
        {"name": "e"},
    ],
)
def test_o_que_nao_e_csv_e_ignorado(resource: dict[str, object]) -> None:
    assert not plugin.is_csv_resource(resource)


def test_list_datasets_monta_entradas_do_ckan(monkeypatch) -> None:
    """Cada recurso CSV vira entrada com id, url, ext e grupo; o resto é ignorado."""

    class _Ckan:
        def __init__(self, *_args, **_kwargs) -> None:
            pass

        def package_show(self, _group: str):
            return {
                "resources": [
                    {
                        "name": "Vendas",
                        "url": "https://x/vendas.csv",
                        "format": "CSV",
                    },
                    {"name": "Dicionário", "url": "https://x/dic.pdf", "format": "PDF"},
                ]
            }

    monkeypatch.setattr("quantilica.core.ckan.CkanClient", _Ckan)

    entradas = plugin.list_datasets(DATASET_SALES)

    assert entradas == [
        {
            "id": "Vendas",
            "url": "https://x/vendas.csv",
            "ext": "csv",
            "group": DATASET_SALES,
            "ckan_resource": {
                "name": "Vendas",
                "url": "https://x/vendas.csv",
                "format": "CSV",
            },
        }
    ]
