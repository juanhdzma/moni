from backend.seguridad.textos import textos_passkey, textos_sesion


def test_textos_de_sesion_sin_agente():
    fila = {"user_agent": "", "ip": "1.2.3.4", "metodo": "clave", "ultimo_uso_texto": "2026-01-01 10:00"}
    assert textos_sesion(fila) == {
        "titulo": "Sesión",
        "detalle": "1.2.3.4 · clave · 2026-01-01 10:00",
        "confirmar_eliminar": "Confirma con tu clave para revocar la sesión de «otro dispositivo».",
    }


def test_textos_de_passkey():
    t = textos_passkey({"nombre": "iPhone", "ultimo_uso_texto": "nunca"})
    assert t == {"detalle": "Último uso: nunca", "confirmar_eliminar": "Confirma con tu clave para eliminar la passkey «iPhone»."}
