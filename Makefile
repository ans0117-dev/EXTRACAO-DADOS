PYTHON := python

.PHONY: run test generate import

run:
	@echo "Start API (use env API_KEY to enable auth)"
	$(PYTHON) -m uvicorn app.main:app --reload --port 8001

test:
	@echo "Run tests"
	$(PYTHON) tests/run_api_tests.py
	$(PYTHON) tests/run_api_tests_auth.py

generate:
	@echo "Run extractor (expects XLSX in data/)"
	$(PYTHON) scripts/gerar_frete.py

import:
	@echo "Import JSON -> SQLite"
	$(PYTHON) scripts/import_sqlite.py --db data/frete.db --json data/frete_icaro_completo.json --wipe
