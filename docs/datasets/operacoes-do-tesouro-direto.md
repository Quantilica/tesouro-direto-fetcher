---
dataset:
  id: "operacoes-do-tesouro-direto"
  fonte: "tesouro-direto"
  titulo: "Operações do Tesouro Direto"
  resumo: "Operações (compra, venda, depósito e retirada de títulos) realizadas por investidores no Tesouro Direto, uma linha por operação, desde 2014."
  orgao: "Tesouro Nacional (STN/MF), Coordenação-Geral do Tesouro Direto (COTED), via Tesouro Transparente"
  pagina_oficial: "https://www.tesourotransparente.gov.br/ckan/dataset/operacoes-do-tesouro-direto"
  licenca: "Licença Aberta para Bases de Dados (ODbL) do Open Data Commons, declarada no catálogo do Tesouro Transparente: http://www.opendefinition.org/licenses/odc-odbl"
  periodicidade: "mensal (arquivo gerado todo mês; divulgação em geral até o quinto dia útil do mês seguinte); os metadados declaram dados diários"
  cobertura: {inicio: "2014-01", fim: "em-curso"}
  unidade: "operação de um investidor com um título em um dia"
  granularidade: {espacial: "Brasil", temporal: "dia"}
  formato_bruto: "CSV em UTF-8, separador ponto e vírgula, decimal com vírgula, datas DD/MM/AAAA; um CSV por ano de operação"
  lake: {estado: convertido, particoes: [periodo], chave: [], colunas: 9}
  unidades_de_medida:
    quantidade_titulos: "títulos"
    valor_unitario_titulo: "R$ por título"
    valor_operacao: "R$"
  dados_pessoais:
  - coluna: "codigo_investidor"
    categoria: "identificador pseudonimizado do investidor (código numérico da fonte)"
  - coluna: "data_operacao"
    categoria: "movimentação financeira individual (data)"
  - coluna: "valor_operacao"
    categoria: "movimentação financeira individual (valor)"
  - coluna: "quantidade_titulos"
    categoria: "movimentação financeira individual (quantidade)"
  eras: []
  revisado_em: "2026-11-10"
  versao_fetcher: "5.0.0"
---

# Operações do Tesouro Direto

## Resumo

Cada linha é uma operação de um investidor com um título do Tesouro Direto: data, tipo e vencimento do título, quantidade, preço, valor, tipo de operação e canal. Permite medir captação, resgates e o perfil das operações. O código do investidor liga as operações ao cadastro em `investidores-do-tesouro-direto`.

São dados individuais com identificador numérico, sem nome nem CPF. Os exemplos deste repositório não reproduzem operações reais.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `tesouro-direto/operacoes-do-tesouro-direto` |
| Órgão | Tesouro Nacional (STN/MF), Coordenação-Geral do Tesouro Direto (COTED), via Tesouro Transparente |
| Página oficial | https://www.tesourotransparente.gov.br/ckan/dataset/operacoes-do-tesouro-direto |
| Licença | Licença Aberta para Bases de Dados (ODbL) do Open Data Commons, declarada no catálogo do Tesouro Transparente: http://www.opendefinition.org/licenses/odc-odbl |
| Periodicidade | mensal (arquivo gerado todo mês; divulgação em geral até o quinto dia útil do mês seguinte); os metadados declaram dados diários |
| Cobertura | 2014-01 a em-curso |
| Unidade (uma linha) | operação de um investidor com um título em um dia |
| Granularidade | espacial: Brasil; temporal: dia |
| Formato bruto | CSV em UTF-8, separador ponto e vírgula, decimal com vírgula, datas DD/MM/AAAA; um CSV por ano de operação |
| Estado no lake | convertido |
| Partições | `periodo` |
| Chave | — |
| Colunas | 9 |
| Unidades de medida | `quantidade_titulos`: títulos; `valor_unitario_titulo`: R$ por título; `valor_operacao`: R$ |
| Dados pessoais | `codigo_investidor` (identificador pseudonimizado do investidor (código numérico da fonte)); `data_operacao` (movimentação financeira individual (data)); `valor_operacao` (movimentação financeira individual (valor)); `quantidade_titulos` (movimentação financeira individual (quantidade)) |
| Eras | nenhuma |
| Revisado em | 2026-11-10 |
| Versão do fetcher | 5.0.0 |

## Origem e coleta

- O fetcher consulta o catálogo CKAN do Tesouro Transparente (conjunto `operacoes-do-tesouro-direto`) e baixa os recursos CSV, um por ano (2014 a 2026). Os ZIP, a base completa em GZ e o PDF de metadados não são baixados.
- No bruto: `operacoes-do-tesouro-direto-de-AAAA@AAAAMMDDTHHMMSS.csv`, com a data de modificação do recurso no catálogo. O lake converte a versão mais recente de cada ano, escolhida pelo carimbo no nome.
- Os dados chegam do MF/STN a partir de arquivos enviados pela B3.

## Conteúdo

- Uma linha por operação. Cobertura nominal: operações desde janeiro de 2014 (metadados), arquivos de 2014 a 2026 no bruto em 2026-11-10 (listagem do bruto).
- Amostra convertida: o ano de 2014, com 554.363 linhas, 248 dias de 2014-01-02 a 2014-12-30, 97.576 códigos de investidor distintos. Para 2019, o arquivo completo tem 7.884.807 linhas (conferido em 2026-11-10; ver Cuidados de uso). Não converti os demais anos.
- Tipos de operação em 2014: `C` 475.438, `V` 69.520, `D` 4.815 e `R` 4.590 linhas; os canais `D` e `R` só aparecem pelo `S` (site).

## Variáveis

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `codigo_investidor` | `Codigo do Investidor` | texto | Código identificador do investidor que fez a operação; é o mesmo código do cadastro em investidores-do-tesouro-direto. | — | 2014 a 2026 |
| `data_operacao` | `Data da Operacao` | data | Data em que a operação ocorreu. | — | 2014 a 2026 |
| `tipo_titulo` | `Tipo Titulo` | texto | Nome do tipo de título negociado, como a fonte publica (por exemplo, Tesouro Selic, Tesouro IPCA+, Tesouro Prefixado com Juros Semestrais). | — | 2014 a 2026 |
| `data_vencimento_titulo` | `Vencimento do Titulo` | data | Data de vencimento do título negociado. | — | 2014 a 2026 |
| `quantidade_titulos` | `Quantidade` | decimal | Quantidade de títulos da operação, com duas casas decimais (o Tesouro Direto negocia frações de título). | títulos | 2014 a 2026 |
| `valor_unitario_titulo` | `Valor do Titulo` | decimal | Valor unitário do título na operação, em reais, com duas casas decimais. | R$ por título | 2014 a 2026 |
| `valor_operacao` | `Valor da Operacao` | decimal | Valor total da operação em reais (quantidade vezes valor unitário), com duas casas decimais. | R$ | 2014 a 2026 |
| `tipo_operacao` | `Tipo da Operacao` | texto | Tipo da operação: C (compra pelo investidor), V (venda pelo investidor), D (depósito de títulos no ambiente do Tesouro Direto) ou R (retirada de títulos). Na prática C e V seguem o ponto de vista do investidor, ao contrário do dicionário oficial. | — | 2014 a 2026 |
| `canal_operacao` | `Canal da Operacao` | texto | Canal da operação: S (site do Tesouro Direto) ou H (homebroker). | — | 2014 a 2026 |

## No lake

- Dataset `tesouro-direto/operacoes-do-tesouro-direto`, particionado por `periodo` (o ano, tirado do nome do arquivo: `…-de-2019@…csv` vira `periodo=2019`), um Parquet por ano.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/<dataset_id>.columns.toml`), que também guarda o nome de cada coluna na fonte. Uma coluna nova na fonte faz a conversão falhar até o contrato declará-la.
- Nulos: nenhum no arquivo de 2014 (amostra).
- Não há chave: as linhas são operações, sem identificador próprio.
- O conversor só confere que o cabeçalho tem `codigo_investidor`, `data_operacao` e `valor_operacao`; não confere se o arquivo termina inteiro.

## Cuidados de uso

- **Download truncado passa pelo conversor.** Um download do arquivo de 2019 feito em 2026-11-02 veio incompleto: 314.966.191 bytes em vez de 556.661.638, terminando no meio de uma linha e seguido de uma página HTML de erro (`Server Error`). Convertido, esse arquivo gera 4.462.070 linhas, 11 delas lixo, contra 7.884.807 do arquivo completo. O conversor não detecta o caso, porque só confere o cabeçalho. O lake publicado usa o arquivo completo de 2019, com 7.884.807 linhas (conferido em 2026-11-10). Quem converter por conta própria deve comparar o tamanho do arquivo com o `size_bytes` do manifesto.
- **C e V estão invertidos em relação ao dicionário.** O dicionário oficial define venda como título vendido ao investidor e compra como recompra pelo Tesouro. Nos dados de 2014, porém, a soma de `C` (R$ 4,993 bilhões) é praticamente a de `vendas-do-tesouro-direto` em 2014 (R$ 4,991 bilhões) e a de `V` (R$ 1,689 bilhão) é próxima à de `recompras-do-tesouro-direto` (R$ 1,703 bilhão). Na prática `C` é compra pelo investidor e `V` é venda pelo investidor (conferido em 2026-11-10).
- **`D` e `R` não são compra nem venda.** São depósito e retirada de títulos do ambiente do Tesouro Direto; a retirada não é permitida desde maio de 2015, salvo correções por ordem da B3 (dicionário oficial). Não conte como captação.
- **Tipos.** O Parquet é tipado (veja a tabela Variáveis): datas são `date`, quantidades e valores em reais são `decimal` exatos (somam sem erro de arredondamento) e os códigos continuam texto. Um valor fora do formato declarado derruba a conversão do arquivo; só uma fração mínima (0,1%) vira nulo, e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- **Valor unitário zero.** Em 2014, 4 linhas têm `valor_unitario_titulo` igual a `0,00` (conferido em 2026-11-10).
- **Dados individuais.** O código liga ao cadastro de investidores; evite cruzamentos que identifiquem pessoas.
- **Revisões.** O Tesouro Nacional informa que os valores podem ser revistos por alteração da base primária, estornos ou erros de consolidação. O lake guarda só a versão mais recente de cada arquivo.

## Exemplos

Valor anual de compras de títulos por investidores (`C`), por tipo de título, sem listar investidores:

```python
import polars as pl

ops = pl.scan_parquet(
    "lake/tesouro-direto/operacoes-do-tesouro-direto/**/*.parquet",
    hive_partitioning=True,
)
compras = (
    ops.filter(pl.col("tipo_operacao") == "C")
    .with_columns(pl.col("valor_operacao").cast(pl.Float64).alias("valor_rs"))
    .group_by("periodo", "tipo_titulo")
    .agg((pl.col("valor_rs").sum() / 1e9).alias("bi"))
    .sort("periodo", "bi", descending=[False, True])
    .collect()
)
```

## Referências

- Conjunto no Tesouro Transparente: https://www.tesourotransparente.gov.br/ckan/dataset/operacoes-do-tesouro-direto
- Metadados em PDF: https://www.tesourotransparente.gov.br/ckan/dataset/78739a33-4d2f-4e35-88fd-65f1ccbe81c4/resource/89640be3-450b-4de1-8135-02194c8a8ada/download/operacoesdotesourodireto-metadados.pdf
