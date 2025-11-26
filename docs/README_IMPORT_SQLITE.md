Importação para SQLite

Arquivos criados para importar os dados do JSON para um banco SQLite:

- `sql/ddl_sqlite.sql` — DDL para criar as tabelas necessárias (SQLite).
- `scripts/import_sqlite.py` — script Python que lê `data/frete_icaro_completo.json` e popula o banco SQLite.

Como usar:

1) Certifique-se de que `data/frete_icaro_completo.json` existe (gerado por `scripts/gerar_frete.py`).
2) Rode o script:

```
python .\scripts\import_sqlite.py --db data\frete.db --json data\frete_icaro_completo.json
```

Opções:

- `--db`: caminho do arquivo SQLite a criar/usar (ex.: `data/frete.db`).
- `--json`: arquivo JSON gerado (`data/frete_icaro_completo.json`).
- `--chunk`: (opcional) tamanho do lote para inserção de preços (default 1000).
