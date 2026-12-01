import asyncio

import httpx2
from webauthn.helpers import bytes_to_base64url

from backend import main
from backend.core import db
from backend.seguridad.passkeys import rutas
from backend.tests.seguridad.helpers_seguridad import H, cliente
from backend.tests.seguridad.passkeys.helpers_passkeys import Autenticador, alta, intento_login, fallos, OPCIONES_LOGIN, VERIFICAR_LOGIN


def test_registro_y_login_ok(client):
    auten, r = alta(client)
    assert r.status_code == 200 and r.json()["ok"] is True
    lista = client.get("/api/auth/passkeys").json()
    assert [p["nombre"] for p in lista] == ["iPhone"]
    assert client.get("/api/auth/estado").json()["tiene_passkeys"] is True
    client.cookies.clear()
    assert client.get("/api/bootstrap").status_code == 401
    r = intento_login(client, auten, 1)
    assert r.status_code == 200
    assert "moni_session" in r.cookies
    assert client.get("/api/bootstrap").status_code == 200


def test_login_sin_passkeys_404(anon_client):
    assert anon_client.post(OPCIONES_LOGIN).status_code == 404


def test_opciones_login_no_exponen_credenciales_sin_sesion(client):
    auten, _ = alta(client)
    client.cookies.clear()
    r = client.post(OPCIONES_LOGIN)
    assert r.json()["allowCredentials"] == []
    assert r.json()["userVerification"] == "required"
    assert bytes_to_base64url(auten.credential_id) not in r.text


def test_origin_incorrecto_falla_y_cuenta(client):
    auten, _ = alta(client)
    client.cookies.clear()
    r = intento_login(client, auten, 1, origin="https://evil.example")
    assert r.status_code == 401
    assert fallos() == 1


def test_rp_id_incorrecto_falla(client):
    auten, _ = alta(client)
    client.cookies.clear()
    assert intento_login(client, auten, 1, rp_id="evil.example").status_code == 401


def test_sin_user_verification_falla(client):
    auten, _ = alta(client)
    client.cookies.clear()
    assert intento_login(client, auten, 1, uv=False).status_code == 401


def test_tipo_de_ceremonia_incorrecto_falla(client):
    auten, _ = alta(client)
    client.cookies.clear()
    assert intento_login(client, auten, 1, tipo="webauthn.create").status_code == 401


def test_firma_de_otra_clave_falla(client):
    auten, _ = alta(client)
    client.cookies.clear()
    impostor = Autenticador()
    impostor.credential_id = auten.credential_id
    assert intento_login(client, impostor, 1).status_code == 401


def test_credencial_desconocida_falla(client):
    alta(client)
    client.cookies.clear()
    assert intento_login(client, Autenticador(), 1).status_code == 401
    assert fallos() == 1


def test_sign_count_que_no_aumenta_falla(client):
    auten, _ = alta(client)
    client.cookies.clear()
    assert intento_login(client, auten, 5).status_code == 200
    client.cookies.clear()
    assert intento_login(client, auten, 5).status_code == 401
    assert intento_login(client, auten, 3).status_code == 401
    assert fallos() == 2
    assert intento_login(client, auten, 6).status_code == 200
    conn = db.get_conn()
    assert conn.execute("SELECT sign_count FROM passkeys").fetchone()[0] == 6
    conn.close()


def test_tres_fallos_de_passkey_bloquean_la_ip(anon_client, client):
    auten, _ = alta(client)
    client.cookies.clear()
    for _ in range(3):
        assert intento_login(client, Autenticador(), 1).status_code == 401
    r = client.post(OPCIONES_LOGIN)
    assert r.status_code == 403 and r.json()["detail"] == "IP bloqueada"
    assert client.post(VERIFICAR_LOGIN, json={}).status_code == 403


def test_rafaga_concurrente_de_passkeys_malas_no_evalua_mas_de_3(entorno, monkeypatch):
    evaluadas = []
    monkeypatch.setattr(rutas, "consumir_challenge", lambda *a: evaluadas.append(a))

    async def rafaga():
        transport = httpx2.ASGITransport(app=main.app, client=("203.0.113.50", 1))
        async with httpx2.AsyncClient(transport=transport, base_url="http://t", headers=H) as c:
            rs = await asyncio.gather(*[c.post(VERIFICAR_LOGIN, json={"id": "a", "rawId": "a", "type": "public-key", "response": {}}) for _ in range(30)])
        return [r.status_code for r in rs]

    codigos = asyncio.run(rafaga())
    assert len(evaluadas) == 3
    assert (codigos.count(401), codigos.count(403)) == (3, 27)


def test_el_limite_de_opciones_es_por_ip(entorno):
    una, otra = cliente(("203.0.113.1", 1)), cliente(("203.0.113.2", 1))
    rs = [una.post(OPCIONES_LOGIN) for _ in range(11)]
    assert [r.status_code for r in rs] == [404] * 10 + [429]
    assert rs[-1].json() == {"detail": "Demasiados intentos"}
    assert otra.post(OPCIONES_LOGIN).status_code == 404


def test_basura_en_verificar_login_no_rompe(client):
    alta(client)
    client.cookies.clear()
    for cuerpo in ({}, {"id": 1}, {"id": "a", "response": {"clientDataJSON": "!!!"}}):
        assert client.post(VERIFICAR_LOGIN, json=cuerpo).status_code == 401
