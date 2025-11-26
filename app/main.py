from typing import List, Optional
import os
from fastapi import FastAPI, HTTPException, Depends, Query, Request
from fastapi.responses import JSONResponse
from sqlmodel import Session, select, create_engine

from app.models import Zona, Preco, Cidade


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



def get_session():
    with Session(engine) as session:
        yield session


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
