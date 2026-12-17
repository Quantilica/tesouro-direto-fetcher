"""Convert the raw Tesouro Direto microdata into the Hive-partitioned lake.

Only the two microdata datasets (investors and operations) go to the lake. Each
raw CSV lands in ``<lake>/tesouro-direto/<dataset_id>/periodo=<periodo>/`` as
``<file_key>.parquet``; the period comes from the file name
(``...-de-2019@...csv`` -> ``periodo=2019``, ``...-ate-2017@...csv`` ->
``periodo=ate-2017``).

The Parquet is typed (``quantilica.schema_version`` 2). Each dataset has a column
contract, packaged as ``contratos/<dataset_id>.columns.toml`` and read by
:func:`contrato`: it names the lake columns, matches them to the CSV headers
(``nome_na_fonte``), and says how each one is parsed (dates ``DD/MM/AAAA``, comma
decimals, ``S``/``N`` flags). A CSV column the contract does not declare is an
error; so is a value that does not parse, beyond the contract's tolerance.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import cache
from importlib import resources
from pathlib import Path

try:
    import duckdb
    from quantilica.analytics.lake import LakeError, LakeWriter
    from quantilica.analytics.schema import DataContract
    from quantilica.core.lake import (
        SCHEMA_VERSION,
        DatasetDescriptor,
        file_key,
        partition_types_for,
    )
except ImportError as exc:
    raise ImportError(
        "tesouro_direto_fetcher.lake requer o extra 'analysis': "
        "uv add 'tesouro-direto-fetcher[analysis]' "
        "--index https://index.quantilica.com/simple/"
    ) from exc

from tesouro_direto_fetcher import __version__
from tesouro_direto_fetcher.constants import (
    DATASET_BUYBACKS,
    DATASET_INVESTORS,
    DATASET_MINT_STOCK,
    DATASET_OPERATIONS,
    DATASET_PRICES_RATES,
    DATASET_SALES,
)
from tesouro_direto_fetcher.storage import DataRepository

SOURCE_ID = "tesouro-direto"
PARTITION_KEY = "periodo"

_PERIODO = re.compile(r"-(?P<kind>ate|de)-(?P<year>\d{4})$")

CONTRACTS_PACKAGE = "tesouro_direto_fetcher"
CONTRACTS_DIR = "contratos"
CONTRACT_SUFFIX = ".columns.toml"


@cache
def contrato(dataset_id: str) -> DataContract:
    """Return the packaged column contract of ``dataset_id`` (cached).

    The contract is ``contratos/<dataset_id>.columns.toml`` inside the package,
    read through :mod:`importlib.resources` so it also works from a wheel.

    Raises:
        FileNotFoundError: The dataset has no packaged contract.
        ContratoInvalido: The contract breaks the rules of a typed contract.
    """
    resource = (
        resources.files(CONTRACTS_PACKAGE)
        / CONTRACTS_DIR
        / f"{dataset_id}{CONTRACT_SUFFIX}"
    )
    if not resource.is_file():
        raise FileNotFoundError(
            f"sem contrato de colunas empacotado para {dataset_id!r}"
        )
    return DataContract.from_toml(resource.read_text(encoding="utf-8"))


@dataclass(frozen=True)
class DatasetSpec:
    """How one raw dataset is read and registered in the lake."""

    dataset_id: str
    alias: str
    separator: str = ";"
    encoding: str = "utf-8"
    header: bool = True
    # Pasta do bruto, quando difere do dataset (os três arquivos de resgates).
    raw_dir: str | None = None
    # Só os arquivos cuja chave (nome sem data) é esta; None aceita todos.
    prefix: str | None = None
    # Investidores e operações vêm divididos por ano (``periodo``); os demais são
    # um retrato único.
    partitioned: bool = True


SPECS: dict[str, DatasetSpec] = {
    DATASET_INVESTORS: DatasetSpec(
        dataset_id=DATASET_INVESTORS,
        alias="investidores",
    ),
    DATASET_OPERATIONS: DatasetSpec(
        dataset_id=DATASET_OPERATIONS,
        alias="operacoes",
    ),
    DATASET_MINT_STOCK: DatasetSpec(
        dataset_id=DATASET_MINT_STOCK,
        alias="estoque",
        partitioned=False,
    ),
    DATASET_PRICES_RATES: DatasetSpec(
        dataset_id=DATASET_PRICES_RATES,
        alias="taxas",
        partitioned=False,
    ),
    DATASET_SALES: DatasetSpec(
        dataset_id=DATASET_SALES,
        alias="vendas",
        partitioned=False,
    ),
    **{
        dataset_id: DatasetSpec(
            dataset_id=dataset_id,
            alias=alias,
            raw_dir=DATASET_BUYBACKS,
            prefix=dataset_id,
            partitioned=False,
        )
        for dataset_id, alias in (
            ("pagamento-de-cupom-de-juros-do-tesouro-direto", "cupons"),
            ("recompras-do-tesouro-direto", "recompras"),
            ("vencimentos-do-tesouro-direto", "vencimentos"),
        )
    },
}

_BY_NAME = {
    name: spec for spec in SPECS.values() for name in (spec.dataset_id, spec.alias)
}


@dataclass
class ConvertResult:
    """Counts of a conversion run; ``errors`` holds one message per failure."""

    converted: int = 0
    skipped: int = 0
    errors: list[str] = field(default_factory=list)


def periodo_from_name(path: Path | str) -> str | None:
    """Return the ``periodo`` partition value for a raw file, if its name has one.

    ``investidores-do-tesouro-direto-de-2019@20261021.csv`` -> ``2019``;
    ``investidores-do-tesouro-direto-ate-2017@20261021.csv`` -> ``ate-2017``.
    """
    match = _PERIODO.search(file_key(path))
    if match is None:
        return None
    year = match["year"]
    return f"ate-{year}" if match["kind"] == "ate" else year


def _one_line(exc: BaseException, limit: int = 600) -> str:
    """The error message on one line, so a cast failure keeps its column and examples.

    The writer's message for a failed cast lists the columns on the lines after the
    first; keeping only the first would hide which column broke.
    """
    parts = [line.strip() for line in str(exc).splitlines() if line.strip()]
    text = " ".join(parts) if parts else repr(exc)
    return text if len(text) <= limit else text[: limit - 1] + "…"


class LakeConverter:
    """Converter registered under the ``quantilica.lake`` entry point."""

    source_id = SOURCE_ID

    def datasets(self) -> list[str]:
        """Dataset ids this converter writes to the lake."""
        return list(SPECS)

    def convert(
        self,
        input_dir: Path,
        lake_dir: Path,
        *,
        datasets: list[str] | None = None,
        force: bool = False,
    ) -> ConvertResult:
        """Convert the latest raw file of each period into ``lake_dir``.

        Args:
            input_dir: Root of the raw data tree (``<dataset_id>/<file>.csv``).
            lake_dir: Root of the lake.
            datasets: Dataset ids or aliases to convert; ``None`` converts all.
            force: Reconvert even when the raw file's sha256 is already in the lake.

        Returns:
            ConvertResult: Files converted, skipped and the error messages.
        """
        input_dir = Path(input_dir)
        lake_dir = Path(lake_dir)
        result = ConvertResult()
        if not input_dir.is_dir():
            result.errors.append(f"diretório '{input_dir}' não existe")
            return result

        specs: list[DatasetSpec] = []
        for name in datasets or list(SPECS):
            spec = _BY_NAME.get(name)
            if spec is None:
                result.errors.append(f"dataset desconhecido: {name}")
            elif spec not in specs:
                specs.append(spec)

        repo = DataRepository(input_dir)
        for spec in specs:
            self._convert_dataset(repo, spec, lake_dir, force, result)
        return result

    def _convert_dataset(
        self,
        repo: DataRepository,
        spec: DatasetSpec,
        lake_dir: Path,
        force: bool,
        result: ConvertResult,
    ) -> None:
        files = sorted(repo.get_all_latest_files(spec.raw_dir or spec.dataset_id))
        if spec.prefix is not None:
            files = [p for p in files if file_key(p) == spec.prefix]
        if not files:
            return
        contract = contrato(spec.dataset_id)
        keys = [PARTITION_KEY] if spec.partitioned else []
        writer = LakeWriter(
            lake_dir / SOURCE_ID / spec.dataset_id,
            DatasetDescriptor(
                source_id=SOURCE_ID,
                dataset_id=spec.dataset_id,
                alias=spec.alias,
                partition_keys=keys,
                partition_types=partition_types_for(keys),
                schema_version=SCHEMA_VERSION,
            ),
            force=force,
        )
        # Uma conexão DuckDB por dataset (``LakeWriter.session()``), não por arquivo.
        with writer.session():
            for path in files:
                partitions = (
                    {PARTITION_KEY: periodo_from_name(path)} if spec.partitioned else {}
                )
                try:
                    written = writer.write_duckdb(
                        path,
                        partitions=partitions,
                        separator=spec.separator,
                        encoding=spec.encoding,
                        header=spec.header,
                        contract=contract,
                        converter=f"tesouro-direto-fetcher {__version__}",
                    )
                except (LakeError, OSError, duckdb.Error) as exc:
                    result.errors.append(f"{path.name}: {_one_line(exc)}")
                    continue
                if written.status == "skipped":
                    result.skipped += 1
                else:
                    result.converted += 1


converter = LakeConverter()
