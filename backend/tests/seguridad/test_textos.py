import pytest

from backend.seguridad.textos import nombre_dispositivo, textos_passkey, textos_sesion


def test_textos_de_sesion_sin_agente():
    fila = {"user_agent": "", "ip": "1.2.3.4", "metodo": "clave", "ultimo_uso_texto": "2026-01-01 10:00", "actual": False}
    assert textos_sesion(fila) == {
        "titulo": "Sesión",
        "detalle": "1.2.3.4 · clave · 2026-01-01 10:00",
        "confirmar_eliminar": "Confirma con tu clave para revocar la sesión de «otro dispositivo».",
    }


def test_la_sesion_actual_se_titula_esta_sesion():
    fila = {"user_agent": "iPhone", "ip": "1.2.3.4", "metodo": "clave", "ultimo_uso_texto": "x", "actual": True}
    assert textos_sesion(fila)["titulo"] == "Esta sesión"


def test_textos_de_passkey():
    t = textos_passkey({"nombre": "iPhone", "ultimo_uso_texto": "nunca"})
    assert t == {"detalle": "Último uso: nunca", "confirmar_eliminar": "Confirma con tu clave para eliminar la passkey «iPhone»."}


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
