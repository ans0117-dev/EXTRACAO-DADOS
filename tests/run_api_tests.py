"""Compat wrapper para executar os testes usando TestClient.

Este arquivo substitui a lógica de iniciar uvicorn via subprocess
por uma chamada direta ao runner in-process baseado em TestClient.
"""
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]))

from tests.run_api_tests_client import main


if __name__ == '__main__':
    main()
