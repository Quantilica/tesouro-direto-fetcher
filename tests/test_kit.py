"""Testes-padrão do molde de fetcher (identidade, CLI autônoma, convert, docs)."""

from quantilica.core.testing import FetcherKitTests


class TestKit(FetcherKitTests):
    package = "tesouro_direto_fetcher"
    source_id = "tesouro-direto"
    install_name = "td"
