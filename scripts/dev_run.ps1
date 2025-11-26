#!/usr/bin/env pwsh
Param(
  [string] $API_KEY = 'TEST_API_KEY_123',
  [int] $Port = 8001
)

Write-Host "Ativando venv e iniciando API (API_KEY=$API_KEY) on port $Port"
if (Test-Path .\venv\Scripts\Activate.ps1) {
  Write-Host "Ativando venv..."
  & .\venv\Scripts\Activate.ps1
}

$env:API_KEY = $API_KEY
python -m uvicorn app.main:app --host 127.0.0.1 --port $Port --reload
