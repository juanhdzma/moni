import datetime

import pytest

from backend.core import db
from backend.seguridad import tiempo
from backend.tests.push.conftest import SUB


def test_subscribe_guarda_y_es_idempotente(client):
    primera = client.post("/api/push/subscribe", json=SUB)
    assert (primera.status_code, primera.json()) == (200, {"ok": True})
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
    r = client.post("/api/push/unsubscribe", json={"endpoint": SUB["endpoint"]})
    assert (r.status_code, r.json()) == (200, {"ok": True})

    conn = db.get_conn()
    n = conn.execute("SELECT COUNT(*) FROM push_subs").fetchone()[0]
    conn.close()
    assert n == 0


def test_unsubscribe_limita_endpoint(client):
    assert client.post("/api/push/unsubscribe", json={"endpoint": "x" * 1001}).status_code == 422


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


def test_subscribe_recorta_el_user_agent_a_200_caracteres(client):
    client.post("/api/push/subscribe", json=SUB, headers={"User-Agent": "u" * 500})
    with db.conexion() as conn:
        (guardado,) = conn.execute("SELECT user_agent FROM push_subs").fetchone()
    assert guardado == "u" * 200


def test_el_header_del_endpoint_actual_admite_1000_caracteres_y_no_1001(client):
    url = "/api/push/suscripciones"
    assert client.get(url, headers={"X-Moni-Push-Endpoint": "e" * 1000}).status_code == 200
    r = client.get(url, headers={"X-Moni-Push-Endpoint": "e" * 1001})
    assert r.status_code == 422
    assert r.json()["detail"][0]["loc"] == ["header", "x-moni-push-endpoint"]
