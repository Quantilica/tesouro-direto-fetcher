"""Command-line interface for tesouro-direto-fetcher."""

from __future__ import annotations

import sys

from quantilica.core.standalone import load_host_app, standalone_main

app, _PLUGIN_ERROR = load_host_app(f"{__package__}.plugin")


def main(argv: list[str] | None = None) -> None:
    """Execute the command-line interface.

    Args:
        argv: Optional list of command-line arguments; None uses sys.argv.

    Raises:
        SystemExit: Always — 0 on success (via Typer) or 130 on Ctrl+C; 1 when
            the host (typer/rich/quantilica-cli) is not installed.
    """

    # A mensagem de Ctrl+C é desta CLI: o kit só sai com 130, sem texto.
    def executar(args: list[str]) -> None:
        assert app is not None  # sem o host, o kit recebe None no lugar desta função
        try:
            app(args)
        except KeyboardInterrupt:
            print("\nOperação cancelada pelo usuário.", file=sys.stderr)
            sys.exit(130)

    standalone_main(
        None if app is None else executar,
        _PLUGIN_ERROR,
        install_name="td",
        argv=argv,
    )


if __name__ == "__main__":
    main()
