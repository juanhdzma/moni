import pytest

from backend.core import db
from backend.push import envio, rutas
from backend.seguridad import limite
from backend.tests.conftest import IP_TEST


TOKEN = "t" * 40
OK = {"title": "Hola", "body": "Mundo", "url": "/pasivos", "tag": "aviso"}


@pytest.fixture(autouse=True)
def limpio():
    rutas._envios.clear()
    yield
    rutas._envios.clear()


@pytest.fixture
def con_token(anon_client, monkeypatch):
    monkeypatch.setenv("MONI_PUSH_TOKEN", TOKEN)


@pytest.fixture
def enviados(monkeypatch):
    llamadas = []
    monkeypatch.setattr(envio, "webpush", lambda info, data, **kw: llamadas.append(data))
    conn = db.get_conn()
    conn.execute("INSERT INTO push_subs (endpoint, p256dh, auth) VALUES ('https://fcm.googleapis.com/a', 'k', 'a')")
    conn.commit()
    conn.close()
    return llamadas


def test_sin_auth_401(anon_client, enviados):
    assert anon_client.post("/api/push/enviar", json=OK).status_code == 401
    assert enviados == []


def test_con_sesion_ok_e_incluye_url_y_tag(client, enviados):
    r = client.post("/api/push/enviar", json=OK)
    assert r.status_code == 200
    assert r.json() == {"enviadas": 1, "eliminadas": 0}
    assert '"url": "/pasivos"' in enviados[0] and '"tag": "aviso"' in enviados[0]


def test_con_bearer_ok(anon_client, con_token, enviados):
    r = anon_client.post("/api/push/enviar", json=OK, headers={"Authorization": f"Bearer {TOKEN}"})
    assert r.status_code == 200 and r.json()["enviadas"] == 1


def test_bearer_malo_cuenta_fallo_y_a_la_tercera_bloquea(anon_client, con_token, enviados):
    h = {"Authorization": "Bearer " + "x" * 40}
    assert [anon_client.post("/api/push/enviar", json=OK, headers=h).status_code for _ in range(3)] == [401, 401, 401]
    r = anon_client.post("/api/push/enviar", json=OK, headers={"Authorization": f"Bearer {TOKEN}"})
    assert r.status_code == 403 and r.json()["detail"] == "IP bloqueada"
    assert enviados == []


def test_bearer_sin_token_configurado_falla(anon_client, enviados):
    r = anon_client.post("/api/push/enviar", json=OK, headers={"Authorization": f"Bearer {TOKEN}"})
    assert r.status_code == 401


def test_payload_demasiado_grande(client, enviados):
    r = client.post("/api/push/enviar", json={"title": "t", "body": "\U0001F600" * 300})
    assert r.status_code == 413
    assert enviados == []


def test_el_tope_del_payload_es_inclusivo(client, enviados, monkeypatch):
    tamano = envio.tamano_payload(envio.armar_payload(OK["title"], OK["body"], OK["url"], OK["tag"]))
    monkeypatch.setattr(rutas, "MAX_PAYLOAD_BYTES", tamano)
    assert client.post("/api/push/enviar", json=OK).status_code == 200
    monkeypatch.setattr(rutas, "MAX_PAYLOAD_BYTES", tamano - 1)
    r = client.post("/api/push/enviar", json=OK)
    assert (r.status_code, r.json()) == (413, {"detail": "El aviso es demasiado grande"})
    assert len(enviados) == 1


@pytest.mark.parametrize("url", ["https://evil.com", "//evil.com", "/\\evil.com", "javascript:alert(1)", "pasivos", "/" + "a" * 200])
def test_url_externa_o_invalida_rechazada(client, enviados, url):
    assert client.post("/api/push/enviar", json={**OK, "url": url}).status_code == 422
    assert enviados == []


@pytest.mark.parametrize("campo", [{"title": ""}, {"title": "x" * 81}, {"body": "x" * 301}, {"tag": "x" * 41}])
def test_limites_de_campos(client, campo):
    assert client.post("/api/push/enviar", json={**OK, **campo}).status_code == 422


def test_rate_limit(client, enviados):
    rs = [client.post("/api/push/enviar", json=OK) for _ in range(21)]
    assert [r.status_code for r in rs[:20]] == [200] * 20
    assert (rs[20].status_code, rs[20].json()) == (429, {"detail": "Demasiados envíos"})


def test_test_y_key_exigen_sesion(anon_client):
    assert anon_client.post("/api/push/test").status_code == 401
    assert anon_client.get("/api/push/key").status_code == 401
    assert anon_client.post("/api/push/subscribe", json={"endpoint": "https://fcm.googleapis.com/x", "keys": {"p256dh": "BNcRdreALRFXTkOOUHK1EtK2wtaz5Ry4YfYCA_0QTpQtUbVlUls0VJXg7A8u-Ts1XbjhazAkj7I99e8QcYP7DkM", "auth": "tBHItJI5svbpez7KI4CCXg"}}).status_code == 401


def test_limitar_purga_ips_vencidas(monkeypatch):
    class Req:
        client = type("C", (), {"host": "9.9.9.9"})()
        headers = {}

    rutas._envios["1.1.1.1"].append(0.0)
    monkeypatch.setattr(limite.time, "monotonic", lambda: 1000.0)
    monkeypatch.setattr(rutas, "client_ip", lambda r: "9.9.9.9")
    rutas._limitar(Req())
    assert list(rutas._envios) == ["9.9.9.9"]


def test_push_test_comparte_rate_limit(client, enviados):
    rs = [client.post("/api/push/test") for _ in range(21)]
    assert [r.status_code for r in rs[:20]] == [200] * 20
    assert (rs[20].status_code, rs[20].json()) == (429, {"detail": "Demasiados envíos"})


BODY = {"title": "Hola", "body": "Mundo"}
LIMITE = 20


def _enviar(client, ip_real):
    return client.post("/api/push/enviar", json=BODY, headers={"X-Forwarded-For": ip_real}).status_code


def test_el_limite_se_cuenta_por_ip_del_xff_cuando_el_peer_es_proxy_confiable(client, monkeypatch):
    monkeypatch.setenv("MONI_TRUSTED_PROXIES", IP_TEST[0])
    assert [_enviar(client, "203.0.113.1") for _ in range(LIMITE + 1)] == [200] * LIMITE + [429]
    assert _enviar(client, "203.0.113.2") == 200
    assert sorted(rutas._envios) == ["203.0.113.1", "203.0.113.2"]


def test_el_429_trae_retry_after(client, monkeypatch):
    monkeypatch.setenv("MONI_TRUSTED_PROXIES", IP_TEST[0])
    for _ in range(LIMITE):
        _enviar(client, "203.0.113.1")
    r = client.post("/api/push/enviar", json=BODY, headers={"X-Forwarded-For": "203.0.113.1"})
    assert r.status_code == 429 and int(r.headers["Retry-After"]) > 0


def test_un_peer_no_confiable_no_puede_rotar_ip_con_xff(client):
    codigos = [_enviar(client, f"203.0.113.{n}") for n in range(1, LIMITE + 2)]
    assert codigos == [200] * LIMITE + [429]
    assert list(rutas._envios) == [IP_TEST[0]]
