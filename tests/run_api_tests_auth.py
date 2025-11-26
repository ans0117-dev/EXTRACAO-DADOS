import os
from pathlib import Path
import sys

# Garantir que o workspace raiz esteja no path
sys.path.append(str(Path(__file__).resolve().parents[1]))

# Definir a chave antes de importar a app para que o middleware a leia
os.environ['API_KEY'] = 'TEST_API_KEY_123'

from importlib import reload
from fastapi.testclient import TestClient

# Recarregar o módulo app.main para que ele leia o API_KEY recém-definido
import app.main as appmod
reload(appmod)
from app.main import app

client = TestClient(app)

import json

def pretty(obj):
    try:
        print(json.dumps(obj, ensure_ascii=False, indent=2))
    except Exception:
        print(obj)


def main():
    print('API_KEY (env):', os.environ.get('API_KEY'))

    print('\n== GET /zonas?limit=1 (sem header) ==')
    r = client.get('/zonas?limit=1')
    print('status:', r.status_code)
    try:
        pretty(r.json())
    except Exception:
        print(r.text)

    print('\n== GET /zonas?limit=1 (com header) ==')
    r = client.get('/zonas?limit=1', headers={'X-API-Key': os.environ['API_KEY']})
    print('status:', r.status_code)
    pretty(r.json())

    print('\n== POST /zonas (sem header) ==')
    payload = {
        'codigo': 'TEST_API_ZONE_AUTH',
        'regiao': 'AUTH',
        'descricao': 'Zona Auth Teste',
        'uf': 'YY',
        'excedente_kg': 1.0,
        'gris': 0.1,
        'advalorem': 0.2,
    }
    r = client.post('/zonas', json=payload)
    print('status:', r.status_code)
    try:
        pretty(r.json())
    except Exception:
        print(r.text)

    print('\n== POST /zonas (com header) ==')
    r = client.post('/zonas', json=payload, headers={'X-API-Key': os.environ['API_KEY']})
    print('status:', r.status_code)
    pretty(r.json())

    # Cleanup: remover zona criada (com header)
    print('\n== DELETE /zonas/TEST_API_ZONE_AUTH (com header) ==')
    r = client.delete('/zonas/TEST_API_ZONE_AUTH', headers={'X-API-Key': os.environ['API_KEY']})
    print('status:', r.status_code)
    try:
        pretty(r.json())
    except Exception:
        print(r.text)


if __name__ == '__main__':
    main()
