---
dataset:
  id: "vencimentos-do-tesouro-direto"
  fonte: "tesouro-direto"
  titulo: "Vencimentos do Tesouro Direto"
  resumo: "Títulos levados até o vencimento e pagos ao investidor, por título, vencimento e data."
  orgao: "Tesouro Nacional (STN/MF), Coordenação-Geral do Tesouro Direto (COTED), via Tesouro Transparente"
  pagina_oficial: "https://www.tesourotransparente.gov.br/ckan/dataset/resgates-do-tesouro-direto"
  licenca: "Licença Aberta para Bases de Dados (ODbL) do Open Data Commons, declarada no catálogo do Tesouro Transparente: http://www.opendefinition.org/licenses/odc-odbl"
  periodicidade: "diária, com dados até dois dias antes da extração"
  cobertura: {inicio: "2005-01", fim: "em-curso"}
  unidade: "resgate de um título (tipo e vencimento) em uma data"
  granularidade: {espacial: "Brasil", temporal: "dia"}
  formato_bruto: "CSV em UTF-8, separador ponto e vírgula, decimal com vírgula, datas DD/MM/AAAA; um arquivo com toda a série"
  lake: {estado: convertido, particoes: [], chave: [tipo_titulo, data_vencimento_titulo, data_resgate], colunas: 6}
  unidades_de_medida:
    valor_unitario_titulo: "R$ por título"
    quantidade_titulos: "títulos"
    valor_resgate: "R$"
  dados_pessoais: "nenhum"
  eras: []
  revisado_em: "2026-11-10"
  versao_fetcher: "5.0.0"
---

# Vencimentos do Tesouro Direto

## Resumo

Títulos levados até o vencimento e pagos ao investidor, por título, vencimento e data.

Os três arquivos de resgates (cupom, recompras e vencimentos) vêm do mesmo conjunto da fonte e são datasets separados no lake.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `tesouro-direto/vencimentos-do-tesouro-direto` |
| Órgão | Tesouro Nacional (STN/MF), Coordenação-Geral do Tesouro Direto (COTED), via Tesouro Transparente |
| Página oficial | https://www.tesourotransparente.gov.br/ckan/dataset/resgates-do-tesouro-direto |
| Licença | Licença Aberta para Bases de Dados (ODbL) do Open Data Commons, declarada no catálogo do Tesouro Transparente: http://www.opendefinition.org/licenses/odc-odbl |
| Periodicidade | diária, com dados até dois dias antes da extração |
| Cobertura | 2005-01 a em-curso |
| Unidade (uma linha) | resgate de um título (tipo e vencimento) em uma data |
| Granularidade | espacial: Brasil; temporal: dia |
| Formato bruto | CSV em UTF-8, separador ponto e vírgula, decimal com vírgula, datas DD/MM/AAAA; um arquivo com toda a série |
| Estado no lake | convertido |
| Partições | — |
| Chave | `tipo_titulo`, `data_vencimento_titulo`, `data_resgate` |
| Colunas | 6 |
| Unidades de medida | `valor_unitario_titulo`: R$ por título; `quantidade_titulos`: títulos; `valor_resgate`: R$ |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-10 |
| Versão do fetcher | 5.0.0 |

## Origem e coleta

- O fetcher consulta o catálogo CKAN do Tesouro Transparente (conjunto `resgates-do-tesouro-direto`), que reúne três recursos CSV: pagamento de cupom de juros, recompras e vencimentos. O bruto fica na pasta `resgates-do-tesouro-direto/` com os nomes `pagamento-de-cupom-de-juros-do-tesouro-direto@…`, `recompras-do-tesouro-direto@…` e `vencimentos-do-tesouro-direto@…`; o conversor separa os três pelo nome do arquivo e grava um dataset para cada.
- A fonte atualiza os arquivos todo dia, com dados até dois dias antes da extração, a partir do SID. No bruto, o carimbo `@AAAAMMDDTHHMMSS` é a data de modificação do recurso; o lake converte a versão mais recente. O bruto tinha 9 versões do cupom e 27 de recompras e de vencimentos em 2026-11-10.

## Conteúdo

- Uma linha por tipo de título, vencimento e data do resgate.
- Cobertura real (versão `@20261109`, conferido em 2026-11-10): 84 datas de 2005-01-04 a 2026-10-15, vencimentos de 2005-01 a 2030-12; 101 linhas, sem repetição da chave (0 repetições na amostra).
- A fonte anuncia: início dos vencimentos em 15/08/2012 (metadados do conjunto). O arquivo tem registros desde 2005-01-04, antes do início declarado.

## Variáveis

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `tipo_titulo` | `Tipo Titulo` | texto | Nome do tipo de título que venceu, como a fonte publica. | — | — |
| `data_vencimento_titulo` | `Vencimento do Titulo` | data | Data de vencimento do título que venceu. | — | — |
| `data_resgate` | `Data Resgate` | data | Data do vencimento em que o título foi resgatado. | — | — |
| `valor_unitario_titulo` | `PU` | decimal | Preço unitário (PU) do título no vencimento, em reais, com seis casas decimais. | R$ por título | — |
| `quantidade_titulos` | `Quantidade` | decimal | Quantidade de títulos vencidos, com duas casas decimais. | títulos | — |
| `valor_resgate` | `Valor` | decimal | Valor financeiro resgatado no vencimento dos títulos, em reais, com duas casas decimais. | R$ | — |

## No lake

- Dataset `tesouro-direto/vencimentos-do-tesouro-direto`, sem partição.
- Chave natural (amostra de 2026-11-10): `tipo_titulo`, `data_vencimento_titulo`, `data_resgate`, sem repetição.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/<dataset_id>.columns.toml`), que também guarda o nome de cada coluna na fonte. Uma coluna nova na fonte faz a conversão falhar até o contrato declará-la.

## Cuidados de uso

- **Tipos.** O Parquet é tipado (veja a tabela Variáveis): datas são `date`, quantidades e valores em reais são `decimal` exatos (somam sem erro de arredondamento) e os códigos continuam texto. Um valor fora do formato declarado derruba a conversão do arquivo; só uma fração mínima (0,1%) vira nulo, e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- **Início diferente do declarado.** Os metadados indicam 2012-08-15; o arquivo tem registros desde 2005-01-04 (conferido em 2026-11-10).
- **Poucas linhas.** São 101 linhas (uma por título e vencimento); `data_vencimento_titulo` e `data_resgate` coincidem na maior parte.
- **Revisões.** O Tesouro Nacional informa que os valores podem ser revistos por alteração da base primária, estornos ou erros de consolidação. O lake guarda só a versão mais recente de cada arquivo.

## Exemplos

Valor pago no vencimento por tipo de título (R$ bilhões):

```python
import polars as pl

venc = pl.scan_parquet("lake/tesouro-direto/vencimentos-do-tesouro-direto/*.parquet")
por_tipo = (
    venc.with_columns(
        pl.col("valor_resgate").cast(pl.Float64).alias("valor_rs")
    )
    .group_by("tipo_titulo")
    .agg((pl.col("valor_rs").sum() / 1e9).alias("bi"))
    .sort("bi", descending=True)
    .collect()
)
```

## Referências

- Conjunto no Tesouro Transparente: https://www.tesourotransparente.gov.br/ckan/dataset/resgates-do-tesouro-direto
- Metadados em PDF: https://www.tesourotransparente.gov.br/ckan/dataset/f30db6e4-6123-416c-b094-be8dfc823601/resource/445e38cf-b3b3-4e08-879a-2724febcd861/download/resgatesdotesourodireto-metadados.pdf
