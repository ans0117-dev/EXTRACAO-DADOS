# Mapa Mental — Projeto extracao-dados

Este arquivo contém um mapa mental em formato Mermaid e uma versão textual hierárquica do mapa para referência rápida.

```mermaid
mindmap
  root((Extracao-dados))
    ETL
      Extrator
        Planilha Excel
        Limpeza e normalização
        Saída: JSON / SQL
      Importador
        DDL SQLite
        Import JSON -> SQLite
    API
      FastAPI
      Models (SQLModel)
      Endpoints
        zonas
        precos
        cidades
        report/schema
        report/preview
        report/generate
    UI
      Dashboard
        CRUD: zonas / precos / cidades
      Report Builder
        Seleção de campos
        Preview
        Download CSV/XLSX
    Testes
      TestClient
      pytest
      Testes manuais (PowerShell)
    Docs
      MANUAL.md
      CHANGELOG.md
      README
    Release
      scripts/bump_version.py
      VERSION / pyproject.toml
      tag e push
    Operação
      Uvicorn --reload
      logs/ (server.log, server.err)
      Variáveis: DATABASE_URL, API_KEY

```

---

## Versão textual (hierarquia)

- Extracao-dados
  - ETL
    - Extrator
      - Planilha Excel (entrada)
      - Regras de limpeza (cep, peso, números)
      - Produz: `data/*.json`, `data/*.sql`
    - Importador
      - Aplica `sql/ddl_sqlite.sql`
      - Importa JSON para `data/frete.db`
  - API
    - FastAPI + SQLModel
    - Models: `Zona` (zonas_tarifarias), `Preco` (precos_por_peso), `Cidade` (cidades)
    - Endpoints principais: CRUD para zonas/precos/cidades; `/report/*` para geração de relatórios
  - UI
    - Dashboard (`app/static/dashboard.html`) — CRUD, listagem, criação, deleção
    - Report Builder (`app/static/report.html`) — montar relatório, preview, download
  - Testes
    - TestClient para endpoints
    - Scripts de integração (`tests/`)
    - Testes manuais via PowerShell (Invoke-RestMethod / Invoke-WebRequest)
  - Documentação
    - `docs/MANUAL.md` (procedimentos e validação)
    - `docs/MINDMAP.md` (este arquivo)
  - Release & Versionamento
    - `scripts/bump_version.py` para sincronizar `VERSION` e `pyproject.toml` e atualizar `CHANGELOG.md`
  - Operação & Observabilidade
    - Iniciar: `uvicorn app.main:app --reload --host 127.0.0.1 --port 8001`
    - Logs: `logs/server.log`, `logs/server.err`
    - Configs: `DATABASE_URL`, `API_KEY`

---

## Próximos passos (opções)

- Exportar o diagrama para PNG/SVG (requer ferramenta externa — ex.: Mermaid CLI ou VS Code Mermaid Preview).
- Gerar arquivo compatível com XMind / Freemind (exportar a partir da versão textual ou criar .mm).
- Incluir o mapa mental na documentação principal (`docs/MANUAL.md`) ou no README.

Se quiser, eu exporto para PNG/SVG ou converto para formato XMind/Freemind — diga qual opção prefere.
