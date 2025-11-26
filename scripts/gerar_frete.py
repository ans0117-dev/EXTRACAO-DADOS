#!/usr/bin/env python3
"""
Extrator robusto para planilhas ICARO - versão reestruturada em `scripts/`.
Procura arquivos Excel em `data/`, gera JSON e SQL dentro de `data/`.
"""
import re
import sys
import json
from datetime import datetime
from pathlib import Path

import pandas as pd


# --------------------- CONFIG ---------------------
ROOT = Path.cwd()
DATA_DIR = ROOT / 'data'
DATA_DIR.mkdir(exist_ok=True)

# Procura por arquivo .xlsx/.xls na pasta `data/`
arquivos_excel = list(DATA_DIR.glob("*.xlsx")) + list(DATA_DIR.glob("*.xls"))
arquivos_excel = [f for f in arquivos_excel if not f.name.startswith("~$")]

if not arquivos_excel:
    print("Nenhum arquivo Excel encontrado na pasta 'data/'! Coloque seu arquivo .xlsx lá e rode novamente.")
    sys.exit(1)

arquivo_excel = arquivos_excel[0]
print(f"Arquivo encontrado: {arquivo_excel.name}")
print(f"Processando {arquivo_excel.name}...\n")


# --------------------------- HELPERS ---------------------------
def to_float(v, default=0.0):
    if v is None:
        return default
    try:
        if pd.isna(v):
            return default
    except Exception:
        pass
    if isinstance(v, (int, float)):
        try:
            return float(v)
        except Exception:
            return default
    s = str(v).strip()
    if s == '':
        return default
    s = re.sub(r"[^0-9,.-]", "", s)
    if "." in s and "," in s:
        if s.rfind(',') > s.rfind('.'):
            s = s.replace('.', '').replace(',', '.')
        else:
            s = s.replace(',', '')
    else:
        if ',' in s and '.' not in s:
            s = s.replace(',', '.')
    try:
        return float(s)
    except Exception:
        return default


def to_int(v, default=0):
    try:
        return int(round(to_float(v, default)))
    except Exception:
        return default


def clean_cep(val):
    s = re.sub(r"\D", "", str(val))
    if not s:
        return None
    return s.zfill(8)


def safe_sql_string(s):
    return str(s).replace("'", "''")


def normalize_for_json(obj):
    if isinstance(obj, dict):
        return {k: normalize_for_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [normalize_for_json(v) for v in obj]
    try:
        if pd.isna(obj):
            return None
    except Exception:
        pass
    if isinstance(obj, (int, float, str)) or obj is None:
        return obj
    return str(obj)


# --------------------------- CARREGA AS PLANILHAS ---------------------------
try:
    tarifario_df = pd.read_excel(arquivo_excel, sheet_name="TARIFARIO", header=None)
    cidaten_df = pd.read_excel(arquivo_excel, sheet_name="CIDATEN")
    general_df = pd.read_excel(arquivo_excel, sheet_name="GENERALIDADES", header=None)
    print("Todas as 3 abas carregadas com sucesso!\n")
except Exception as e:
    print(f"Erro ao ler as abas do Excel: {e}")
    print("Verifique se as abas se chamam exatamente: TARIFARIO, CIDATEN, GENERALIDADES")
    sys.exit(1)


# ========================== 1. TARIFÁRIO ==========================
print("Processando aba TARIFARIO...")

cabecalho = tarifario_df.iloc[0].tolist()
dados = tarifario_df.iloc[1:].copy()
dados.columns = cabecalho
dados = dados.loc[:, pd.notna(cabecalho)]
dados.reset_index(drop=True, inplace=True)

weight_cols = []
for col in cabecalho:
    if col is None:
        continue
    col_str = str(col).strip()
    if col_str.isdigit():
        weight_cols.append(col_str)
    else:
        m = re.match(r"^(\d+)(?:\.0+)?$", col_str)
        if m:
            weight_cols.append(m.group(1))

weight_cols = sorted(set(weight_cols), key=lambda x: int(x))

zonas = []

for _, row in dados.iterrows():
    regiao = str(row.get('REGIÃO', '')).strip()
    zona_desc = str(row.get('TARIFA', '')).strip()
    uf = row.get('UF', '')

    precos_kg = {}
    for w in weight_cols:
        valor = None
        if w in row.index:
            valor = row[w]
        else:
            for col in row.index:
                if str(col).strip().startswith(w):
                    valor = row[col]
                    break
        precos_kg[str(int(w))] = round(to_float(valor, 0.0), 3)

    zonas.append({
        "codigo": f"{regiao}_{zona_desc}".replace(" ", "").replace("-", "_").upper(),
        "regiao": regiao,
        "descricao": zona_desc,
        "uf": uf,
        "excedente_kg": to_float(row.get('Excedente', 0.0), 0.0),
        "gris": to_float(row.get('GRIS', 0.0), 0.0),
        "advalorem": to_float(row.get('ADVALOREM', 0.0), 0.0),
        "precos_kg": precos_kg
    })

print(f"{len(zonas)} zonas tarifárias extraídas")


# ========================== 2. CIDATEN ==========================
print("Processando aba CIDATEN...")

zona_to_codigo = {z["descricao"]: z["codigo"] for z in zonas}

cidades = []

for _, row in cidaten_df.iterrows():
    zona_desc = row.get('TARIFA', '')
    codigo_zona = zona_to_codigo.get(zona_desc, "ZONA_NAO_ENCONTRADA")

    cep_ini = clean_cep(row.get('CEP INCIAL', '') )
    cep_fin = clean_cep(row.get('CEP FINAL', '') )

    cidades.append({
        "cidade": str(row.get('CIDADE', '')).strip().title(),
        "uf": row.get('UF', ''),
        "cep_inicial": cep_ini,
        "cep_final": cep_fin,
        "zona": row.get('ZONA', ''),
        "zona_codigo": codigo_zona,
        "prazo_dias": to_int(row.get('PRAZO', 0), 0),
        "excedente_kg": to_float(row.get('Excedente', 0.0), 0.0),
        "gris": to_float(row.get('GRIS', 0.0), 0.0),
        "advalorem": to_float(row.get('ADVALOREM', 0.0), 0.0),
        "emex": to_float(row.get('EMEX', 0.0), 0.0)
    })

print(f"{len(cidades)} cidades processadas")


# ========================== 3. TAXAS ==========================
taxas = {
    "tde": {"percent": 20, "minimo": 350.00},
    "reentrega": {"percent": 50, "minimo": 27.50},
    "reversa": {"percent": 150, "coleta": 180, "minimo": 295},
    "pallet": 60,
    "hora_parada": 88,
    "excesso_dimensao": 190,
    "cubagem_kg_m3": 167,
    "pedagio": "ISENTO"
}


# ========================== 4. GERA JSON ==========================
def find_vigencia(df):
    for _, row in df.iterrows():
        for i, cell in enumerate(row):
            try:
                if isinstance(cell, str) and 'VIG' in cell.upper():
                    if i + 1 < len(row):
                        cand = row.iloc[i + 1]
                        if pd.notna(cand):
                            return str(cand)
            except Exception:
                continue
    return None


vigencia_encontrada = find_vigencia(general_df)
json_final = {
    "metadata": {
        "arquivo_fonte": arquivo_excel.name,
        "vigencia": vigencia_encontrada or "2024-08-12",
        "gerado_em": datetime.now().strftime("%Y-%m-%d"),
        "total_zonas": len(zonas),
        "total_cidades": len(cidades)
    },
    "zonas": zonas,
    "cidades": cidades,
    "taxas": taxas
}

normalized = normalize_for_json(json_final)
out_json = DATA_DIR / "frete_icaro_completo.json"
out_sql = DATA_DIR / "frete_icaro_completo.sql"

with open(out_json, "w", encoding="utf-8") as f:
    json.dump(normalized, f, ensure_ascii=False, indent=2)

print(str(out_json) + " gerado!")


# ========================== 5. GERA SQL ==========================
def write_chunked_inserts(sql_file, table, columns, rows, chunk_size=5000):
    if not rows:
        return
    col_list = ", ".join(columns)
    for i in range(0, len(rows), chunk_size):
        chunk = rows[i:i+chunk_size]
        sql_file.write(f"INSERT INTO {table} ({col_list}) VALUES\n")
        sql_file.write(",\n".join(chunk) + ";\n\n")


with open(out_sql, "w", encoding="utf-8") as sql:
    sql.write(f"-- FRETE ICARO EXPRESS - Gerado automaticamente em {datetime.now().strftime('%d/%m/%Y')}\n")
    sql.write(f"-- Fonte: {arquivo_excel.name}\n\n")

    zonas_rows = []
    for z in zonas:
        codigo = safe_sql_string(z.get('codigo', ''))
        regiao = safe_sql_string(z.get('regiao', ''))
        descricao = safe_sql_string(z.get('descricao', ''))
        uf = safe_sql_string(z.get('uf', ''))
        excedente = to_float(z.get('excedente_kg', 0.0), 0.0)
        gris = to_float(z.get('gris', 0.0), 0.0)
        advalorem = to_float(z.get('advalorem', 0.0), 0.0)
        zonas_rows.append(f"('{codigo}', '{regiao}', '{descricao}', '{uf}', {excedente:.3f}, {gris:.3f}, {advalorem:.3f})")

    write_chunked_inserts(sql, 'zonas_tarifarias', ['codigo', 'regiao', 'descricao', 'uf', 'excedente_kg', 'gris', 'advalorem'], zonas_rows, chunk_size=2000)

    precos_rows = []
    for z in zonas:
        codigo = safe_sql_string(z.get('codigo', ''))
        for kg_str, valor in z.get('precos_kg', {}).items():
            try:
                kg_int = int(kg_str)
            except Exception:
                continue
            v = to_float(valor, 0.0)
            precos_rows.append(f"('{codigo}', {kg_int}, {v:.3f})")

    write_chunked_inserts(sql, 'precos_por_peso', ['zona_codigo', 'peso_kg', 'valor'], precos_rows, chunk_size=5000)

    cidades_rows = []
    for c in cidades:
        cidade = safe_sql_string(c.get('cidade', ''))
        uf = safe_sql_string(c.get('uf', ''))
        cep_ini = c.get('cep_inicial') or ''
        cep_fin = c.get('cep_final') or ''
        zona = safe_sql_string(c.get('zona', ''))
        zona_codigo = safe_sql_string(c.get('zona_codigo', ''))
        prazo = to_int(c.get('prazo_dias', 0), 0)
        excedente = to_float(c.get('excedente_kg', 0.0), 0.0)
        gris = to_float(c.get('gris', 0.0), 0.0)
        advalorem = to_float(c.get('advalorem', 0.0), 0.0)
        emex = to_float(c.get('emex', 0.0), 0.0)
        cidades_rows.append(f"('{cidade}', '{uf}', '{cep_ini}', '{cep_fin}', '{zona}', '{zona_codigo}', {prazo}, {excedente:.3f}, {gris:.3f}, {advalorem:.3f}, {emex:.3f})")

    write_chunked_inserts(sql, 'cidades', ['cidade', 'uf', 'cep_inicial', 'cep_final', 'zona', 'zona_codigo', 'prazo_dias', 'excedente_kg', 'gris', 'advalorem', 'emex'], cidades_rows, chunk_size=2000)

print(str(out_sql) + " gerado!")

print("\nCONCLUÍDO!")
print(f"→ {arquivo_excel.name} processado com sucesso")
print("→ Arquivos gerados na pasta data/:")
print("   • frete_icaro_completo.json")
print("   • frete_icaro_completo.sql")
