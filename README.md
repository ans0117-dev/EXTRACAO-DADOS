# Projeto: Extração de Dados - Frete ICARO

Resumo

- Script de extração para planilhas ICARO e API FastAPI para consulta/CRUD.

Layout da árvore (padrão após reestruturação)

```
./
  README.md
  VERSION
  pyproject.toml
  requirements.txt
  .gitignore
  scripts/            # scripts executáveis (gerar/import)
    gerar_frete.py
    import_sqlite.py
  app/                # FastAPI application
    __init__.py
    main.py
    models.py
  sql/                # DDL e scripts SQL
    ddl_sqlite.sql
  data/               # dados e outputs (geralmente ignorado pelo git)
    TABELA-ESTUDO.xlsx
    frete_icaro_completo.json
    frete_icaro_completo.sql
    frete.db
  docs/               # documentação / coleções Postman
    postman_collection.json
  tests/
  venv/               # ambiente virtual (ignorado pelo .gitignore)
```

Como executar (dev)

1. Ative o venv (Windows PowerShell):

```
.\venv\Scripts\Activate.ps1
```

2. Instale dependências (caso não tenha instalado):

```
pip install -r requirements.txt
```

3. Gerar os artefatos a partir da planilha (coloque o arquivo .xlsx em `data/`):

```
python .\scripts\gerar_frete.py
```

4. Importar resultado para SQLite:

```
python .\scripts\import_sqlite.py --db data\frete.db --json data\frete_icaro_completo.json --wipe
```

5. Iniciar API (com chave opcional):

```
# Exemplo:
# $env:API_KEY='SUA_CHAVE'
# python -m uvicorn app.main:app --reload --port 8001
```

Boas práticas

- Mantenha arquivos binários e saídas em `data/` e fora do Git.
- Use `--wipe` no importador para recriar tables quando necessário.

Contato

- anderson-0117 <anderson.nscsousa@gmail.com>
