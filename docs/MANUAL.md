**Manual de Operação e Validação**

Este manual documenta o mapeamento dos dados, estrutura do projeto, instruções de operação e passos de teste/validação para o projeto `extracao-dados`.

**Resumo**

- **Propósito**: Extrair dados de tabelas de frete (planilha Excel), gerar artefatos JSON/SQL, importar para SQLite e expor via API (FastAPI/SQLModel). Também fornece UI para criação de relatórios e dashboard para CRUD.
- **Local**: `D:\projetos\extracao-dados` (workspace local).

**1. Mapeamento de Dados (Modelos ↔ Tabelas ↔ Campos)**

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

Observação: Os nomes das tabelas devem ser usados pelas rotas de relatório (`/report/...`) — a UI mapeia `zonas`, `precos`, `cidades` para `zonas_tarifarias`, `precos_por_peso`, `cidades`.

**2. Estrutura do Projeto (resumo)**

- `app/` — API FastAPI e modelos (`app/main.py`, `app/models.py`).
- `app/static/` — arquivos estáticos: `report.html`, `report.js`, `dashboard.html`, `dashboard.js`.
- `scripts/` — utilitários: `gerar_frete.py` (extrator), `import_sqlite.py` (importador), `bump_version.py` (gerenciamento de versão).
- `sql/` — DDL e scripts SQL (`ddl_sqlite.sql`).
- `data/` — planilha de origem (`TABELA-ESTUDO.xlsx`) e artefatos `.json`, `.sql`, `frete.db`.
- `docs/` — documentação adicional; aqui criamos `docs/MANUAL.md`.
- `logs/` — logs de execução (ignorados pelo Git por padrão).
- `tests/` — scripts de teste/integration (TestClient wrappers).
- Arquivos de gestão: `pyproject.toml`, `VERSION`, `CHANGELOG.md`, `requirements.txt`.

**3. Operação (como rodar localmente)**

Pré-requisitos

- Python >= 3.10
- Crie e ative virtualenv (PowerShell):

```
python -m venv .\venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Inicializar banco (opcional — se já tiver `data/frete.db` pode pular)

- Como importar o JSON gerado para SQLite (exemplo):

```
python scripts/import_sqlite.py --json data/frete_icaro_completo.json --db data/frete.db --ddl sql/ddl_sqlite.sql
```

Iniciar API (modo desenvolvimento com reload)

```
# no PowerShell
New-Item -ItemType Directory -Force -Path .\logs
Start-Process -FilePath .\venv\Scripts\python.exe -ArgumentList '-m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001' -RedirectStandardOutput .\logs\server.log -RedirectStandardError .\logs\server.err -NoNewWindow
```

Verificar logs: `Get-Content .\logs\server.err -Tail 100` ou `Get-Content .\logs\server.log -Tail 200 -Wait`.

Abrir UI

- Dashboard CRUD: `http://127.0.0.1:8001/dashboard/dashboard.html`
- Report Builder: `http://127.0.0.1:8001/report-ui/report.html`

Se a API exigir chave (variável `API_KEY`) definir antes de iniciar o servidor:

```
#$env:API_KEY='SUA_CHAVE'
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

**4. Endpoints importantes e uso**

- `GET /zonas?limit={n}&offset={o}` — lista zonas (objeto `Zona`).
- `POST /zonas` — criar zona (body = JSON `Zona`).
- `PUT /zonas/{codigo}` — atualizar.
- `DELETE /zonas/{codigo}` — excluir.

- `GET /precos` — lista preços, filtro `zona` opcional.
- `POST /precos`, `PUT /precos/{id}`, `DELETE /precos/{id}` — CRUD preços.

- `GET /cidades` — lista cidades.

- Relatórios:
  - `GET /report/schema` — retorna tabelas e colunas disponíveis.
  - `GET /report/preview?table={table}&cols={col1,col2}&limit={n}` — preview de linhas.
  - `POST /report/generate` (body JSON: `{ "table":"cidades", "columns": ["id","cidade"], "format":"csv" }`) — gera CSV/XLSX e retorna stream.

**5. Testes e Validação (passo a passo)**

Objetivo: validar que o extrator, importador e API estão funcionando corretamente.

Passo A — Validar extrator

1. Rode o extrator (se aplicável):

```
python scripts/gerar_frete.py --input data/TABELA-ESTUDO.xlsx --out-json data/frete_icaro_completo.json --out-sql data/frete_icaro_completo.sql
```

2. Verifique que `data/frete_icaro_completo.json` foi criado e tem registros (ex.: `Get-Content data\frete_icaro_completo.json | Select-Object -First 1`).

Passo B — Importador/DDL

1. Aplique o DDL e importe o JSON:

```
python scripts/import_sqlite.py --json data/frete_icaro_completo.json --db data/frete.db --ddl sql/ddl_sqlite.sql
```

2. Verifique esquema e contagens com sqlite3 (ou `sqlmodel`):

```
sqlite3 data/frete.db "SELECT count(*) FROM cidades;"
```

Passo C — Validar API (automático)

1. Rodar testes existentes (há scripts `tests/run_api_tests_client.py`):

```
python tests/run_api_tests_client.py
```

ou com pytest se preferir:

```
pytest -q
```

2. Testes manuais via PowerShell / curl:

```
# Exemplo PowerShell
Invoke-RestMethod 'http://127.0.0.1:8001/zonas?limit=3'

# Gerar relatório CSV (exemplo)
$body = @{ table='cidades'; columns = $null; format='csv' } | ConvertTo-Json
Invoke-WebRequest -Uri 'http://127.0.0.1:8001/report/generate' -Method POST -Body $body -ContentType 'application/json' -OutFile .\logs\relatorio.csv
```

Passo D — Testes manuais do dashboard

1. Abra `http://127.0.0.1:8001/dashboard/dashboard.html`.
2. Selecione `recurso = cidades` e clique `Refresh` — verifique listagem.
3. Para criar: cole JSON válido no campo e clique `Criar` — verifique se soma na listagem.
4. Para deletar: clique `Excluir` em um registro de teste criado.

Checklist de Validação

- Extrator criou JSON com X registros.
- Importador criou/atualizou `data/frete.db` e tabelas (`cidades`, `zonas_tarifarias`, `precos_por_peso`).
- Endpoints `GET` retornam 200 e payloads esperados.
- `report/preview` retorna amostra válida para tabelas existentes.
- `report/generate` gera CSV/XLSX baixável.
- Dashboard consegue criar/atualizar/deletar registros.

**6. Logs e depuração**

- Locais de logs: `logs/server.log` (stdout do uvicorn), `logs/server.err` (stderr). O diretório `logs/` é ignorado pelo Git.
- Para acompanhar: `Get-Content .\logs\server.log -Tail 200 -Wait`.
- Mensagens comuns: ver startup do Uvicorn, rotas 200/400/401.

**7. Versionamento e Releases**

- Arquivos de versão: `VERSION` e `pyproject.toml` (campo `version`).
- Há um utilitário `scripts/bump_version.py` para sincronizar e mover `Unreleased` -> nova seção no `CHANGELOG.md`.

Exemplo de fluxo de release (manual):

```
python scripts/bump_version.py --set 0.2.0
git add pyproject.toml VERSION CHANGELOG.md
git commit -m "chore(release): 0.2.0"
git tag -a v0.2.0 -m "Release v0.2.0"
git push origin main --tags
```

**8. Boas práticas e recomendações**

- Não comite `logs/` ou artefatos gerados; `.gitignore` já cuida disso.
- Use `venv` para isolar dependências; compartilhe `requirements.txt` ou `requirements-lock.txt` para reproducibilidade.
- Sempre validar a API com os testes automáticos antes de criar uma release.

**9. Troubleshooting**

- Se `report/preview` retornar `400 Bad Request`: verifique o nome da `table` (deve ser o nome da tabela no DB, e.g. `cidades`, `zonas_tarifarias`, `precos_por_peso`). A UI do report mapeia nomes amigáveis; o dashboard usa as rotas REST para CRUD.
- Se servidor não sobe: verifique `logs/server.err` para tracebacks; verifique se `DATABASE_URL` aponta para `sqlite:///./data/frete.db` ou ajuste.
- Erros de dependência: reinstale pacotes a partir de `requirements.txt`.

---
Manual gerado automaticamente em `docs/MANUAL.md`.
