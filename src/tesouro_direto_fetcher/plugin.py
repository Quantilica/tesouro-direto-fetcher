"""Typer plugin for quantilica-cli integration."""

from __future__ import annotations

import datetime as dt
import logging
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from quantilica.cli.sdk import FetcherApp
from quantilica.core.registry import FetcherInfo
from quantilica.core.sync import FreshnessPolicy

from tesouro_direto_fetcher.constants import (
    DATASET_BUYBACKS,
    DATASET_INVESTORS,
    DATASET_MINT_STOCK,
    DATASET_OPERATIONS,
    DATASET_PRICES_RATES,
    DATASET_SALES,
)
from tesouro_direto_fetcher.storage import DataRepository

logger = logging.getLogger(__name__)

# Rótulos de formato que o CKAN usa para o mesmo CSV (comparados sem diferenciar
# maiúsculas nem espaços).
CSV_FORMATS = frozenset({"CSV", "TEXT/CSV"})

# Formatos que são documentação ou outro dado que não se baixa: o recurso ignorado
# com um deles é informativo (INFO); com qualquer outro rótulo, ou sem rótulo, pode
# ser o CSV com o rótulo trocado e vai a WARNING.
NON_DATA_FORMATS = frozenset(
    {
        "PDF",
        "XLS",
        "XLSX",
        "ODS",
        "DOC",
        "DOCX",
        "ODT",
        "HTML",
        "XML",
        "JSON",
        "ZIP",
        "GZ",
        "GZIP",
        "TAR",
        "7Z",
    }
)

GROUPS = {
    DATASET_PRICES_RATES: {"name": "Taxas dos Títulos Ofertados"},
    DATASET_OPERATIONS: {"name": "Operações do Tesouro Direto"},
    DATASET_INVESTORS: {"name": "Investidores do Tesouro Direto"},
    DATASET_MINT_STOCK: {"name": "Estoque do Tesouro Direto"},
    DATASET_BUYBACKS: {"name": "Resgates do Tesouro Direto"},
    DATASET_SALES: {"name": "Vendas do Tesouro Direto"},
}

GROUP_ALIASES = {
    "prices": [DATASET_PRICES_RATES],
    "operations": [DATASET_OPERATIONS],
    "investors": [DATASET_INVESTORS],
    "stock": [DATASET_MINT_STOCK],
    "buybacks": [DATASET_BUYBACKS],
    "sales": [DATASET_SALES],
    "all": [
        DATASET_PRICES_RATES,
        DATASET_OPERATIONS,
        DATASET_INVESTORS,
        DATASET_MINT_STOCK,
        DATASET_BUYBACKS,
        DATASET_SALES,
    ],
}


def list_datasets(group: str) -> list[dict[str, Any]]:
    """Fetch the list of datasets for a given group from the CKAN API.

    Args:
        group (str): The dataset group ID to query.

    Returns:
        list[dict[str, Any]]: A list of dataset dictionaries containing their metadata.
    """
    from quantilica.core.ckan import CkanClient

    from tesouro_direto_fetcher.constants import CKAN_BASE_URL

    ckan = CkanClient(CKAN_BASE_URL)
    try:
        pkg = ckan.package_show(group)
        resources = pkg.get("resources", [])
    except Exception as exc:
        # Não engolir: uma lista vazia faz o sync terminar com 0 sem baixar nada.
        logger.error("Falha ao consultar o CKAN para o grupo %s: %s", group, exc)
        raise

    entries = []
    ignored: list[dict[str, Any]] = []
    for r in resources:
        if is_csv_resource(r):
            entries.append(
                {
                    "id": r.get("name"),
                    "url": r["url"],
                    "ext": "csv",
                    "group": group,
                    "ckan_resource": r,
                }
            )
        else:
            ignored.append(r)
    _log_ignored(group, ignored, len(entries))
    return entries


def _format_label(resource: dict[str, Any]) -> str:
    """O rótulo de formato do recurso, normalizado (``None`` e ausente viram ``""``)."""
    return str(resource.get("format") or "").strip().upper()


def is_csv_resource(resource: dict[str, Any]) -> bool:
    """Diz se o recurso do CKAN é um CSV a baixar.

    Vale o rótulo ``format`` (sem diferenciar maiúsculas, com ``None`` tratado) ou,
    só quando o rótulo vem vazio ou ausente, a extensão ``.csv`` da URL (sem a
    query). Com um rótulo de outro formato a extensão não vale: um CSV de dicionário
    ou de metadados rotulado como tal não pode entrar e quebrar o ``convert``.
    """
    if not resource.get("url"):
        return False
    label = _format_label(resource)
    if label in CSV_FORMATS:
        return True
    if label:
        return False
    path = urlsplit(str(resource["url"])).path
    return path.lower().endswith(".csv")


def _log_ignored(group: str, ignored: list[dict[str, Any]], selected: int) -> None:
    """Registra os recursos do pacote que não entraram (nada some em silêncio)."""
    if not ignored:
        return
    unexpected = [r for r in ignored if _format_label(r) not in NON_DATA_FORMATS]
    summary = "; ".join(
        f"{r.get('name') or r.get('id') or '?'} "
        f"(formato {r.get('format')!r}, url {r.get('url')!r})"
        for r in ignored
    )
    if unexpected or selected == 0:
        logger.warning(
            "Grupo %s: %d recurso(s) do CKAN ignorado(s) (%d CSV selecionado(s)); "
            "se algum for dado, o rótulo de formato mudou: %s",
            group,
            len(ignored),
            selected,
            summary,
        )
    else:
        logger.info(
            "Grupo %s: %d recurso(s) que não é CSV ignorado(s): %s",
            group,
            len(ignored),
            summary,
        )


def path_builder(
    output_dir: Path, entry: dict[str, Any], last_modified: dt.date | None
) -> Path:
    """Build the destination path for a given dataset entry.

    Args:
        output_dir (Path): The base output directory.
        entry (dict[str, Any]): The dataset entry metadata.
        last_modified (dt.date | None): The last modified date.

    Returns:
        Path: The constructed output path.
    """
    return DataRepository(output_dir).path_for_entry(entry, last_modified=last_modified)


fetcher = FetcherApp(
    name="tesouro-direto-fetcher",
    help="Dados do Tesouro Direto (preços, taxas, operações).",
    info=FetcherInfo(
        id="tesouro-direto",
        nome="Tesouro Direto",
        aliases=("td", "tddata", "tesouro_direto"),
        orgao="Tesouro Nacional (STN/MF)",
        licenca="Open Data Commons Open Database License (ODbL)",
        homepage="https://www.tesourotransparente.gov.br/ckan/",
        cadencia="weekdays",
        dominio="fiscal",
    ),
    groups_dict=GROUPS,
    aliases_dict=GROUP_ALIASES,
    list_datasets=list_datasets,
    path_builder=path_builder,
    default_output=Path("/data/tesouro-direto"),
    freshness_policy=FreshnessPolicy.HEAD_FALLBACK_GET,
)

app = fetcher.app


def convert(
    input_dir: Path,
    lake_dir: Path,
    *,
    dataset: list[str] | None = None,
    force: bool = False,
) -> Any:
    """Convert the raw microdata under ``input_dir`` into the lake at ``lake_dir``.

    The lake module needs the ``analysis`` extra, so it is imported on demand;
    a missing extra raises an ``ImportError`` with an actionable message,
    handled by the ``convert`` and ``pipeline`` commands.
    """
    try:
        from tesouro_direto_fetcher import lake
    except ImportError as exc:
        raise ImportError(
            "Conversão para o lake requer o extra 'analysis'. "
            "Instale com: quantilica install tesouro-direto --extra analysis"
        ) from exc

    return lake.converter.convert(input_dir, lake_dir, datasets=dataset, force=force)


fetcher.command_convert(convert)
fetcher.command_pipeline(convert)
