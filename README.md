# tesouro-direto-fetcher

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square) ![Python](https://img.shields.io/badge/python-3.12+-blue.svg?style=flat-square) [![Tests](https://github.com/Quantilica/tesouro-direto-fetcher/actions/workflows/test.yml/badge.svg)](https://github.com/Quantilica/tesouro-direto-fetcher/actions/workflows/test.yml)

Biblioteca Python para download, leitura e visualização de dados históricos do Tesouro Direto via API CKAN (Tesouro Transparente). Fornece leitores especializados por tipo de dataset e gráficos prontos com Altair.

Para a documentação completa, visite [https://docs.quantilica.com](https://docs.quantilica.com).

## Instalação

Pela CLI unificada (recomendado):

```bash
quantilica install td
# com o extra de análise (comandos convert e pipeline):
quantilica install td --extra analysis
```

Como biblioteca num projeto, a partir do índice próprio (este pacote não é publicado no PyPI):

```bash
uv add tesouro-direto-fetcher --index https://index.quantilica.com/simple/
# com o extra de análise:
uv add 'tesouro-direto-fetcher[analysis]' --index https://index.quantilica.com/simple/
```

## Uso Rápido

Baixe os CSVs pela CLI e leia-os em Python com `reader`:

```bash
# Download dos dados de preços/taxas
quantilica td sync taxas-dos-titulos-ofertados-pelo-tesouro-direto -o ./dados
```

```python
from pathlib import Path
from tesouro_direto_fetcher import reader

# Leitura (os arquivos ficam em <output>/<dataset_id>/<slug>@<timestamp>.csv)
df_precos = reader.read_prices(
    Path(
        "./dados/taxas-dos-titulos-ofertados-pelo-tesouro-direto/"
        "taxas-dos-titulos-ofertados-pelo-tesouro-direto@20251230T102010.csv"
    )
)
```

## CLI

O download é síncrono e paralelizado com threads via `--workers` (padrão: `4`), disponível tanto por `quantilica td` quanto por `tesouro-direto-fetcher`:

```bash
quantilica td sync --workers 4 -o ./dados
# ou diretamente pelo binário do pacote:
tesouro-direto-fetcher sync --workers 4 -o ./dados
```

Consulte [docs/CLI.md](docs/CLI.md) para a referência completa de comandos, opções e exemplos.

## API Python

### Leitura

```python
from pathlib import Path
from tesouro_direto_fetcher import reader

df_precos = reader.read_prices(
    Path("./dados/taxas-dos-titulos-ofertados-pelo-tesouro-direto/taxas-...@....csv")
)
df_estoque = reader.read_stock(
    Path("./dados/estoque-do-tesouro-direto/estoque-...@....csv")
)
df_investidores = reader.read_investors(
    Path("./dados/investidores-do-tesouro-direto/investidores-...@....csv")
)
```

### Conversão para o lake (Parquet)

Com o extra `analysis`, os 8 datasets derivados dos 6 grupos CKAN são convertidos para um lake de arquivos Parquet no estilo Hive, legível diretamente por DuckDB, Polars, PyArrow e Spark:

- **Particionados por `periodo`** (`periodo=<ano|ate-ano>/`): `investidores` (`investidores-do-tesouro-direto`) e `operacoes` (`operacoes-do-tesouro-direto`).
- **Retratos únicos sem partição**: `estoque` (`estoque-do-tesouro-direto`), `taxas` (`taxas-dos-titulos-ofertados-pelo-tesouro-direto`), `vendas` (`vendas-do-tesouro-direto`), `cupons` (`pagamento-de-cupom-de-juros-do-tesouro-direto`), `recompras` (`recompras-do-tesouro-direto`) e `vencimentos` (`vencimentos-do-tesouro-direto`).

```bash
tesouro-direto-fetcher convert -i ./dados --lake ./lake
# apenas um ou mais datasets (nome completo ou alias, ex.: operacoes, taxas, cupons):
tesouro-direto-fetcher convert -i ./dados --lake ./lake --dataset operacoes
# baixar e converter em sequência:
tesouro-direto-fetcher pipeline -o ./dados --lake ./lake
```

- `-i/--input`: diretório dos CSVs baixados (a árvore `<dataset_id>/` criada por `sync`).
- `--lake`: raiz do lake (padrão: variável de ambiente `QUANTILICA_LAKE_DIR`).
- `--dataset`: limita a conversão a um ou mais datasets (repetível).
- `--force`: reconverte mesmo que o arquivo já esteja no lake.

Layout gerado — um Parquet por CSV (com partição `periodo` derivada do nome do arquivo em `investidores` e `operacoes`: `...-de-2019` → `periodo=2019`; `...-ate-2017` → `periodo=ate-2017`, e arquivo único direto na pasta do dataset nos demais):

```text
lake/tesouro-direto/investidores-do-tesouro-direto/
  _dataset.json
  periodo=ate-2017/investidores-do-tesouro-direto-ate-2017.parquet
  periodo=2019/investidores-do-tesouro-direto-de-2019.parquet
lake/tesouro-direto/operacoes-do-tesouro-direto/
  _dataset.json
  periodo=2019/operacoes-do-tesouro-direto-de-2019.parquet
lake/tesouro-direto/taxas-dos-titulos-ofertados-pelo-tesouro-direto/
  _dataset.json
  taxas-dos-titulos-ofertados-pelo-tesouro-direto.parquet
```

O Parquet é **tipado** e tem nomes descritivos em português (`Codigo do Investidor` → `codigo_investidor`; `Vencimento do Titulo` → `data_vencimento_titulo`; `Valor da Operacao` → `valor_operacao`). Datas viram `date`, quantidades e valores em reais viram `decimal` exato (duas casas; seis no preço unitário), taxas viram `float64`, `Idade` vira `int32` (a fonte publica `058`) e os indicadores `S`/`N` e `A`/`D` viram lógicos; códigos e identificadores continuam texto. Nos datasets particionados, a coluna `periodo` não fica dentro do Parquet: o leitor a obtém do nome do diretório.

#### Contrato de colunas

Cada dataset tem um contrato de colunas, um arquivo `contratos/<dataset_id>.columns.toml` empacotado com o fetcher. Ele é a fonte única de nomes e tipos: diz o nome da coluna no lake, o nome (ou nomes, por era) na fonte, o tipo, o formato da data, as sentinelas que viram nulo e a descrição e a unidade que alimentam a documentação. O conversor o lê por `tesouro_direto_fetcher.lake.contrato(dataset_id)` e o aplica na escrita do Parquet; o rodapé do arquivo registra `quantilica.schema_version`, `quantilica.contract.version` e a contagem de valores que viraram nulo por falha de conversão (`quantilica.cast_nulls`).

- Uma coluna do CSV que o contrato não declara **faz a conversão do arquivo falhar**, com o nome da coluna na mensagem: declare-a no contrato (e suba `contract_version`) antes de reconverter.
- Um valor que não converte para o tipo derruba o arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e é contado no rodapé.
- Mudar o contrato (versão ou conteúdo) faz o próximo `convert` reconverter os arquivos, sem `--force`.
- Única coluna que ainda não é tipada: `mes_estoque` (`MM/AAAA`) no estoque, porque o conversor não lê mês e ano nesse formato; segue como texto.

A conversão é idempotente: um CSV cujo `sha256` já está no lake é pulado, e uma nova publicação do mesmo período (ou retrato) substitui o Parquet anterior em vez de acumular arquivos. CSVs sem as colunas esperadas (por exemplo, uma página HTML de erro salva como CSV) são recusados e listados no relatório final, e o comando sai com código 1.

```python
import polars as pl

df = pl.scan_parquet(
    "lake/tesouro-direto/operacoes-do-tesouro-direto/**/*.parquet",
    hive_partitioning=True,
).collect()
```

> **Mudança na versão 4.0:** a saída de `convert` deixou de ser um `.parquet` ao lado de cada CSV. Veja o [CHANGELOG](CHANGELOG.md).

### Visualização

```python
from tesouro_direto_fetcher import plot

plot.plot_prices(
    df_precos, bond_type="Tesouro Selic", variable="base_price"
).save("precos.html")
plot.plot_stock(df_estoque, by_bond_type=True).save("estoque.html")
plot.plot_investors_population_pyramid(df_investidores).save("piramide.html")
```

Helpers disponíveis: `plot_investors_evolution`, `plot_operations`, `plot_sales`, `plot_buybacks`, `plot_maturities`, `plot_interest_coupons`. Veja [docs/PLOTS.md](docs/PLOTS.md).

## Fontes de Dados

Todos os dados são obtidos via [API CKAN do Tesouro Transparente](https://www.tesourotransparente.gov.br/ckan/):

| Dataset | ID CKAN |
| :--- | :--- |
| Preços / Taxas | `taxas-dos-titulos-ofertados-pelo-tesouro-direto` |
| Estoque | `estoque-do-tesouro-direto` |
| Investidores | `investidores-do-tesouro-direto` |
| Operações | `operacoes-do-tesouro-direto` |
| Vendas | `vendas-do-tesouro-direto` |
| Resgates (recompras, vencimentos e cupons) | `resgates-do-tesouro-direto` |

## Desenvolvimento

```bash
git clone https://github.com/Quantilica/tesouro-direto-fetcher.git
cd tesouro-direto-fetcher
uv sync --dev
uv run pytest
```

## Documentação dos dados

O que cada dataset contém, de onde vem, como chega ao lake e os cuidados de uso: [docs/README.md](docs/README.md).

## Licença

MIT — veja [LICENSE](LICENSE).
