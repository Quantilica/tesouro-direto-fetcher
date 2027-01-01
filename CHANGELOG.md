# Changelog

Todas as mudanças notáveis deste projeto serão documentadas neste arquivo.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [7.0.1] - 2027-01-01

### Alterado

- **O que era cópia local passa a vir do `quantilica-core` e do `quantilica-analytics` (kit do fetcher).** `cli.py` usa `load_host_app`/`standalone_main`; o `convert` do plugin vem de `lazy_lake_convert`; `contrato()` e a mensagem de erro em uma linha usam `load_packaged_contract` e `one_line` do `quantilica-analytics`; o `ConvertResult` local dá lugar ao de `quantilica.analytics.lake`. Os testes de molde (identidade, CLI autônoma, `convert` sem o extra e documentação) viram uma classe de `quantilica.core.testing`; o que é próprio da fonte continua nos testes daqui. Nada muda na saída dos comandos. Os pisos sobem para `quantilica-core>=0.45.0` e `quantilica-analytics>=0.25.0`.

## [7.0.0] - 2026-12-30

### Alterado

- **BREAKING (para quem lê o lake): `estoque-do-tesouro-direto`: `mes_estoque` (texto `MM/AAAA`) vira `competencia` (`date`, primeiro dia do mês).** O motor de conversão já lia `MM/AAAA` (formato `mmaaaa`), então o contrato passa a declará-lo e a coluna ganha o nome do glossário do lake (`competencia`). Contrato em versão 3. O texto original não precisa de coluna irmã: `07/2021` e `2021-07-01` guardam a mesma informação. Mapa de renomeação para o catálogo do portal: `mes_estoque` para `competencia`. Quem lia `mes_estoque` troca o nome e deixa de converter o texto (`str.to_date("%m/%Y")`); o lake só muda quando o `estoque-do-tesouro-direto` for reconstruído (um só Parquet; `convert` reconverte sozinho, porque o contrato mudou). Nenhum outro dataset muda, e nenhum mart do `quantilica-pipelines` lê o estoque. Não exige piso novo do `quantilica-analytics` (o `mmaaaa` já existe no piso atual, 0.22.1).
- A chave natural do estoque passa a ser `tipo_titulo`, `data_vencimento_titulo` e `competencia`.

## [6.0.0] - 2026-12-28

### Adicionado

- **Contrato de colunas por dataset** (`src/tesouro_direto_fetcher/contratos/<dataset_id>.columns.toml`, empacotado com o fetcher e lido por `tesouro_direto_fetcher.lake.contrato()`): nomes descritivos, nome na fonte, tipo, formato, sentinelas, descrição e unidade de cada coluna dos oito datasets. A tabela Variáveis das páginas em `docs/datasets/` passa a derivar dele.
- Teste do catálogo (`GROUPS`, apelidos e a seleção de CSV do CKAN), sem rede.

### Alterado

- **BREAKING (para quem lê o lake): o Parquet passa a ser tipado e os nomes das colunas mudam** (`contract_version` 2, `quantilica.schema_version` 2). Datas viram `date`, quantidades e valores em reais viram `decimal` exato, taxas viram `float64`, `idade` vira `int32` e os indicadores `S`/`N` e `A`/`D` viram lógicos. Exemplos de nomes: `codigo_do_investidor` → `codigo_investidor`, `vencimento_do_titulo` → `data_vencimento_titulo`, `valor_da_operacao` → `valor_operacao`, `pu` → `valor_unitario_titulo`, `uf_do_investidor` → `sigla_uf`, `situacao_da_conta` → `conta_ativa`. Um lake gerado por versões anteriores precisa ser reconstruído (`convert --force` não basta: misturaria colunas antigas e novas).
- Uma coluna do CSV que o contrato não declara faz a conversão do arquivo falhar, com o nome da coluna na mensagem; antes ela era gravada como texto.
- O extra `analysis` passa a depender de um `quantilica-analytics` (e de um `quantilica-core`) com contrato de colunas tipado (`DataContract.from_toml`, `SCHEMA_VERSION`): os pisos são `quantilica-analytics>=0.22.1` (era 0.16.0) e `quantilica-core>=0.36.0` (era 0.30.0). No grupo `dev`, `typer` sobe para 0.15.4 (a 0.15.0 a 0.15.3 não funcionam com o `click` atual: `--help` falha com `Parameter.make_metavar() missing 1 required positional argument: 'ctx'`) e `quantilica-core[docs]` para 0.36.0.
- A mensagem de erro de conversão de um arquivo passa a ter todas as linhas do erro do motor (antes, só a primeira), para que a coluna que falhou apareça.
- Os dados de teste saíram de `tests/data/` para `tests/fixtures/`.
- `make_plots.py` virou `scripts/make_plots.py` e grava em `docs/plots/` (antes `plots/` na raiz).
- O índice próprio do pacote passa a vir antes do PyPI na resolução do `uv`: o que o índice hospeda vem só dele (um homônimo registrado no PyPI não é escolhido) e o que ele não hospeda cai no PyPI.
- Publicação: a tag precisa ser a versão do `pyproject.toml` e a suíte (matriz completa, `pyright` bloqueante) tem de passar antes de compilar e publicar; o build atesta a procedência (SLSA) de wheel e sdist e publica o `METADATA` do wheel (PEP 658).
- CI: o push e o PR rodam Python 3.12 e 3.14 (a matriz completa, com o 3.13, fica na tag e no agendamento); o `ruff` ganha teto de complexidade (o código que já passava do limite fica listado e a lista só diminui); os hooks de `pre-commit` e `pre-push` usam o `ruff` já instalado, sem `uv run`.
- O Dependabot passa a agrupar as atualizações das Actions numa só proposta (mensal, uma aberta por vez); a verificação de dependências do `uv` sai da configuração.
- README e `docs/README.md` descrevem o Parquet tipado e o contrato de colunas (antes diziam que todas as colunas eram texto).

## [5.3.2] - 2026-12-07

### Alterado

- Declara cadência `"weekdays"` (dias úteis) nos metadados do plugin (`FetcherInfo.cadencia`) e eleva o requisito mínimo de `quantilica-core` para `>=0.30.0`.

## [5.3.1] - 2026-12-01

### Alterado

- **Conversão para o lake mais rápida.** O build abre uma única conexão DuckDB por dataset (`LakeWriter.session()` do `quantilica-analytics` 0.16.0), em vez de uma por arquivo (um por período nos datasets particionados). O resultado no lake é o mesmo; a economia é de 10 a 35 ms por arquivo. O piso de `quantilica-analytics` sobe para 0.16.0.

## [5.3.0] - 2026-11-28

### Alterado
- Os leitores (`read_prices`, `read_stock`, `read_investors`, `read_operations`, `read_sales`, `read_buybacks` e derivados) leem o CSV por `quantilica.analytics.reader.read_csv_resilient` (inclusive em blocos, com `lazy=True`), em vez de `pl.read_csv`/`pl.scan_csv`. A saída não muda (teste contra um golden da leitura anterior); um arquivo em cp1252/latin-1 passa a ser lido, com aviso no log, em vez de falhar.
- Requer `quantilica-analytics>=0.10.0` (antes `>=0.5.0`): é a versão do `read_csv_resilient` com `lazy=True` e sem recuo silencioso de encoding.
- CI e infraestrutura alinhados ao template (fetcher-template v0.2.1).

### Adicionado
- Testes: identidade do registro conferida.

### Corrigido
- `plugin`: `list_datasets` só aceitava recurso do CKAN com `format == "CSV"` (exato) e quebrava com `AttributeError` se o `format` viesse `None`. Agora o rótulo é comparado sem diferenciar maiúsculas nem espaços (`csv`, ` Csv `, `text/csv`), `None` ou ausente é tratado, e o recurso cuja URL termina em `.csv` (sem a query) entra quando o rótulo vem vazio ou ausente (com rótulo de outro formato a extensão não vale, para um CSV de dicionário ou de metadados não quebrar o `convert`). O recurso ignorado deixa de sumir em silêncio: um WARNING por grupo traz nome, formato e URL de cada um quando o rótulo não é de documentação conhecida (PDF, XLS(X), JSON, XML, HTML, ZIP, GZ, GZIP, TAR, 7Z...) ou quando nenhum CSV foi selecionado (catálogo vazio), e um INFO traz os de documentação. Recurso sem URL é ignorado e avisado em vez de `KeyError`.
- CI: o pyproject declara o PyPI antes do índice Quantilica (`[[tool.uv.index]]`), e o workflow perde `--index` e `--index-strategy`. Com a estratégia padrão `first-index`, o `uv sync` só consulta o índice para o que não está no PyPI (`quantilica-analytics`) e deixa de receber o 503 intermitente que o GitHub Pages devolve a caminhos inexistentes.

## [5.2.0] - 2026-11-14

### Adicionado
- O fetcher declara os fatos da fonte (`FetcherInfo`: id canônico, apelidos, órgão, licença, página e cadência) para o registro de fetchers da Quantilica.

### Alterado
- Requer `quantilica-core>=0.19.0` (e `quantilica-cli>=0.17.0` como host).

## [5.1.0] - 2026-11-10

### Adicionado
- Documentação dos dados em `docs/`, conforme a norma de documentação dos dados: página da fonte, página e dicionário de todas as variáveis e esquema de referência para cada um dos oito datasets. Um teste a verifica.

## [5.0.0] - 2026-11-06

### Corrigido
- Falha ao consultar o catálogo do Tesouro Transparente (conexão recusada ou resetada, resposta de erro) deixa de ser silenciada: o erro é registrado com o motivo e propagado, em vez de o `sync` terminar com sucesso sem baixar nada.

### Removido
- Módulo `tesouro_direto_fetcher.converter` (`convert_to_parquet`): a conversão para Parquet é feita pelo comando `convert` (lake particionado), que já substituía esse caminho. Os arquivos já gravados no lake não mudam de nome nem de formato.

## [4.2.1] - 2026-11-04

### Corrigido
- Sem o extra `analysis`, o comando `convert` termina com código 1 e a instrução de instalação (`quantilica install tesouro-direto --extra analysis`), sem traceback.

### Alterado
- O diretório de saída padrão (`/data/tesouro-direto`) passa a ser declarado explicitamente no plugin; o valor não muda.
- Os tipos das chaves de partição vêm de `partition_types_for` do `quantilica-core`, com resultado idêntico no lake.

## [4.2.0] - 2026-11-04

### Corrigido
- Política de frescor volta a F2 (`HEAD_FALLBACK_GET`): `REMOTE_ONLY` (F3, para fontes sem validadores) causava re-download diário de fontes com Last-Modified/ETag, porque descartava o Last-Modified e o nome do arquivo caía em `@hoje`.

### Alterado
- Exige `quantilica-core>=0.16.0`.

## [4.1.0] - 2026-10-29

### Adicionado
- O conversor do lake passa a cobrir estoque (`estoque`), taxas dos títulos ofertados
  (`taxas`), vendas (`vendas`) e, a partir da pasta de resgates, pagamento de cupom
  (`cupons`), recompras (`recompras`) e vencimentos (`vencimentos`), cada um como um
  retrato único, sem a partição `periodo`.

## [4.0.0] - 2026-10-27

### Alterado
- **Incompatível:** `convert` deixa de gravar um `.parquet` ao lado de cada CSV e passa a escrever num lake de Parquet particionado no estilo Hive: `<lake>/tesouro-direto/<dataset_id>/periodo=<periodo>/<arquivo>.parquet`. Só os microdados de investidores e de operações são convertidos; a partição `periodo` vem do nome do arquivo (`...-de-2019` → `periodo=2019`, `...-ate-2017` → `periodo=ate-2017`) e não é gravada dentro do Parquet. Cada dataset ganha um `_dataset.json` com o descritor, e cada Parquet leva os metadados de proveniência (`quantilica.*`). Não há modo de layout antigo; reconverta os CSVs no novo layout.
- **Incompatível:** `convert` e `pipeline` passam a usar os comandos padrão do ecossistema. Em vez do argumento posicional `<data_dir>`, `convert` recebe `-i/--input` (diretório dos CSVs), `--lake` (raiz do lake, com `-o/--output` como sinônimo; padrão `QUANTILICA_LAKE_DIR`), `--dataset` (repetível) e `--force`. `pipeline` ganha `--lake` (`--parquet-dir` segue aceito). O relatório final mostra arquivos convertidos, pulados e com erro, e o comando sai com código 1 se houver erro.
- As colunas do lake são gravadas como texto, com nomes normalizados; em investidores, `idade` é renomeada para `idade_do_investidor`.

### Adicionado
- `tesouro_direto_fetcher.lake` (requer o extra `analysis`): `converter.convert(input_dir, lake_dir, datasets=None, force=False)` devolve as contagens `converted` e `skipped` e a lista `errors`.
- Idempotência por `sha256`: um CSV já presente no lake com o mesmo `sha256` é pulado, e uma nova publicação do mesmo período substitui o Parquet anterior em vez de acumular arquivos.
- CSVs sem as colunas obrigatórias (por exemplo, uma página HTML de erro salva como CSV) são recusados sem interromper os demais arquivos.
- Ponto de entrada `quantilica.lake` (`tesouro-direto`), para ferramentas localizarem o conversor sem importar o pacote.
- Dependência `quantilica-core` atualizada para `>=0.13.0` e, no extra `analysis`, `quantilica-analytics` para `>=0.5.0`: são as primeiras versões com o contrato e o escritor do lake.

## [3.2.4] - 2026-10-20

### Corrigido
- Sem o extra `analysis`, importar `tesouro_direto_fetcher.reader`, `.analytics`, `.fast_returns`, `.plot` ou `.converter` levantava `ModuleNotFoundError` cru (ou, no `converter`, uma mensagem em inglês em outro formato). Agora todos levantam `ImportError` acionável no padrão do ecossistema: `<módulo> requer o extra 'analysis': uv add 'tesouro-direto-fetcher[analysis]' --index https://index.quantilica.com/simple/`. Com o extra instalado, nada muda.
- `make_plots.py`: linhas longas quebradas (E501).

## [3.2.3] - 2026-10-20

### Corrigido
- Injeção de metadados de proveniência (`quantilica.*`) no esquema Parquet em `to_parquet`.
- Remoção de duplicidades em `analytics.py`.
- `src/tesouro_direto_fetcher/py.typed` esvaziado conforme PEP 561.

### Alterado
- Dependências atualizadas: `quantilica-core>=0.12.0` e `quantilica-analytics>=0.4.0`.

## [3.2.2] - 2026-10-14

### Corrigido
- `plugin.py`: a dica de instalação do extra `analysis` mandava `pip install tesouro-direto-fetcher[analysis]`, que não funciona para fetchers do Fluxo B (fora do PyPI), e o Rich ainda engolia o `[analysis]` por tratá-lo como marcação, deixando só `pip install tesouro-direto-fetcher`. Agora a mensagem é `quantilica install td --extra analysis`.
- `cli.py`: mensagem do guard corrigida para `quantilica install td` (chave
  canônica do registro; `tesouro-direto` não resolve para a distribuição).

### Alterado
- `README.md`: a seção de instalação deixa de mandar `pip install` (fetchers do Fluxo B não estão no PyPI) e passa a mostrar `quantilica install td` (com `--extra analysis`) e `uv add --index` para uso como biblioteca.
- `cli.py` protege o import do plugin; sem o host a CLI standalone sai com código 1 e orienta `quantilica install td`.
- `cli.py`: removido `configure_cli_logging` do wrapper (o plugin já configura
  logging via `setup_rich_logging` em todos os comandos).

## [3.2.1] - 2026-08-31
### Corrigido
- Quitação de dívida de lint: E501 em docstrings/comentários, `zip()` agora com `strict=False` explícito (B905, sem mudança de comportamento), variável de loop não usada renomeada (B007).

## [3.2.0] - 2026-08-07
### Alterado
- Refatoração arquitetural: Remoção de dependências (`quantilica-cli` e `quantilica-catalog`) e limpeza de imports. Os fetchers agora são pacotes de extração puros, dependendo estritamente do `quantilica-core`.

## [3.0.2] - 2026-07-29

### Corrigido

- Correção de importação do conversor na ausência de extras de análise, lançando ImportError em vez de AttributeError.
- Adicionadas verificações SkipTest no unittest em testes que dependem de polars para evitar quebras em ambientes de CI onde extras de análise não estão instalados.

## [3.0.1] - 2026-07-29

### Corrigido

- Correção de inferência do dataset de recompras, mapeando a palavra-chave "recompras" no nome do arquivo para o leitor `read_buybacks`.
- Implementação de tratamento de fallback dinâmico para o diretório padrão de saída se `/data` não for gravável.
- Resiliência na renomeação de colunas do Polars no método `_process` do leitor e mapeamento da nova coluna de data de liquidação de venda (`"Data de Liquidacao da Venda"`).

## [3.0.0] - 2026-05-19

Primeira entrada em formato Keep a Changelog; documenta o estado do pacote nesta
versão.

### Adicionado

- Download assíncrono de dados históricos do Tesouro Direto via API CKAN (Tesouro
  Transparente), com leitores especializados por tipo de dataset.
- Gráficos prontos com Altair (extra opcional `[analysis]`, que adiciona Polars e
  Altair).

**Histórico anterior.**

Versões até a 3.0.0 antecedem a adoção deste changelog e estão registradas nas
tags do repositório: 2.1.1 (2026-02-09), 2.0.0 (2026-01-31), 1.1.2 (2026-01-07),
1.0.0 (2025-12-31), 0.2.2 (2024-03-09), 0.1.0 (2020-05-13).
