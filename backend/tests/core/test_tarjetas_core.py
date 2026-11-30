from backend.core.db import conexion
from backend.core.tarjetas import ajustar_saldo_tarjeta


def test_ajustar_un_pasivo_que_no_es_tarjeta_se_ignora_sin_fallar(client, prestamo):
    with conexion() as conn:
        ajustar_saldo_tarjeta(conn, prestamo["id"], 1000)
        ajustar_saldo_tarjeta(conn, 999, 1000)
        conn.commit()
    assert client.get(f"/api/pasivo/{prestamo['id']}").json()["saldo_actual"] == prestamo["saldo_actual"]
