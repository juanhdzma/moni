import pytest

from backend.seguridad.middleware import PUBLICAS

from .helpers_api import rutas_api

PUBLICAS_ESPERADAS = {
    ("GET", "/api/auth/estado"),
    ("POST", "/api/auth/login"),
    ("POST", "/api/auth/passkey/login/opciones"),
    ("POST", "/api/auth/passkey/login/verificar"),
}


def _protegidas():
    return sorted(r for r in rutas_api() if r not in PUBLICAS_ESPERADAS)


def test_la_lista_blanca_publica_es_la_esperada():
    assert PUBLICAS == PUBLICAS_ESPERADAS
    assert PUBLICAS_ESPERADAS <= set(rutas_api())


@pytest.mark.parametrize("metodo,path", _protegidas())
def test_ruta_api_sin_sesion_responde_401(anon_client, metodo, path):
    r = anon_client.request(metodo, path, json={})
    assert r.status_code == 401, f"{metodo} {path} responde {r.status_code} sin sesion"
    assert r.json() == {"detail": "No autenticado"}


def test_ruta_api_inexistente_sin_sesion_tambien_es_401(anon_client):
    assert anon_client.get("/api/no-existe").status_code == 401
