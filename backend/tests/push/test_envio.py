
import json
import logging
from types import SimpleNamespace

import pytest
import requests

from backend.core import db
from backend.push import envio, vapid


def test_enviar_sigue_ante_error_de_red_y_limpia_410(client, monkeypatch):

    conn = db.get_conn()
    for ep in ("a", "b", "c"):
        conn.execute("INSERT INTO push_subs (endpoint, p256dh, auth) VALUES (?, 'k', 'a')", (f"https://fcm.googleapis.com/{ep}",))
    conn.commit()
    conn.close()

    class Resp:
        status_code = 410

    def falso(info, *a, **k):
        if info["endpoint"].endswith("/a"):
            raise ConnectionError("boom")
        if info["endpoint"].endswith("/b"):
            raise envio.WebPushException("gone", response=Resp())

    monkeypatch.setattr(envio, "webpush", falso)
    assert envio.enviar_a_todos("t", "b") == {"enviadas": 1, "eliminadas": 1}
    conn = db.get_conn()
    restantes = sorted(r["endpoint"] for r in conn.execute("SELECT endpoint FROM push_subs"))
    conn.close()
    assert restantes == ["https://fcm.googleapis.com/a", "https://fcm.googleapis.com/c"]


def test_enviar_borra_sin_enviar_las_subs_con_endpoint_no_permitido(client, monkeypatch):
    conn = db.get_conn()
    conn.execute("INSERT INTO push_subs (endpoint, p256dh, auth) VALUES ('http://127.0.0.1/x', 'k', 'a')")
    conn.execute("INSERT INTO push_subs (endpoint, p256dh, auth) VALUES ('https://fcm.googleapis.com/ok', 'k', 'a')")
    conn.commit()
    conn.close()
    llamados = []
    monkeypatch.setattr(envio, "webpush", lambda info, *a, **k: llamados.append(info["endpoint"]))
    assert envio.enviar_a_todos("t", "b") == {"enviadas": 1, "eliminadas": 1}
    assert llamados == ["https://fcm.googleapis.com/ok"]
    conn = db.get_conn()
    restantes = [r["endpoint"] for r in conn.execute("SELECT endpoint FROM push_subs")]
    conn.close()
    assert restantes == ["https://fcm.googleapis.com/ok"]


def test_vapid_concurrente_genera_una_sola_clave(client):
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(8) as ex:
        keys = set(ex.map(lambda _: vapid.public_key(), range(8)))
    assert len(keys) == 1


def _suscribir(*nombres):
    with db.conexion() as conn:
        for nombre in nombres:
            conn.execute("INSERT INTO push_subs (endpoint, p256dh, auth) VALUES (?, 'k', 'a')", (f"https://fcm.googleapis.com/{nombre}",))
        conn.commit()


def test_cada_suscripcion_recibe_el_payload_firmado_con_vapid(client, monkeypatch):
    _suscribir("a", "b")
    llamadas = []
    clave = object()
    monkeypatch.setattr(envio, "clave_privada", lambda: clave)
    monkeypatch.setattr(envio, "webpush", lambda info, data, **kw: llamadas.append((info, data, kw)))
    assert envio.enviar_a_todos("t", "b", "/pasivos", "aviso") == {"enviadas": 2, "eliminadas": 0}
    info, data, kw = llamadas[0]
    assert info == {"endpoint": "https://fcm.googleapis.com/a", "keys": {"p256dh": "k", "auth": "a"}}
    assert json.loads(data) == {"title": "t", "body": "b", "url": "/pasivos", "tag": "aviso"}
    sesion = kw.pop("requests_session")
    assert sesion.max_redirects == 0
    assert kw == {
        "vapid_private_key": clave, "vapid_claims": {"sub": vapid.VAPID_SUBJECT},
        "ttl": 86400, "timeout": 15,
    }


@pytest.mark.parametrize("status,borrada", [(404, True), (410, True), (405, False), (500, False), (None, False)])
def test_solo_un_404_o_410_borra_la_suscripcion(client, monkeypatch, status, borrada):
    _suscribir("a")
    respuesta = None if status is None else SimpleNamespace(status_code=status)

    def falso(*a, **k):
        raise envio.WebPushException("fallo", response=respuesta)

    monkeypatch.setattr(envio, "webpush", falso)
    assert envio.enviar_a_todos("t", "b") == {"enviadas": 0, "eliminadas": int(borrada)}
    with db.conexion() as conn:
        assert conn.execute("SELECT COUNT(*) FROM push_subs").fetchone()[0] == int(not borrada)


def test_el_aviso_de_prueba_manda_titulo_texto_y_tag(client, monkeypatch):
    _suscribir("a")
    enviados = []
    monkeypatch.setattr(envio, "webpush", lambda info, data, **kw: enviados.append(json.loads(data)))
    assert client.post("/api/push/test").status_code == 200
    assert enviados == [{"title": "Moni", "body": "Las notificaciones funcionan.", "tag": "test"}]


def test_el_log_de_un_fallo_no_incluye_el_endpoint(client, monkeypatch, caplog):
    conn = db.get_conn()
    for ep in ("secreto-red", "secreto-http"):
        conn.execute("INSERT INTO push_subs (endpoint, p256dh, auth) VALUES (?, 'k', 'a')", (f"https://fcm.googleapis.com/{ep}",))
    conn.commit()
    conn.close()

    class Resp:
        status_code = 500

    def falso(info, *a, **k):
        if info["endpoint"].endswith("red"):
            raise requests.ConnectionError(f"Max retries exceeded with url: {info['endpoint']}")
        raise envio.WebPushException(f"fallo en {info['endpoint']}", response=Resp())

    monkeypatch.setattr(envio, "webpush", falso)
    with caplog.at_level(logging.WARNING, logger="moni"):
        envio.enviar_a_todos("t", "b")
    assert "secreto" not in caplog.text
    assert [r.getMessage() for r in caplog.records] == [
        "push falló sub=1 error=ConnectionError status=None",
        "push falló sub=2 error=WebPushException status=500",
    ]
