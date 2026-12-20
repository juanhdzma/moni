import asyncio
import base64
import datetime
import json
import traceback

from backend.core import db
from backend.core import reloj as reloj_mod
from backend.seguridad import sesiones
from backend.seguridad.passkeys import servicio
from backend.tests.conftest import CLAVE_TEST
from backend.tests.seguridad.helpers_seguridad import login, cliente

BASURA = {"response": {"clientDataJSON": "eyJjaGFsbGVuZ2UiOiJ4In0"}}


def test_ninguna_ruta_async_abre_sqlite_en_el_event_loop(client, monkeypatch):
    en_el_loop = []
    original = db.get_conn

    def vigilada():
        try:
            asyncio.get_running_loop()
            en_el_loop.append("".join(traceback.format_stack(limit=6)))
        except RuntimeError:
            pass
        return original()

    monkeypatch.setattr(db, "get_conn", vigilada)
    monkeypatch.setenv("MONI_PUSH_TOKEN", "t" * 40)
    assert client.get("/api/bootstrap").status_code == 200
    assert client.post("/api/auth/passkey/registro/opciones", json={"clave": CLAVE_TEST}).status_code == 200
    assert client.request("DELETE", "/api/auth/sesiones/999", json={"clave": CLAVE_TEST}).status_code == 404
    anonimo = cliente(("203.0.113.5", 1))
    assert login(anonimo).status_code == 200
    anonimo = cliente(("203.0.113.6", 1))
    assert login(anonimo, "mala").status_code == 401
    assert anonimo.post("/api/auth/passkey/login/verificar", json=BASURA).status_code == 401
    assert anonimo.post("/api/push/enviar", headers={"Authorization": "Bearer mala"}, json={"title": "t"}).status_code == 401
    assert anonimo.get("/api/bootstrap").status_code == 403
    with db.conexion() as conn:
        conn.execute("INSERT INTO passkeys (credential_id, public_key, creada) VALUES ('c', 'k', '2026-01-01T00:00:00')")
        conn.commit()
    monkeypatch.setattr(servicio, "verificar_login", lambda *a: True)
    otro = cliente(("203.0.113.7", 1))
    challenge = otro.post("/api/auth/passkey/login/opciones").json()["challenge"]
    datos = base64.urlsafe_b64encode(json.dumps({"challenge": challenge}).encode()).decode().rstrip("=")
    r = otro.post("/api/auth/passkey/login/verificar", json={"response": {"clientDataJSON": datos}})
    assert r.status_code == 200 and "moni_session=" in r.headers["set-cookie"]
    assert en_el_loop == []


def test_un_lock_al_refrescar_el_ultimo_uso_no_tumba_el_request(client, monkeypatch):
    original = db.get_conn

    def sin_espera():
        conn = original()
        conn.execute("PRAGMA busy_timeout = 0")
        return conn

    despues = reloj_mod.ahora() + datetime.timedelta(seconds=sesiones.REFRESCO_USO_S + 5)
    monkeypatch.setattr(reloj_mod, "ahora", lambda: despues)
    escritor = original()
    escritor.execute("BEGIN IMMEDIATE")
    monkeypatch.setattr(db, "get_conn", sin_espera)
    try:
        assert client.get("/api/bootstrap").status_code == 200
    finally:
        escritor.rollback()
        escritor.close()
