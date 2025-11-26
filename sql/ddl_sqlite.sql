-- DDL para importar frete_icaro_completo em SQLite

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS zonas_tarifarias (
  codigo TEXT PRIMARY KEY,
  regiao TEXT,
  descricao TEXT,
  uf TEXT,
  excedente_kg REAL,
  gris REAL,
  advalorem REAL
);

CREATE TABLE IF NOT EXISTS precos_por_peso (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  zona_codigo TEXT,
  peso_kg INTEGER,
  valor REAL,
  FOREIGN KEY(zona_codigo) REFERENCES zonas_tarifarias(codigo)
);

CREATE TABLE IF NOT EXISTS cidades (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  cidade TEXT,
  uf TEXT,
  cep_inicial TEXT,
  cep_final TEXT,
  zona TEXT,
  zona_codigo TEXT,
  prazo_dias INTEGER,
  excedente_kg REAL,
  gris REAL,
  advalorem REAL,
  emex REAL,
  FOREIGN KEY(zona_codigo) REFERENCES zonas_tarifarias(codigo)
);

CREATE INDEX IF NOT EXISTS idx_cidades_cep_inicial ON cidades(cep_inicial);
CREATE INDEX IF NOT EXISTS idx_cidades_zona_codigo ON cidades(zona_codigo);
CREATE INDEX IF NOT EXISTS idx_precos_zona_peso ON precos_por_peso(zona_codigo, peso_kg);
