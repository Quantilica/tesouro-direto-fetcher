"""Tests for the typed Parquet of the Tesouro Direto lake (column contracts)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from importlib import resources
from pathlib import Path

import pytest

pytest.importorskip("quantilica.analytics.lake")
pytest.importorskip("duckdb")

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
from quantilica.analytics.lake import check_dataset  # noqa: E402
from quantilica.analytics.lake_nomes import (  # noqa: E402
    nome_conforma,
    tipo_logico_de_arrow,
    tipos_logicos_esperados,
)
from quantilica.analytics.schema import DataContract  # noqa: E402

from tesouro_direto_fetcher.lake import (  # noqa: E402
    SOURCE_ID,
    SPECS,
    contrato,
    converter,
)

DATE = "date32[day]"

# Contratos que subiram de versão; os demais seguem em 2.
CONTRACT_VERSION = {"estoque-do-tesouro-direto": 3}
DEC2 = "decimal128(18, 2)"
DEC6 = "decimal128(18, 6)"


@dataclass(frozen=True)
class Case:
    """A synthetic raw CSV that mirrors the real one, and the Parquet it must give."""

    dataset_id: str
    raw_dir: str
    file_name: str
    header: str
    rows: tuple[str, ...]
    schema: dict[str, str]
    first_row: dict[str, object]

    @property
    def csv(self) -> str:
        return "\n".join((self.header, *self.rows)) + "\n"


RESGATES = "resgates-do-tesouro-direto"

CASES = (
    Case(
        dataset_id="investidores-do-tesouro-direto",
        raw_dir="investidores-do-tesouro-direto",
        file_name="investidores-do-tesouro-direto-de-2018@20261205T133345.csv",
        header=(
            "Codigo do Investidor;Data de Adesao;Estado Civil;Genero;Profissao;"
            "Idade;UF do Investidor;Cidade do Investidor;Pais do Investidor;"
            "Situacao da Conta;Operou 12 Meses"
        ),
        rows=(
            "23360;02/08/2018;Desquitado(a);M;ENGENHEIRO;058;SP;SAO PAULO;BRASIL;A;N",
            "23364;05/10/2018;Solteiro(a);F;OUTROS;007;  ;;BRASIL;D;S",
            "23373;01/01/1900;Nao se aplica;N;Nao se aplica;000;RJ;NITEROI;BRASIL;A;N",
        ),
        schema={
            "codigo_investidor": "string",
            "data_adesao": DATE,
            "estado_civil": "string",
            "sexo": "string",
            "profissao": "string",
            "idade_investidor": "int32",
            "sigla_uf": "string",
            "nome_municipio": "string",
            "nome_pais": "string",
            "conta_ativa": "bool",
            "operou_ultimos_12_meses": "bool",
        },
        first_row={
            "codigo_investidor": "23360",
            "data_adesao": date(2018, 8, 2),
            "idade_investidor": 58,
            "sigla_uf": "SP",
            "conta_ativa": True,
            "operou_ultimos_12_meses": False,
        },
    ),
    Case(
        dataset_id="operacoes-do-tesouro-direto",
        raw_dir="operacoes-do-tesouro-direto",
        file_name="operacoes-do-tesouro-direto-de-2014@20261006T000000.csv",
        header=(
            "Codigo do Investidor;Data da Operacao;Tipo Titulo;Vencimento do Titulo;"
            "Quantidade;Valor do Titulo;Valor da Operacao;Tipo da Operacao;"
            "Canal da Operacao"
        ),
        rows=(
            "321583;30/01/2014;Tesouro Selic;07/03/2017;0,20;5938,88;1187,77;V;H",
            "321965;07/01/2014;Tesouro Prefixado com Juros Semestrais;01/01/2023;"
            "2,80;846,48;2370,14;C;S",
        ),
        schema={
            "codigo_investidor": "string",
            "data_operacao": DATE,
            "tipo_titulo": "string",
            "data_vencimento_titulo": DATE,
            "quantidade_titulos": DEC2,
            "valor_unitario_titulo": DEC2,
            "valor_operacao": DEC2,
            "tipo_operacao": "string",
            "canal_operacao": "string",
        },
        first_row={
            "data_operacao": date(2014, 1, 30),
            "data_vencimento_titulo": date(2017, 3, 7),
            "quantidade_titulos": Decimal("0.20"),
            "valor_unitario_titulo": Decimal("5938.88"),
            "valor_operacao": Decimal("1187.77"),
            "tipo_operacao": "V",
        },
    ),
    Case(
        dataset_id="estoque-do-tesouro-direto",
        raw_dir="estoque-do-tesouro-direto",
        file_name="estoque-do-tesouro-direto@20261116T102016.csv",
        header=(
            "Tipo Titulo;Vencimento do Titulo;Mes Estoque;PU;Quantidade;Valor Estoque"
        ),
        rows=(
            "Tesouro IPCA+;15/05/2035;07/2021;1783,099231;5212179,92;9293834007,18",
            "Tesouro Selic;01/03/2027;08/2021;10698,130000;1,00;10698,13",
        ),
        schema={
            "tipo_titulo": "string",
            "data_vencimento_titulo": DATE,
            "competencia": DATE,
            "valor_unitario_titulo": DEC6,
            "quantidade_titulos": DEC2,
            "valor_estoque": DEC2,
        },
        first_row={
            "data_vencimento_titulo": date(2035, 5, 15),
            "competencia": date(2021, 7, 1),
            "valor_unitario_titulo": Decimal("1783.099231"),
            "quantidade_titulos": Decimal("5212179.92"),
            "valor_estoque": Decimal("9293834007.18"),
        },
    ),
    Case(
        dataset_id="taxas-dos-titulos-ofertados-pelo-tesouro-direto",
        raw_dir="taxas-dos-titulos-ofertados-pelo-tesouro-direto",
        file_name="taxas-dos-titulos-ofertados-pelo-tesouro-direto@20261216T102115.csv",
        header=(
            "Tipo Titulo;Data Vencimento;Data Base;Taxa Compra Manha;"
            "Taxa Venda Manha;PU Compra Manha;PU Venda Manha;PU Base Manha"
        ),
        rows=(
            "Tesouro Selic;01/03/2031;15/12/2026;0,11;0,12;20428,31;20409,28;20409,28",
            "Tesouro IPCA+;15/08/2030;15/12/2026;-0,05;7,89;3010,00;3002,15;3002,15",
        ),
        schema={
            "tipo_titulo": "string",
            "data_vencimento_titulo": DATE,
            "data_base": DATE,
            "percentual_taxa_compra_manha": "double",
            "percentual_taxa_venda_manha": "double",
            "valor_unitario_compra_manha": DEC2,
            "valor_unitario_venda_manha": DEC2,
            "valor_unitario_base_manha": DEC2,
        },
        first_row={
            "data_base": date(2026, 12, 15),
            "percentual_taxa_compra_manha": 0.11,
            "valor_unitario_compra_manha": Decimal("20428.31"),
        },
    ),
    Case(
        dataset_id="vendas-do-tesouro-direto",
        raw_dir="vendas-do-tesouro-direto",
        file_name="vendas-do-tesouro-direto@20261216T102113.csv",
        header=(
            "Tipo Titulo;Vencimento do Titulo;Data de Liquidacao da Venda;PU;"
            "Quantidade;Valor"
        ),
        rows=(
            "Tesouro Educa+;15/12/2032;21/10/2025;3205,647396;137,52;440840,62",
            "Tesouro Selic;01/03/2031;21/10/2025;17508,410757;5219,96;91393203,81",
        ),
        schema={
            "tipo_titulo": "string",
            "data_vencimento_titulo": DATE,
            "data_liquidacao_venda": DATE,
            "valor_unitario_titulo": DEC6,
            "quantidade_titulos": DEC2,
            "valor_venda": DEC2,
        },
        first_row={
            "data_liquidacao_venda": date(2025, 10, 21),
            "valor_unitario_titulo": Decimal("3205.647396"),
            "quantidade_titulos": Decimal("137.52"),
            "valor_venda": Decimal("440840.62"),
        },
    ),
    Case(
        dataset_id="vencimentos-do-tesouro-direto",
        raw_dir=RESGATES,
        file_name="vencimentos-do-tesouro-direto@20261216T102110.csv",
        header="Tipo Titulo;Vencimento do Titulo;Data Resgate;PU;Quantidade;Valor",
        rows=(
            "Tesouro Prefixado;04/01/2005;04/01/2005;1000,000000;24714,00;24714000,00",
            "Tesouro Selic;16/02/2005;16/02/2005;2205,900143;8632,40;19042212,39",
        ),
        schema={
            "tipo_titulo": "string",
            "data_vencimento_titulo": DATE,
            "data_resgate": DATE,
            "valor_unitario_titulo": DEC6,
            "quantidade_titulos": DEC2,
            "valor_resgate": DEC2,
        },
        first_row={
            "data_resgate": date(2005, 1, 4),
            "valor_unitario_titulo": Decimal("1000.000000"),
            "valor_resgate": Decimal("24714000.00"),
        },
    ),
    Case(
        dataset_id="pagamento-de-cupom-de-juros-do-tesouro-direto",
        raw_dir=RESGATES,
        file_name="pagamento-de-cupom-de-juros-do-tesouro-direto@20261211T102103.csv",
        header="Tipo Titulo;Vencimento do Titulo;Data Resgate;PU;Quantidade;Valor",
        rows=(
            "Tesouro IGPM+ com Juros Semestrais;01/12/2006;01/12/2005;53,903964;"
            "127,20;6856,58",
            "Tesouro IGPM+ com Juros Semestrais;01/12/2005;01/12/2005;53,903964;"
            "40179,80;2165850,50",
        ),
        schema={
            "tipo_titulo": "string",
            "data_vencimento_titulo": DATE,
            "data_resgate": DATE,
            "valor_unitario_titulo": DEC6,
            "quantidade_titulos": DEC2,
            "valor_resgate": DEC2,
        },
        first_row={
            "data_vencimento_titulo": date(2006, 12, 1),
            "valor_unitario_titulo": Decimal("53.903964"),
            "valor_resgate": Decimal("6856.58"),
        },
    ),
    Case(
        dataset_id="recompras-do-tesouro-direto",
        raw_dir=RESGATES,
        file_name="recompras-do-tesouro-direto@20261216T102107.csv",
        header="Tipo Titulo;Vencimento do Titulo;Data Resgate;Quantidade;Valor",
        rows=(
            "Tesouro Prefixado;01/01/2028;23/02/2026;4708,08;3778414,43",
            "Tesouro Educa+;15/12/2040;14/12/2023;0,54;1019,84",
        ),
        schema={
            "tipo_titulo": "string",
            "data_vencimento_titulo": DATE,
            "data_resgate": DATE,
            "quantidade_titulos": DEC2,
            "valor_resgate": DEC2,
        },
        first_row={
            "data_resgate": date(2026, 2, 23),
            "quantidade_titulos": Decimal("4708.08"),
            "valor_resgate": Decimal("3778414.43"),
        },
    ),
)
CASE_IDS = [case.dataset_id for case in CASES]


def _periodo(dataset_id: str, file_name: str) -> str | None:
    """The ``periodo`` partition of the file, when the dataset is partitioned."""
    if not SPECS[dataset_id].partitioned:
        return None
    return "2018" if "2018" in file_name else "2014"


def _write_raw(root: Path, case: Case, *, csv: str | None = None) -> None:
    path = root / case.raw_dir / case.file_name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(csv if csv is not None else case.csv, encoding="utf-8")


def _parquets(lake: Path, dataset_id: str) -> list[Path]:
    return sorted((lake / SOURCE_ID / dataset_id).rglob("*.parquet"))


def _convert(tmp_path: Path, case: Case, *, csv: str | None = None):
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _write_raw(raw, case, csv=csv)
    result = converter.convert(raw, lake, datasets=[case.dataset_id])
    return result, lake


# --- contracts packaged with the fetcher ----------------------------------------------


def test_cases_cover_every_dataset() -> None:
    assert set(CASE_IDS) == set(SPECS)
    assert len(CASES) == 8


@pytest.mark.parametrize("dataset_id", list(SPECS))
def test_contract_is_packaged_and_found_by_importlib_resources(
    dataset_id: str,
) -> None:
    resource = (
        resources.files("tesouro_direto_fetcher")
        / "contratos"
        / f"{dataset_id}.columns.toml"
    )
    assert resource.is_file()

    contract = contrato(dataset_id)

    assert isinstance(contract, DataContract)
    assert contract.dataset_id == dataset_id
    assert contract.version == CONTRACT_VERSION.get(dataset_id, 2)
    assert contract.conformado
    assert contract.colunas_extras == "erro"
    assert contrato(dataset_id) is contract  # cached


def test_every_packaged_contract_belongs_to_a_dataset() -> None:
    folder = resources.files("tesouro_direto_fetcher") / "contratos"
    names = {
        item.name.removesuffix(".columns.toml")
        for item in folder.iterdir()
        if item.name.endswith(".columns.toml")
    }
    assert names == set(SPECS)


def test_missing_contract_is_an_error() -> None:
    with pytest.raises(FileNotFoundError, match="nao-existe"):
        contrato("nao-existe")


@pytest.mark.parametrize("dataset_id", list(SPECS))
def test_contract_definition_names_and_descriptions(dataset_id: str) -> None:
    contract = contrato(dataset_id)

    contract.check_definition()
    for f in contract.fields:
        assert f.description, f"{dataset_id}.{f.name} sem descricao"
        assert f.nome_na_fonte, f"{dataset_id}.{f.name} sem nome_na_fonte"
        assert nome_conforma(f.name), f"{dataset_id}.{f.name} fora do padrão"
        # A descrição vai para os docs: frase com ponto final.
        assert f.description.rstrip().endswith("."), f"{dataset_id}.{f.name}"
        if f.tipo and f.tipo.startswith(("decimal", "float", "int")):
            assert f.unidade or f.name.startswith("idade_")


@pytest.mark.parametrize("dataset_id", list(SPECS))
def test_contract_survives_a_toml_round_trip(dataset_id: str) -> None:
    contract = contrato(dataset_id)

    again = DataContract.from_toml(contract.to_toml())

    assert again.sha256() == contract.sha256()
    assert [f.name for f in again.fields] == [f.name for f in contract.fields]


# --- one conversion per dataset -------------------------------------------------------


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_dataset_is_converted_with_names_and_types_of_the_contract(
    case: Case, tmp_path: Path
) -> None:
    result, lake = _convert(tmp_path, case)

    assert (result.converted, result.skipped, result.errors) == (1, 0, [])
    [parquet] = _parquets(lake, case.dataset_id)
    schema = pq.read_schema(parquet)
    assert {f.name: str(f.type) for f in schema} == case.schema
    # Ordem das colunas = ordem do contrato.
    assert schema.names == [f.name for f in contrato(case.dataset_id).fields]
    for f in schema:
        assert not pa.types.is_large_string(f.type), f.name
        assert not pa.types.is_null(f.type), f.name
        assert not pa.types.is_dictionary(f.type), f.name
        expected = tipos_logicos_esperados(f.name)
        if expected is not None:
            assert tipo_logico_de_arrow(str(f.type)) in expected, f.name
    assert check_dataset(lake / SOURCE_ID / case.dataset_id) == []


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_dataset_values_are_parsed(case: Case, tmp_path: Path) -> None:
    _, lake = _convert(tmp_path, case)

    [parquet] = _parquets(lake, case.dataset_id)
    table = pq.read_table(parquet)
    assert table.num_rows == len(case.rows)
    first = {name: table.column(name)[0].as_py() for name in table.schema.names}
    for name, expected in case.first_row.items():
        assert first[name] == expected, name


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_footer_records_schema_contract_and_converter(
    case: Case, tmp_path: Path
) -> None:
    _, lake = _convert(tmp_path, case)

    [parquet] = _parquets(lake, case.dataset_id)
    meta = {
        k.decode(): v.decode()
        for k, v in (pq.read_schema(parquet).metadata or {}).items()
    }
    assert meta["quantilica.schema_version"] == "2"
    assert meta["quantilica.contract.version"] == str(
        CONTRACT_VERSION.get(case.dataset_id, 2)
    )
    assert meta["quantilica.contract.id"] == case.dataset_id
    assert meta["quantilica.source_id"] == SOURCE_ID
    assert meta["quantilica.dataset_id"] == case.dataset_id
    assert meta["quantilica.contract.sha256"] == contrato(case.dataset_id).sha256()
    assert "tesouro-direto-fetcher" in meta["quantilica.converter"]
    assert "quantilica.cast_nulls" not in meta or not json.loads(
        meta["quantilica.cast_nulls"]
    )
    descriptor = json.loads(
        (lake / SOURCE_ID / case.dataset_id / "_dataset.json").read_text()
    )
    assert descriptor["schema_version"] == 2
    assert descriptor["contract_version"] == CONTRACT_VERSION.get(case.dataset_id, 2)
    assert descriptor["dataset_id"] == case.dataset_id


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_raw_header_with_accents_and_other_case_still_matches(
    case: Case, tmp_path: Path
) -> None:
    header = (
        case.header.replace("Codigo", "CÓDIGO")
        .replace("Operacao", "Operação")
        .replace("Situacao", "SITUAÇÃO")
        .replace("Liquidacao", "Liquidação")
        .upper()
    )

    result, lake = _convert(tmp_path, case, csv="\n".join((header, *case.rows)) + "\n")

    assert result.errors == []
    [parquet] = _parquets(lake, case.dataset_id)
    assert pq.read_schema(parquet).names == list(case.schema)


# --- sentinels, flags and leading zeros -----------------------------------------------


def test_investors_sentinel_flags_and_leading_zeros(tmp_path: Path) -> None:
    case = CASES[0]
    _, lake = _convert(tmp_path, case)

    [parquet] = _parquets(lake, case.dataset_id)
    rows = pq.read_table(parquet).to_pylist()
    second, third = rows[1], rows[2]
    assert second["idade_investidor"] == 7  # "007"
    assert second["sigla_uf"] is None  # dois espaços: sentinela declarada
    assert second["nome_municipio"] is None  # vazio
    assert (second["conta_ativa"], second["operou_ultimos_12_meses"]) == (False, True)
    assert third["data_adesao"] == date(1900, 1, 1)
    assert third["idade_investidor"] == 0
    assert third["sexo"] == "N"


def test_investor_code_stays_text(tmp_path: Path) -> None:
    case = CASES[0]
    csv = case.csv.replace("23360;", "0023360;")

    _, lake = _convert(tmp_path, case, csv=csv)

    [parquet] = _parquets(lake, case.dataset_id)
    assert pq.read_table(parquet).column("codigo_investidor")[0].as_py() == "0023360"


def test_negative_rates_are_kept(tmp_path: Path) -> None:
    case = CASES[3]
    _, lake = _convert(tmp_path, case)

    [parquet] = _parquets(lake, case.dataset_id)
    rows = pq.read_table(parquet).to_pylist()
    assert rows[1]["percentual_taxa_compra_manha"] == -0.05


def test_empty_rate_is_null_and_not_a_failure(tmp_path: Path) -> None:
    case = CASES[3]
    csv = case.csv.replace("0,11;0,12", ";0,12")

    result, lake = _convert(tmp_path, case, csv=csv)

    assert result.errors == []
    [parquet] = _parquets(lake, case.dataset_id)
    assert (
        pq.read_table(parquet).column("percentual_taxa_compra_manha")[0].as_py() is None
    )


# --- cast failures --------------------------------------------------------------------


def _many_investors(n: int, *, bad_dates: int) -> str:
    case = CASES[0]
    rows = [
        f"{1000 + i};{'31/02/2018' if i < bad_dates else '02/08/2018'};Solteiro(a);"
        "M;OUTROS;040;SP;SAO PAULO;BRASIL;A;N"
        for i in range(n)
    ]
    return "\n".join((case.header, *rows)) + "\n"


def test_few_invalid_values_become_null_and_are_counted(tmp_path: Path) -> None:
    case = CASES[0]
    csv = _many_investors(3000, bad_dates=1)  # 0,03%: abaixo de max_invalid_frac

    result, lake = _convert(tmp_path, case, csv=csv)

    assert result.errors == []
    [parquet] = _parquets(lake, case.dataset_id)
    table = pq.read_table(parquet)
    assert table.column("data_adesao").null_count == 1
    meta = {k.decode(): v.decode() for k, v in pq.read_schema(parquet).metadata.items()}
    assert json.loads(meta["quantilica.cast_nulls"]) == {"data_adesao": 1}
    report = json.loads(meta["quantilica.cast_report"])
    assert report["data_adesao"]["falhas"] == 1
    assert report["data_adesao"]["limite"] == pytest.approx(0.001)
    assert check_dataset(lake / SOURCE_ID / case.dataset_id) == []


def test_many_invalid_values_fail_the_conversion_with_the_column(
    tmp_path: Path,
) -> None:
    case = CASES[0]
    csv = _many_investors(100, bad_dates=5)  # 5%: acima do limite

    result, lake = _convert(tmp_path, case, csv=csv)

    assert result.converted == 0
    [error] = result.errors
    assert case.file_name in error
    assert not _parquets(lake, case.dataset_id)


def test_unknown_flag_value_is_a_cast_failure(tmp_path: Path) -> None:
    case = CASES[0]
    csv = case.csv.replace(";A;N", ";Z;N", 1)  # situação fora de A/D

    result, _ = _convert(tmp_path, case, csv=csv)

    assert result.converted == 0
    assert len(result.errors) == 1
    assert "conta_ativa" in result.errors[0]


def test_stock_month_is_read_as_the_first_day_of_the_month(tmp_path: Path) -> None:
    case = CASES[2]
    rows = [
        "Tesouro Selic;01/03/2027;" + mes + ";10698,130000;1,00;10698,13"
        for mes in ("01/2004", "07/2021", "12/2026")
    ]
    csv = "\n".join((case.header, *rows)) + "\n"

    result, lake = _convert(tmp_path, case, csv=csv)

    assert result.errors == []
    [parquet] = _parquets(lake, case.dataset_id)
    table = pq.read_table(parquet)
    assert str(table.schema.field("competencia").type) == DATE
    assert table.column("competencia").to_pylist() == [
        date(2004, 1, 1),
        date(2021, 7, 1),
        date(2026, 12, 1),
    ]
    assert "mes_estoque" not in table.schema.names


def test_stock_month_outside_the_format_is_a_cast_failure(tmp_path: Path) -> None:
    case = CASES[2]
    rows = [
        f"Tesouro Selic;01/03/2027;07/2021;10698,13;{i},00;10698,13"
        for i in range(2000)
    ]
    rows.append("Tesouro Selic;01/03/2027;13/2021;10698,13;1,00;10698,13")
    csv = "\n".join((case.header, *rows)) + "\n"

    result, lake = _convert(tmp_path, case, csv=csv)

    assert result.errors == []  # 1 em 2.001: abaixo de max_invalid_frac
    [parquet] = _parquets(lake, case.dataset_id)
    table = pq.read_table(parquet)
    assert table.column("competencia").null_count == 1
    meta = {k.decode(): v.decode() for k, v in pq.read_schema(parquet).metadata.items()}
    assert json.loads(meta["quantilica.cast_nulls"]) == {"competencia": 1}


# --- the source grows a column --------------------------------------------------------


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_new_source_column_fails_with_a_useful_message(
    case: Case, tmp_path: Path
) -> None:
    header = case.header + ";Coluna Nova do Tesouro"
    rows = tuple(f"{row};x" for row in case.rows)

    result, lake = _convert(tmp_path, case, csv="\n".join((header, *rows)) + "\n")

    assert result.converted == 0
    [error] = result.errors
    assert case.file_name in error
    assert "Coluna Nova do Tesouro" in error
    assert "não declara" in error
    assert not _parquets(lake, case.dataset_id)


def test_missing_required_column_is_rejected(tmp_path: Path) -> None:
    case = CASES[1]
    header = case.header.replace("Valor da Operacao;", "")
    rows = tuple(
        row.replace(";1187,77", "").replace(";2370,14", "") for row in case.rows
    )

    result, _ = _convert(tmp_path, case, csv="\n".join((header, *rows)) + "\n")

    assert result.converted == 0
    assert "valor_operacao" in result.errors[0]


def test_html_error_page_is_rejected(tmp_path: Path) -> None:
    case = CASES[2]

    result, lake = _convert(
        tmp_path, case, csv="<!DOCTYPE html>\n<html><body>Server Error</body></html>\n"
    )

    assert result.converted == 0
    assert len(result.errors) == 1
    assert not _parquets(lake, case.dataset_id)


# --- reconversion ---------------------------------------------------------------------


def test_second_run_skips_and_edited_contract_reconverts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    case = CASES[4]
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _write_raw(raw, case)
    assert converter.convert(raw, lake).converted == 1

    again = converter.convert(raw, lake, datasets=[case.dataset_id])
    assert (again.converted, again.skipped) == (0, 1)

    # Contrato editado (outra versão): a conversão anterior deixa de valer.
    edited = DataContract.from_toml(
        contrato(case.dataset_id)
        .to_toml()
        .replace("contract_version = 2", "contract_version = 3")
    )
    monkeypatch.setattr("tesouro_direto_fetcher.lake.contrato", lambda _id: edited)
    redone = converter.convert(raw, lake, datasets=[case.dataset_id])
    assert (redone.converted, redone.skipped, redone.errors) == (1, 0, [])
