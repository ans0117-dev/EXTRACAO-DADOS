**Manual de Operação e Validação**

Este manual documenta o mapeamento dos dados, estrutura do projeto, instruções de operação e passos de teste/validação para o projeto `extracao-dados`.

**Resumo**

- **Propósito**: Extrair dados de tabelas de frete (planilha Excel), gerar artefatos JSON/SQL, importar para SQLite e expor via API (FastAPI/SQLModel). Também fornece UI para criação de relatórios e dashboard para CRUD.
- **Local**: `D:\projetos\extracao-dados` (workspace local).

**1. Mapeamento de Dados (Modelos ↔ Tabelas ↔ Campos)**

- `Zona` (model em `app/models.py`) ↔ tabela `zonas_tarifarias`
  #+ Manual de Operação e Validação

  Este manual documenta o mapeamento dos dados, a estrutura do projeto, instruções de operação e passos de teste/validação para o projeto `extracao-dados`.

  ## Resumo

  - **Propósito**: Extrair dados de tabelas de frete (planilha Excel), gerar artefatos JSON/SQL, importar para SQLite e expor via API (FastAPI/SQLModel). Também fornece UI para criação de relatórios e dashboard para CRUD.
  - **Local**: `D:\projetos\extracao-dados` (workspace local).

  ## 1. Mapeamento de Dados (Modelos ↔ Tabelas ↔ Campos)

  - `Zona` (model em `app/models.py`) ↔ tabela `zonas_tarifarias`
    - `codigo` (pk, string)
    - `regiao` (string)
    - `descricao` (string)
    - `uf` (string)
    - `excedente_kg` (float)
    - `gris` (float)
    - `advalorem` (float)

  - `Preco` ↔ tabela `precos_por_peso`
    - `id` (pk, int)
    - `zona_codigo` (string) — FK lógica para `zonas_tarifarias.codigo`
    - `peso_kg` (int)
    - `valor` (float)

  - `Cidade` ↔ tabela `cidades`
    - `id` (pk, int)
    - `cidade`, `uf`, `cep_inicial`, `cep_final`
    - `zona`, `zona_codigo` (ligação a `zonas_tarifarias`)
    - `prazo_dias`, `excedente_kg`, `gris`, `advalorem`, `emex`

  > Observação: Os nomes das tabelas devem ser usados pelas rotas de relatório (`/report/...`) — a UI mapeia `zonas`, `precos`, `cidades` para `zonas_tarifarias`, `precos_por_peso`, `cidades`.

  ## 2. Estrutura do Projeto (resumo)

  - `app/` — API FastAPI e modelos (`app/main.py`, `app/models.py`).
  - `app/static/` — arquivos estáticos: `report.html`, `report.js`, `dashboard.html`, `dashboard.js`.
  - `scripts/` — utilitários: `gerar_frete.py` (extrator), `import_sqlite.py` (importador), `bump_version.py` (gerenciamento de versão).
  - `sql/` — DDL e scripts SQL (`ddl_sqlite.sql`).
  - `data/` — planilha de origem (`TABELA-ESTUDO.xlsx`) e artefatos `.json`, `.sql`, `frete.db`.
  - `docs/` — documentação adicional; aqui criamos `docs/MANUAL.md`.
  - `logs/` — logs de execução (ignorados pelo Git por padrão).
  - `tests/` — scripts de teste/integration (TestClient wrappers).
  - Arquivos de gestão: `pyproject.toml`, `VERSION`, `CHANGELOG.md`, `requirements.txt`.

  ## 3. Operação (como rodar localmente)

  ### Pré-requisitos

  - Python >= 3.10

  Reformat MANUAL.md, fix duplicated content and normalize ordered lists to use '1.'
