import pytest

from backend.core.csrf import CSRF_HEADER
from .helpers_seguridad import rutas_api

MUTANTES = sorted(r for r in rutas_api() if r[0] in {"POST", "PUT", "DELETE", "PATCH"})


@pytest.mark.parametrize("metodo,path", MUTANTES)
def test_mutacion_sin_header_es_rechazada(client, metodo, path):
    del client.headers[CSRF_HEADER]
    r = client.request(metodo, path, json={})
    assert r.status_code == 403
    assert "cabecera de seguridad" in r.json()["detail"]


def test_lectura_no_necesita_header(client):
    del client.headers[CSRF_HEADER]
    assert client.get("/api/meta").status_code == 200
