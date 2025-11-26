#!/usr/bin/env python3
"""
Importador JSON -> SQLite reorganizado (colocado em `scripts/`).
Atualiza caminho do DDL para `sql/ddl_sqlite.sql`.
"""
import argparse
import json
import sqlite3
from pathlib import Path
from typing import List, Tuple


def create_tables(conn: sqlite3.Connection):
    cur = conn.cursor()
    ddl_path = Path('sql/ddl_sqlite.sql')
    if not ddl_path.exists():
        raise SystemExit(f"DDL não encontrado: {ddl_path}")
    cur.executescript(ddl_path.read_text())
    conn.commit()


def insert_zonas(conn: sqlite3.Connection, zonas: List[dict], chunk: int = 1000):
    cur = conn.cursor()
    sql = '''INSERT OR REPLACE INTO zonas_tarifarias
    (codigo, regiao, descricao, uf, excedente_kg, gris, advalorem)
    VALUES (?, ?, ?, ?, ?, ?, ?)'''
    rows = []
    for z in zonas:
        rows.append((
            z.get('codigo'),
            z.get('regiao'),
            z.get('descricao'),
            z.get('uf'),
            z.get('excedente_kg'),
            z.get('gris'),
            z.get('advalorem')
        ))
    inserted = 0
    total = len(rows)
    for i in range(0, total, chunk):
        cur.executemany(sql, rows[i:i+chunk])
        conn.commit()
        inserted += len(rows[i:i+chunk])
        print(f'  Inseridas zonas: {inserted}/{total}')
    return inserted


def insert_precos(conn: sqlite3.Connection, zonas: List[dict], chunk: int = 1000):
    cur = conn.cursor()
    sql = 'INSERT INTO precos_por_peso (zona_codigo, peso_kg, valor) VALUES (?, ?, ?)'
    all_rows: List[Tuple[str,int,float]] = []
    for z in zonas:
        zcod = z.get('codigo')
        for kg_str, valor in z.get('precos_kg', {}).items():
            try:
                kg = int(kg_str)
            except Exception:
                continue
            all_rows.append((zcod, kg, valor))
    inserted = 0
    total = len(all_rows)
    print(f'Iniciando inserção de preços: {total} registros')
    for i in range(0, total, chunk):
        cur.executemany(sql, all_rows[i:i+chunk])
        conn.commit()
        inserted += len(all_rows[i:i+chunk])
        print(f'  Preços inseridos: {inserted}/{total}')
    return inserted


def insert_cidades(conn: sqlite3.Connection, cidades: List[dict], chunk: int = 1000):
    cur = conn.cursor()
    sql = '''INSERT INTO cidades
    (cidade, uf, cep_inicial, cep_final, zona, zona_codigo, prazo_dias, excedente_kg, gris, advalorem, emex)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
    rows = []
    for c in cidades:
        rows.append((
            c.get('cidade'),
            c.get('uf'),
            c.get('cep_inicial'),
            c.get('cep_final'),
            c.get('zona'),
            c.get('zona_codigo'),
            c.get('prazo_dias'),
            c.get('excedente_kg'),
            c.get('gris'),
            c.get('advalorem'),
            c.get('emex')
        ))
    inserted = 0
    total = len(rows)
    print(f'Iniciando inserção de cidades: {total} registros')
    for i in range(0, total, chunk):
        cur.executemany(sql, rows[i:i+chunk])
        conn.commit()
        inserted += len(rows[i:i+chunk])
        print(f'  Cidades inseridas: {inserted}/{total}')
    return inserted


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--db', required=True, help='Arquivo SQLite a ser criado/atualizado')
    p.add_argument('--json', required=True, help='Arquivo JSON gerado pelo script')
    p.add_argument('--chunk', type=int, default=1000, help='Tamanho do lote para inserções')
    p.add_argument('--replace', action='store_true', help='Deleta dados existentes nas tabelas antes de inserir')
    p.add_argument('--wipe', action='store_true', help='Remove as tabelas (DROP) e recria — operação destrutiva')
    args = p.parse_args()

    js_path = Path(args.json)
    if not js_path.exists():
        print(f'Arquivo JSON não encontrado: {js_path}')
        raise SystemExit(1)

    data = json.loads(js_path.read_text(encoding='utf-8'))
    zonas = data.get('zonas', [])
    cidades = data.get('cidades', [])

    db_path = Path(args.db)
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute('PRAGMA foreign_keys = ON;')

        if args.wipe:
            cur = conn.cursor()
            cur.execute('DROP TABLE IF EXISTS precos_por_peso;')
            cur.execute('DROP TABLE IF EXISTS cidades;')
            cur.execute('DROP TABLE IF EXISTS zonas_tarifarias;')
            conn.commit()
            print('Tabelas removidas (--wipe).')

        create_tables(conn)
        print('Tabelas criadas/verificadas.')

        if args.replace and not args.wipe:
            cur = conn.cursor()
            cur.execute('DELETE FROM precos_por_peso;')
            cur.execute('DELETE FROM cidades;')
            cur.execute('DELETE FROM zonas_tarifarias;')
            conn.commit()
            print('Dados existentes removidos (--replace).')

        n_zonas = insert_zonas(conn, zonas, chunk=args.chunk)
        print(f'Zonas inseridas: {n_zonas}')

        n_precos = insert_precos(conn, zonas, chunk=args.chunk)
        print(f'Entradas de preço inseridas: {n_precos}')

        n_cidades = insert_cidades(conn, cidades, chunk=args.chunk)
        print(f'Cidades inseridas: {n_cidades}')

        cur = conn.cursor()
        cur.execute('SELECT COUNT(*) FROM zonas_tarifarias')
        print('DB: zonas=', cur.fetchone()[0])
        cur.execute('SELECT COUNT(*) FROM precos_por_peso')
        print('DB: precos=', cur.fetchone()[0])
        cur.execute('SELECT COUNT(*) FROM cidades')
        print('DB: cidades=', cur.fetchone()[0])

    finally:
        conn.close()


if __name__ == '__main__':
    main()
