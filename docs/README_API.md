API REST para dados de frete

Resumo

- Servidor: FastAPI
- Banco: SQLite (por padrão `data/frete.db`)
- Endpoints principais: `/zonas`, `/precos`, `/cidades` com métodos CRUD

Instalação (no Windows PowerShell):

```
# ative seu venv se tiver
pip install -r requirements.txt

# iniciar o servidor (exemplo localhost:8001)
uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Autenticação (API Key)

- A API aceita uma API key via header `X-API-Key`.
- Para ativar a validação, defina a variável de ambiente `API_KEY` antes de iniciar o servidor.
