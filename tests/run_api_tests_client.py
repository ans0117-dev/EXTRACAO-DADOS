import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from app.main import app
import json

client = TestClient(app)

def pretty(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main():
    print('\n== GET /zonas?limit=3 ==')
    r = client.get('/zonas?limit=3')
    print(r.status_code)
    pretty(r.json())

    print('\n== GET /cidades?limit=3 ==')
    r = client.get('/cidades?limit=3')
    print(r.status_code)
    pretty(r.json())

    print('\n== POST /zonas (create test zone) ==')
    payload = {
        'codigo': 'TEST_API_ZONE_1',
        'regiao': 'TEST',
        'descricao': 'Zona Teste',
        'uf': 'XX',
        'excedente_kg': 1.0,
        'gris': 0.1,
        'advalorem': 0.2,
    }
    r = client.post('/zonas', json=payload)
    print(r.status_code)
    pretty(r.json())

    print('\n== GET /zonas/TEST_API_ZONE_1 ==')
    r = client.get('/zonas/TEST_API_ZONE_1')
    print(r.status_code)
    pretty(r.json())

    print('\n== DELETE /zonas/TEST_API_ZONE_1 ==')
    r = client.delete('/zonas/TEST_API_ZONE_1')
    print(r.status_code)
    pretty(r.json())


if __name__ == '__main__':
    main()
