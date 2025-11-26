#!/usr/bin/env pwsh
Write-Host "Executando testes locais (TestClient)..."
if (Test-Path .\venv\Scripts\Activate.ps1) {
  & .\venv\Scripts\Activate.ps1
}

Write-Host "Rodando tests/run_api_tests.py"
python .\tests\run_api_tests.py

Write-Host "Rodando tests/run_api_tests_auth.py"
python .\tests\run_api_tests_auth.py
