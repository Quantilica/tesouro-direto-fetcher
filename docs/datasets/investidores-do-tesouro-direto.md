---
dataset:
  id: "investidores-do-tesouro-direto"
  fonte: "tesouro-direto"
  titulo: "Investidores do Tesouro Direto"
  resumo: "Cadastro de investidores do Tesouro Direto, uma linha por código de investidor e instituição, com perfil (idade, sexo, estado civil, profissão, cidade) e situação."
  orgao: "Tesouro Nacional (STN/MF), Coordenação-Geral do Tesouro Direto (COTED), via Tesouro Transparente"
  pagina_oficial: "https://www.tesourotransparente.gov.br/ckan/dataset/investidores-do-tesouro-direto"
  licenca: "Licença Aberta para Bases de Dados (ODbL) do Open Data Commons, declarada no catálogo do Tesouro Transparente: http://www.opendefinition.org/licenses/odc-odbl"
  periodicidade: "mensal (arquivo gerado todo mês; divulgação em geral até o quinto dia útil do mês seguinte)"
  cobertura: {inicio: "2002-01", fim: "em-curso"}
  unidade: "cadastro de um investidor em uma instituição financeira"
  granularidade: {espacial: "município (cidade e UF)", temporal: "data de adesão"}
  formato_bruto: "CSV em UTF-8, separador ponto e vírgula, datas DD/MM/AAAA; um CSV por período de adesão (até 2017 e um por ano a partir de 2018)"
  lake: {estado: convertido, particoes: [periodo], chave: [], colunas: 11}
  dados_pessoais:
  - coluna: "codigo_investidor"
    categoria: "identificador pseudonimizado do investidor (código numérico da fonte)"
  - coluna: "data_adesao"
    categoria: "data (data de adesão ao programa)"
  - coluna: "estado_civil"
    categoria: "estado civil"
  - coluna: "sexo"
    categoria: "sexo"
  - coluna: "profissao"
    categoria: "profissão"
  - coluna: "idade_investidor"
    categoria: "idade"
  - coluna: "sigla_uf"
    categoria: "localização (UF)"
  - coluna: "nome_municipio"
    categoria: "localização (cidade)"
  - coluna: "nome_pais"
    categoria: "localização (país)"
  eras:
  - {desde: "2018-01", mudanca: "os arquivos passam a ser separados por ano de adesão (antes, um único arquivo até 2017)"}
  revisado_em: "2026-11-10"
  versao_fetcher: "5.0.0"
---

# Investidores do Tesouro Direto

## Resumo

Lista de investidores cadastrados no Tesouro Direto, com dados de perfil (data de adesão, estado civil, sexo, profissão, idade, cidade e UF) e indicadores de situação da conta (ativa ou desativada) e se operou nos últimos 12 meses. Um investidor com cadastro em mais de uma instituição financeira aparece em mais de uma linha, com o mesmo código.

São dados individuais, mas o código é um identificador numérico sem nome nem CPF. Neste repositório não se reproduzem valores reais de investidores.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `tesouro-direto/investidores-do-tesouro-direto` |
| Órgão | Tesouro Nacional (STN/MF), Coordenação-Geral do Tesouro Direto (COTED), via Tesouro Transparente |
| Página oficial | https://www.tesourotransparente.gov.br/ckan/dataset/investidores-do-tesouro-direto |
| Licença | Licença Aberta para Bases de Dados (ODbL) do Open Data Commons, declarada no catálogo do Tesouro Transparente: http://www.opendefinition.org/licenses/odc-odbl |
| Periodicidade | mensal (arquivo gerado todo mês; divulgação em geral até o quinto dia útil do mês seguinte) |
| Cobertura | 2002-01 a em-curso |
| Unidade (uma linha) | cadastro de um investidor em uma instituição financeira |
| Granularidade | espacial: município (cidade e UF); temporal: data de adesão |
| Formato bruto | CSV em UTF-8, separador ponto e vírgula, datas DD/MM/AAAA; um CSV por período de adesão (até 2017 e um por ano a partir de 2018) |
| Estado no lake | convertido |
| Partições | `periodo` |
| Chave | — |
| Colunas | 11 |
| Unidades de medida | — |
| Dados pessoais | `codigo_investidor` (identificador pseudonimizado do investidor (código numérico da fonte)); `data_adesao` (data (data de adesão ao programa)); `estado_civil` (estado civil); `sexo` (sexo); `profissao` (profissão); `idade_investidor` (idade); `sigla_uf` (localização (UF)); `nome_municipio` (localização (cidade)); `nome_pais` (localização (país)) |
| Eras | 2018-01: os arquivos passam a ser separados por ano de adesão (antes, um único arquivo até 2017) |
| Revisado em | 2026-11-10 |
| Versão do fetcher | 5.0.0 |

## Origem e coleta

- O fetcher consulta o catálogo CKAN do Tesouro Transparente (conjunto `investidores-do-tesouro-direto`) e baixa os recursos em CSV: um arquivo "até 2017" e um por ano de adesão de 2018 em diante. Os recursos ZIP, a base completa em GZ e o PDF de metadados não são baixados.
- No bruto: `investidores-do-tesouro-direto-ate-2017@…csv` e `investidores-do-tesouro-direto-de-AAAA@…csv`, com carimbo de data de modificação do recurso. O lake converte a versão mais recente de cada período.
- Os dados chegam do MF/STN a partir de arquivos enviados pela B3. A fonte gera o arquivo todo mês.

## Conteúdo

- Uma linha por código de investidor e cadastro. Na amostra converti três arquivos (`ate-2017`, `2018` e `2026`): 10.176.339 linhas, 7.857.386 códigos distintos; 1.555.335 códigos aparecem em mais de uma linha, e 137.400 linhas são cópias exatas de outras (conferido em 2026-11-10, só nesses três arquivos).
- O período do arquivo é o **ano de adesão**: cada arquivo contém só adesões do seu ano (`2018`: de 2018-01-01 a 2018-12-31; `2026`: de 2026-01-01 a 2026-09-30; `ate-2017`: de 1900-01-01 a 2017-12-31).
- Cobertura nominal: a fonte anuncia dados desde jan/2002; a primeira adesão real vista foi em 2002-01-03. Há ainda adesões com data `1900` (821.380 das 3.261.185 linhas do arquivo `ate-2017`): a fonte atribui 1900 a pessoas jurídicas cadastradas (nota do dicionário oficial), mas não explica por que o volume é tão grande, e este documento não verifica a explicação.
- Disponibilidade no bruto (2026-11-10): `ate-2017` e 2018 a 2026; o arquivo de 2021 tem versão de maio de 2026, as demais de setembro e outubro de 2026.

## Variáveis

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `codigo_investidor` | `Codigo do Investidor` | texto | Código identificador do investidor, numérico e sem zeros à esquerda; o mesmo código liga o cadastro às operações e pode repetir quando o investidor tem cadastro em mais de uma instituição. | — | — |
| `data_adesao` | `Data de Adesao` | data | Data de adesão do investidor ao Tesouro Direto. A fonte atribui 1900-01-01 a pessoas jurídicas cadastradas. | — | — |
| `estado_civil` | `Estado Civil` | texto | Estado civil do investidor, como a fonte publica (por exemplo, Solteiro(a), Casado(a) com brasileiro(a) nato(a), União estável); Não se aplica para instituições de caridade. | — | — |
| `sexo` | `Genero` | texto | Sexo do investidor: M (masculino), F (feminino) ou N (não se aplica, instituições de caridade). | — | — |
| `profissao` | `Profissao` | texto | Profissão do investidor, texto livre padronizado pela fonte, em maiúsculas e sem acento; Não se aplica para instituições de caridade. | — | — |
| `idade_investidor` | `Idade` | inteiro | Idade do investidor na data da extração. A fonte publica três dígitos com zeros à esquerda (061); registros 000 (ou 00*) têm erro de cadastro, segundo a fonte, e valem 0 aqui. | anos | — |
| `sigla_uf` | `UF do Investidor` | texto | Sigla da unidade da federação do investidor (duas letras). A fonte traz dois espaços em raros registros, que viram nulo. | — | — |
| `nome_municipio` | `Cidade do Investidor` | texto | Nome do município do investidor, em maiúsculas e sem acento, como a fonte publica (até 30 posições). | — | — |
| `nome_pais` | `Pais do Investidor` | texto | Nome do país do investidor, como a fonte publica (BRASIL em todos os registros observados). | — | — |
| `conta_ativa` | `Situacao da Conta` | lógico | Verdadeiro quando a conta do investidor está ativa (A na fonte) e falso quando está desativada (D). Reflete a data da extração, não a da adesão. | — | — |
| `operou_ultimos_12_meses` | `Operou 12 Meses` | lógico | Verdadeiro quando o investidor realizou alguma operação nos 12 meses anteriores à data da extração (S na fonte) e falso caso contrário (N). | — | — |

## No lake

- Dataset `tesouro-direto/investidores-do-tesouro-direto`, particionado por `periodo`: `periodo=ate-2017`, `periodo=2018`, … `periodo=2026`, um Parquet por arquivo.
- O valor da partição vem do **nome do arquivo** (`…-de-2019@…csv` vira `periodo=2019`; `…-ate-2017@…csv` vira `periodo=ate-2017`), nunca do conteúdo. Como `ate-2017` não é número, a partição é texto neste dataset.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/investidores-do-tesouro-direto.columns.toml`), que também guarda o nome de cada coluna na fonte (`Genero` vira `sexo`, `UF do Investidor` vira `sigla_uf`, `Cidade do Investidor` vira `nome_municipio`, `Situacao da Conta` vira o lógico `conta_ativa`). Uma coluna nova na fonte faz a conversão falhar até o contrato declará-la.
- Nulos: dois espaços em `sigla_uf` (raros registros na fonte) viram nulo, por sentinela declarada no contrato; `nome_municipio` fica nulo quando a fonte o deixa vazio. Os 69.431.110 registros do lake anterior passam pelo contrato sem nenhuma falha de conversão (conferido em 2026-12-17).
- Não há chave: o mesmo código se repete (ver Conteúdo).

## Cuidados de uso

- **Dados individuais.** Cada linha é um investidor. O código é numérico e a fonte não traz nome nem CPF, mas a combinação de cidade, idade, profissão e data de adesão pode ser identificadora; trate como dado pessoal.
- **Tipos.** O Parquet é tipado (veja a tabela Variáveis): datas são `date`, quantidades e valores em reais são `decimal` exatos (somam sem erro de arredondamento) e a idade é inteira (a fonte publica três dígitos com zeros à esquerda) e `conta_ativa` e `operou_ultimos_12_meses` são lógicos (`A`/`D` e `S`/`N` na fonte). Um valor fora do formato declarado derruba a conversão do arquivo; só uma fração mínima (0,1%) vira nulo, e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- **Linhas repetidas.** O mesmo código aparece em mais de uma linha (1.555.335 códigos na amostra de três arquivos), e há linhas idênticas (137.400). Para contar investidores, conte códigos distintos, não linhas.
- **Data 1900 e idade 000.** 821.380 linhas do arquivo `ate-2017` têm adesão em 1900; 3.230 têm idade `000` (conferido em 2026-11-10). A fonte documenta o 1900 (pessoas jurídicas) e a idade com `00*` (erro de cadastro).
- **Idades implausíveis.** 81 linhas têm idade acima de 110 anos.
- **Situação e período.** `situacao_da_conta` e `operou_12_meses` refletem a data da extração, não a do ano de adesão.
- **Período = ano de adesão**, não ano do dado. O arquivo `ate-2017` junta quase duas décadas.
- **Revisões.** O Tesouro Nacional informa que os valores podem ser revistos por alteração da base primária, estornos ou erros de consolidação. O lake guarda só a versão mais recente de cada arquivo.

## Exemplos

Número de investidores distintos que aderiram por ano nos arquivos convertidos (contagem por código, sem listar nenhum investidor):

```python
import polars as pl

inv = pl.scan_parquet(
    "lake/tesouro-direto/investidores-do-tesouro-direto/**/*.parquet",
    hive_partitioning=True,
)
por_periodo = (
    inv.group_by("periodo")
    .agg(pl.col("codigo_investidor").n_unique().alias("investidores"))
    .sort("periodo")
    .collect()
)
```

## Referências

- Conjunto no Tesouro Transparente: https://www.tesourotransparente.gov.br/ckan/dataset/investidores-do-tesouro-direto
- Metadados em PDF: https://www.tesourotransparente.gov.br/ckan/dataset/48a7fd9d-78e5-43cb-bcba-6e7dcaf2d741/resource/9243a43c-31cd-4984-8129-55768fb780f5/download/investidoresdotesourodireto-metadados.pdf
