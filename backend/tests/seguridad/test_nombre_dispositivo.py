import pytest

from backend.seguridad.textos import nombre_dispositivo


@pytest.mark.parametrize("ua, nombre", [
    ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) Safari", "iPhone"),
    ("Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X) Safari", "iPad"),
    ("Mozilla/5.0 (Linux; Android 14; Pixel 8) Chrome", "Android"),
    ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Safari", "Mac"),
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome", "Windows"),
    ("Mozilla/5.0 (X11; Linux x86_64) Firefox", "Este dispositivo"),
    ("", "Este dispositivo"),
    ("Mozilla/5.0 (iPad) Macintosh", "iPad"),
    ("Mozilla/5.0 (iPhone) Macintosh", "iPhone"),
    ("Mozilla/5.0 (Linux; Android 14) Windows", "Android"),
])
def test_nombre_del_dispositivo_segun_user_agent(ua, nombre):
    assert nombre_dispositivo(ua) == nombre


def test_meta_entrega_el_nombre_del_dispositivo_que_pide(client):
    r = client.get("/api/meta", headers={"user-agent": "Mozilla/5.0 (iPhone) Safari"})
    assert r.json()["dispositivo"] == "iPhone"
