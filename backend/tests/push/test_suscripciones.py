import datetime

import pytest

from backend.core import db
from backend.push.suscripciones.endpoint import endpoint_permitido
from backend.seguridad import tiempo
from backend.tests.push.helpers_push import SUB


def test_subscribe_guarda_y_es_idempotente(client):
    assert client.post("/api/push/subscribe", json=SUB).status_code == 200
    assert client.post("/api/push/subscribe", json={**SUB, "keys": {"p256dh": "otra", "auth": "x"}}).status_code == 200

    conn = db.get_conn()
    rows = conn.execute("SELECT * FROM push_subs").fetchall()
    conn.close()
    assert len(rows) == 1 and rows[0]["p256dh"] == "otra"


@pytest.mark.parametrize(
    "endpoint",
    ["http://fcm.googleapis.com/x", "https://evil.example.com/x", "https://fcm.googleapis.com.evil.com/x", "ftp://push.apple.com/x"],
)
def test_subscribe_rechaza_endpoints_ajenos(client, endpoint):
    assert client.post("/api/push/subscribe", json={**SUB, "endpoint": endpoint}).status_code == 422


def test_unsubscribe_borra(client):
    client.post("/api/push/subscribe", json=SUB)
    assert client.post("/api/push/unsubscribe", json={"endpoint": SUB["endpoint"]}).status_code == 200

    conn = db.get_conn()
    n = conn.execute("SELECT COUNT(*) FROM push_subs").fetchone()[0]
    conn.close()
    assert n == 0


def test_unsubscribe_limita_endpoint(client):
    assert client.post("/api/push/unsubscribe", json={"endpoint": "x" * 1001}).status_code == 422


@pytest.mark.parametrize(
    "endpoint",
    [
        "https://evil.com\\@fcm.googleapis.com/x",
        "https://user:pw@fcm.googleapis.com/x",
        "https://user@fcm.googleapis.com/x",
        "https://:pw@fcm.googleapis.com/x",
        "https://fcm.googleapis.com:8443/x",
        "https://fcm.googleapis.com:444/x",
        "https://fcm.googleapis.com:abc/x",
        "https://ñ.push.apple.com/x",
    ],
)
def test_endpoint_rechaza_parsers_discordantes(endpoint):
    assert not endpoint_permitido(endpoint)


def test_endpoint_acepta_el_puerto_443_explicito():
    assert endpoint_permitido("https://fcm.googleapis.com:443/x")


def test_key_es_un_punto_p256_en_base64url(client):
    k = client.get("/api/push/key").json()["key"]
    assert len(k) == 87 and "=" not in k
    assert client.get("/api/push/key").json()["key"] == k


IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)"
MAC = {**SUB, "endpoint": "https://web.push.apple.com/mac-secreto"}


def test_listar_dispositivos_marca_el_actual_y_no_expone_el_endpoint(client, monkeypatch):
    monkeypatch.setattr(tiempo, "ahora", lambda: datetime.datetime(2026, 6, 15, 15, 0, tzinfo=datetime.timezone.utc))
    client.post("/api/push/subscribe", json=SUB, headers={"User-Agent": IPHONE})
    client.post("/api/push/subscribe", json=MAC, headers={"User-Agent": "curl/8"})
    r = client.get("/api/push/suscripciones", headers={"X-Moni-Push-Endpoint": SUB["endpoint"]})
    assert r.status_code == 200 and "secreto" not in r.text
    otro, iphone = r.json()
    assert iphone == {
        "id": iphone["id"],
        "titulo": "iPhone",
        "detalle": "Servicio de Google · Activado: 2026-06-15 10:00",
        "actual": True,
        "aria_quitar": "Quitar iPhone",
        "confirmar_eliminar": "¿Dejar de enviar avisos a «iPhone»?",
    }
    assert (otro["titulo"], otro["actual"]) == ("Dispositivo sin identificar", False)
    assert otro["detalle"].startswith("Servicio de Apple · ")
    assert [f["actual"] for f in client.get("/api/push/suscripciones").json()] == [False, False]


def test_una_suscripcion_anterior_sin_fecha_se_lista(client):
    with db.conexion() as conn:
        conn.execute("INSERT INTO push_subs (endpoint, p256dh, auth) VALUES (?, 'k', 'a')", (SUB["endpoint"],))
        conn.commit()
    (fila,) = client.get("/api/push/suscripciones").json()
    assert fila["detalle"] == "Servicio de Google · Sin fecha de activación"


def test_borrar_un_dispositivo_solo_quita_ese(client):
    client.post("/api/push/subscribe", json=SUB)
    client.post("/api/push/subscribe", json=MAC)
    primero = client.get("/api/push/suscripciones", headers={"X-Moni-Push-Endpoint": SUB["endpoint"]}).json()[-1]
    ruta = f"/api/push/suscripciones/{primero['id']}"
    assert client.delete(ruta).status_code == 204
    r = client.delete(ruta)
    assert (r.status_code, r.json()) == (404, {"detail": "Suscripción no encontrada"})
    assert [f["actual"] for f in client.get("/api/push/suscripciones", headers={"X-Moni-Push-Endpoint": MAC["endpoint"]}).json()] == [True]


def test_los_dispositivos_exigen_sesion(anon_client):
    assert anon_client.get("/api/push/suscripciones").status_code == 401
    assert anon_client.delete("/api/push/suscripciones/1").status_code == 401
