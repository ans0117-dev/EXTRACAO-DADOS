from typing import Optional
from sqlmodel import SQLModel, Field


class Zona(SQLModel, table=True):
    __tablename__ = "zonas_tarifarias"
    codigo: str = Field(primary_key=True)
    regiao: Optional[str]
    descricao: Optional[str]
    uf: Optional[str]
    excedente_kg: Optional[float]
    gris: Optional[float]
    advalorem: Optional[float]


class Preco(SQLModel, table=True):
    __tablename__ = "precos_por_peso"
    id: Optional[int] = Field(default=None, primary_key=True)
    zona_codigo: Optional[str]
    peso_kg: Optional[int]
    valor: Optional[float]


class Cidade(SQLModel, table=True):
    __tablename__ = "cidades"
    id: Optional[int] = Field(default=None, primary_key=True)
    cidade: Optional[str]
    uf: Optional[str]
    cep_inicial: Optional[str]
    cep_final: Optional[str]
    zona: Optional[str]
    zona_codigo: Optional[str]
    prazo_dias: Optional[int]
    excedente_kg: Optional[float]
    gris: Optional[float]
    advalorem: Optional[float]
    emex: Optional[float]
