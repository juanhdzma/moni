def test_sesiones_traen_texto_bogota(anon_client, reloj):
    from backend.tests.seguridad.helpers_seguridad import login

    login(anon_client)
    fila = anon_client.get("/api/auth/sesiones").json()[0]
    assert fila["detalle"].endswith(" · 2026-01-01 07:00")


def test_passkeys_sin_uso_dicen_nunca(client):
    from backend.core import db

    conn = db.get_conn()
    try:
        conn.execute(
            "INSERT INTO passkeys (credential_id, public_key, sign_count, transportes, nombre, creada) VALUES (?, ?, 0, '[]', 'iPhone', ?)",
            (b"abc", b"key", "2026-03-10T15:30:45"),
        )
        conn.commit()
    finally:
        conn.close()
    fila = client.get("/api/auth/passkeys").json()[0]
    assert fila["detalle"] == "Último uso: nunca"
