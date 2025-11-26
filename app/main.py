from typing import List, Optional
import os
from fastapi import FastAPI, HTTPException, Depends, Query, Request
from fastapi.responses import JSONResponse
from sqlmodel import Session, select, create_engine

from app.models import Zona, Preco, Cidade
from sqlalchemy import inspect, text
import pandas as pd
import io
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse

import logging
import os

os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(name)s %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/frete.db")
engine = create_engine(DATABASE_URL, echo=False)


def _create_app():
    app = FastAPI(title="API Frete (CRUD)")

    # Middleware simples para checagem de API Key via header 'X-API-Key'
    @app.middleware("http")
    async def api_key_middleware(request: Request, call_next):
        # permite documentação aberta quando API_KEY não for definida
        open_paths = ("/docs", "/redoc", "/openapi.json")
        if any(request.url.path.startswith(p) for p in open_paths):
            return await call_next(request)
        expected = os.getenv("API_KEY", "")
        if not expected:
            # sem API_KEY configurada -> ambiente aberto (desenvolvimento)
            return await call_next(request)
        provided = request.headers.get("x-api-key", "")
        if provided != expected:
            return JSONResponse({"detail": "Unauthorized"}, status_code=401)
        return await call_next(request)

    return app


app = _create_app()

# Serve static UI for report builder
static_dir = os.path.join(os.path.dirname(__file__), 'static')
if os.path.isdir(static_dir):
    app.mount("/report-ui", StaticFiles(directory=static_dir), name="report-ui")
    # também expõe a UI do dashboard em /dashboard
    app.mount("/dashboard", StaticFiles(directory=static_dir), name="dashboard")



def get_session():
    with Session(engine) as session:
        yield session


# ---- Report / Explorer endpoints ----
@app.get('/report/schema')
def report_schema():
    """Return list of tables and their columns."""
    insp = inspect(engine)
    tables = {}
    for t in insp.get_table_names():
        cols = [c['name'] for c in insp.get_columns(t)]
        tables[t] = cols
    return tables


@app.get('/report/preview')
def report_preview(table: str, cols: str = None, limit: int = 50):
    """Preview rows from a table. `cols` is comma-separated list or omitted for all."""
    cols_list = None
    if cols:
        cols_list = [c.strip() for c in cols.split(',') if c.strip()]
    # Whitelist validation: tabela e colunas devem existir
    insp = inspect(engine)
    valid_tables = insp.get_table_names()
    if table not in valid_tables:
        raise HTTPException(status_code=400, detail='Tabela inválida')
    valid_cols = [c['name'] for c in insp.get_columns(table)]
    if cols_list:
        for c in cols_list:
            if c not in valid_cols:
                raise HTTPException(status_code=400, detail=f'Coluna inválida: {c}')

    # Use pandas to read SQL
    with engine.connect() as conn:
        if cols_list:
            sel = ','.join([f'"{c}"' for c in cols_list])
        else:
            sel = '*'
        q = f"SELECT {sel} FROM {table} LIMIT {int(limit)}"
        df = pd.read_sql_query(text(q), con=conn)
        return df.to_dict(orient='records')


from pydantic import BaseModel


class ReportRequest(BaseModel):
    table: str
    columns: list[str] | None = None
    format: str = 'csv'  # or 'excel'


@app.post('/report/generate')
def report_generate(req: ReportRequest):
    """Generate report from table and selected columns. Returns CSV or XLSX stream."""
    table = req.table
    cols = req.columns
    fmt = req.format.lower()
    # Validate table/columns against DB schema
    insp = inspect(engine)
    if table not in insp.get_table_names():
        raise HTTPException(status_code=400, detail='Tabela inválida')
    valid_cols = [c['name'] for c in insp.get_columns(table)]
    if cols:
        for c in cols:
            if c not in valid_cols:
                raise HTTPException(status_code=400, detail=f'Coluna inválida: {c}')

    with engine.connect() as conn:
        if cols:
            cols_sql = ','.join([f'"{c}"' for c in cols])
        else:
            cols_sql = '*'
        q = f"SELECT {cols_sql} FROM {table}"
        df = pd.read_sql_query(text(q), con=conn)

    if fmt == 'excel' or fmt == 'xlsx':
        bio = io.BytesIO()
        df.to_excel(bio, index=False)
        bio.seek(0)
        return StreamingResponse(bio, media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', headers={"Content-Disposition": f"attachment; filename=report_{table}.xlsx"})
    else:
        bio = io.StringIO()
        df.to_csv(bio, index=False)
        bio.seek(0)
        return StreamingResponse(io.BytesIO(bio.getvalue().encode('utf-8')), media_type='text/csv', headers={"Content-Disposition": f"attachment; filename=report_{table}.csv"})


@app.on_event("startup")
def on_startup():
    # não cria tabelas se já existirem, mas assegura engine válido
    pass


# ===== ZONAS =====
@app.get('/zonas', response_model=List[Zona])
def list_zonas(limit: int = Query(100, ge=1, le=1000), offset: int = 0, session: Session = Depends(get_session)):
    q = select(Zona).offset(offset).limit(limit)
    return session.exec(q).all()


@app.post('/zonas', response_model=Zona)
def create_zona(z: Zona, session: Session = Depends(get_session)):
    existing = session.get(Zona, z.codigo)
    if existing:
        raise HTTPException(status_code=409, detail='Zona já existe')
    session.add(z)
    session.commit()
    session.refresh(z)
    return z


@app.get('/zonas/{codigo}', response_model=Zona)
def get_zona(codigo: str, session: Session = Depends(get_session)):
    z = session.get(Zona, codigo)
    if not z:
        raise HTTPException(status_code=404, detail='Zona não encontrada')
    return z


@app.put('/zonas/{codigo}', response_model=Zona)
def update_zona(codigo: str, payload: Zona, session: Session = Depends(get_session)):
    z = session.get(Zona, codigo)
    if not z:
        raise HTTPException(status_code=404, detail='Zona não encontrada')
    for k, v in payload.dict(exclude_unset=True).items():
        setattr(z, k, v)
    session.add(z)
    session.commit()
    session.refresh(z)
    return z


@app.delete('/zonas/{codigo}')
def delete_zona(codigo: str, session: Session = Depends(get_session)):
    z = session.get(Zona, codigo)
    if not z:
        raise HTTPException(status_code=404, detail='Zona não encontrada')
    session.delete(z)
    session.commit()
    return {"ok": True}


# ===== PREÇOS =====
@app.get('/precos', response_model=List[Preco])
def list_precos(zona: Optional[str] = None, limit: int = Query(500, ge=1, le=5000), offset: int = 0, session: Session = Depends(get_session)):
    q = select(Preco)
    if zona:
        q = q.where(Preco.zona_codigo == zona)
    q = q.offset(offset).limit(limit)
    return session.exec(q).all()


@app.post('/precos', response_model=Preco)
def create_preco(p: Preco, session: Session = Depends(get_session)):
    session.add(p)
    session.commit()
    session.refresh(p)
    return p


@app.get('/precos/{preco_id}', response_model=Preco)
def get_preco(preco_id: int, session: Session = Depends(get_session)):
    p = session.get(Preco, preco_id)
    if not p:
        raise HTTPException(status_code=404, detail='Preço não encontrado')
    return p


@app.put('/precos/{preco_id}', response_model=Preco)
def update_preco(preco_id: int, payload: Preco, session: Session = Depends(get_session)):
    p = session.get(Preco, preco_id)
    if not p:
        raise HTTPException(status_code=404, detail='Preço não encontrado')
    for k, v in payload.dict(exclude_unset=True).items():
        setattr(p, k, v)
    session.add(p)
    session.commit()
    session.refresh(p)
    return p


@app.delete('/precos/{preco_id}')
def delete_preco(preco_id: int, session: Session = Depends(get_session)):
    p = session.get(Preco, preco_id)
    if not p:
        raise HTTPException(status_code=404, detail='Preço não encontrado')
    session.delete(p)
    session.commit()
    return {"ok": True}


# ===== CIDADES =====
@app.get('/cidades', response_model=List[Cidade])
def list_cidades(zona_codigo: Optional[str] = None, limit: int = Query(200, ge=1, le=2000), offset: int = 0, session: Session = Depends(get_session)):
    q = select(Cidade)
    if zona_codigo:
        q = q.where(Cidade.zona_codigo == zona_codigo)
    q = q.offset(offset).limit(limit)
    return session.exec(q).all()


@app.post('/cidades', response_model=Cidade)
def create_cidade(c: Cidade, session: Session = Depends(get_session)):
    session.add(c)
    session.commit()
    session.refresh(c)
    return c


@app.get('/cidades/{cid}', response_model=Cidade)
def get_cidade(cid: int, session: Session = Depends(get_session)):
    c = session.get(Cidade, cid)
    if not c:
        raise HTTPException(status_code=404, detail='Cidade não encontrada')
    return c


@app.put('/cidades/{cid}', response_model=Cidade)
def update_cidade(cid: int, payload: Cidade, session: Session = Depends(get_session)):
    c = session.get(Cidade, cid)
    if not c:
        raise HTTPException(status_code=404, detail='Cidade não encontrada')
    for k, v in payload.dict(exclude_unset=True).items():
        setattr(c, k, v)
    session.add(c)
    session.commit()
    session.refresh(c)
    return c


@app.delete('/cidades/{cid}')
def delete_cidade(cid: int, session: Session = Depends(get_session)):
    c = session.get(Cidade, cid)
    if not c:
        raise HTTPException(status_code=404, detail='Cidade não encontrada')
    session.delete(c)
    session.commit()
    return {"ok": True}
