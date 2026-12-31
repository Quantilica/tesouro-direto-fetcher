"""CLI autônoma sem o extra ``analysis``, em processo isolado."""

from __future__ import annotations

import subprocess
import sys

import pytest

_BLOCK_ANALYSIS = """
import sys

class _Blocker:
    def find_spec(self, name, path=None, target=None):
        root = name.split(".")[0]
        if root in {"polars", "altair", "duckdb", "pyarrow"} or name.startswith(
            "quantilica.analytics"
        ):
            raise ModuleNotFoundError(f"No module named {name!r}", name=name)
        return None

sys.meta_path.insert(0, _Blocker())
import tesouro_direto_fetcher
from tesouro_direto_fetcher.cli import main
assert tesouro_direto_fetcher._HAS_ANALYSIS is False
main(sys.argv[1:])
"""


def _run_without_analysis(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", "-c", _BLOCK_ANALYSIS, *args],
        capture_output=True,
        text=True,
        timeout=120,
    )


@pytest.mark.parametrize("args", [("--help",), ("convert", "--help")])
def test_cli_help_funciona_sem_extra_analysis(args: tuple[str, ...]) -> None:
    """Importar o pacote e rodar --help não exigem o extra analysis."""
    proc = _run_without_analysis(*args)
    assert proc.returncode == 0, proc.stderr
    assert "Usage" in proc.stdout


def test_convert_sem_extra_analysis_sai_1_com_dica(tmp_path) -> None:
    """Sem o extra, convert sai com código 1 e orienta a instalação."""
    proc = _run_without_analysis(
        "convert", "-i", str(tmp_path), "--lake", str(tmp_path / "lake")
    )
    assert proc.returncode == 1
    assert "--extra analysis" in proc.stdout + proc.stderr
