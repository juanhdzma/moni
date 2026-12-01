from backend.tests.conftest import CLAVE_TEST
from webauthn.helpers import bytes_to_base64url
from backend.tests.seguridad.passkeys.helpers_passkeys import Autenticador, alta, OPCIONES_REGISTRO, VERIFICAR_REGISTRO, RP_ID


def test_registro_sin_sesion_rechazado(anon_client):
    assert anon_client.post(OPCIONES_REGISTRO, json={"nombre": "x"}).status_code == 401
    assert anon_client.post(VERIFICAR_REGISTRO, json={"nombre": "x"}).status_code == 401
    assert anon_client.get("/api/auth/passkeys").status_code == 401
    assert anon_client.delete("/api/auth/passkeys/1").status_code == 401


def test_opciones_registro_exigen_platform_y_uv(client):
    o = client.post(OPCIONES_REGISTRO, json={"clave": CLAVE_TEST}).json()
    assert o["authenticatorSelection"]["authenticatorAttachment"] == "platform"
    assert o["authenticatorSelection"]["userVerification"] == "required"
    assert o["rp"]["id"] == RP_ID


def test_registro_challenge_reusado_o_origin_malo(client):
    auten = Autenticador()
    opciones = client.post(OPCIONES_REGISTRO, json={"clave": CLAVE_TEST}).json()
    r = client.post(VERIFICAR_REGISTRO, json={**auten.registrar(opciones, origin="https://evil.example"), "nombre": "x"})
    assert r.status_code == 400
    r = client.post(VERIFICAR_REGISTRO, json={**auten.registrar(opciones), "nombre": "x"})
    assert r.status_code == 400
    assert client.get("/api/auth/passkeys").json() == []


def test_registro_sin_uv_rechazado(client):
    auten = Autenticador()
    opciones = client.post(OPCIONES_REGISTRO, json={"clave": CLAVE_TEST}).json()
    r = client.post(VERIFICAR_REGISTRO, json={**auten.registrar(opciones, uv=False), "nombre": "x"})
    assert (r.status_code, r.json()) == (400, {"detail": "Registro inválido"})


def test_registro_duplicado_y_exclude_credentials(client):
    auten, _ = alta(client)
    o = client.post(OPCIONES_REGISTRO, json={"clave": CLAVE_TEST}).json()
    assert [c["id"] for c in o["excludeCredentials"]] == [bytes_to_base64url(auten.credential_id)]
    r = client.post(VERIFICAR_REGISTRO, json={**auten.registrar(o), "nombre": "otra"})
    assert r.status_code == 409


def test_nombre_invalido(client):
    auten = Autenticador()
    opciones = client.post(OPCIONES_REGISTRO, json={"clave": CLAVE_TEST}).json()
    for nombre in ("", "   ", "x" * 41):
        r = client.post(VERIFICAR_REGISTRO, json={**auten.registrar(opciones), "nombre": nombre})
        assert r.status_code == 422


def test_limite_de_10_passkeys(client):
    for i in range(10):
        assert alta(client, nombre=f"d{i}")[1].status_code == 200
    assert client.post(OPCIONES_REGISTRO, json={"clave": CLAVE_TEST}).status_code == 409


def test_borrar_passkey(client):
    _, r = alta(client)
    pid = r.json()["id"]
    ruta = f"/api/auth/passkeys/{pid}"
    for cuerpo in (None, {"clave": "mala"}):
        assert client.request("DELETE", ruta, json=cuerpo).status_code == 403
    assert len(client.get("/api/auth/passkeys").json()) == 1
    assert client.request("DELETE", ruta, json={"clave": CLAVE_TEST}).status_code == 204
    assert client.request("DELETE", ruta, json={"clave": CLAVE_TEST}).status_code == 404
    assert client.get("/api/auth/passkeys").json() == []
