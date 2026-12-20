from backend.core.db import conexion
from backend.core.tarjetas import ajustar_saldo_tarjeta


def test_ajustar_un_pasivo_que_no_es_tarjeta_se_ignora_sin_fallar(client, prestamo):
    with conexion() as conn:
        ajustar_saldo_tarjeta(conn, prestamo["id"], 1000)
        ajustar_saldo_tarjeta(conn, 999, 1000)
        conn.commit()
    assert client.get(f"/api/pasivo/{prestamo['id']}").json()["saldo_actual"] == prestamo["saldo_actual"]


def _saldo_tras_gasto(client, tarjeta, saldo_inicial, delta):
    with conexion() as conn:
        conn.execute("UPDATE pasivos SET saldo_actual = ? WHERE id = ?", (saldo_inicial, tarjeta["id"]))
        ajustar_saldo_tarjeta(conn, tarjeta["id"], delta)
        conn.commit()
        return conn.execute("SELECT saldo_actual FROM pasivos WHERE id = ?", (tarjeta["id"],)).fetchone()[0]


def test_ajustar_tarjeta_con_residuo_deja_un_entero(client, tarjeta):
    assert _saldo_tras_gasto(client, tarjeta, 100.4, 100) == 200


def test_ajustar_tarjeta_empate_negativo_redondea_hacia_arriba_como_pesos(client, tarjeta):
    assert _saldo_tras_gasto(client, tarjeta, -200.5, 100) == -100
    assert _saldo_tras_gasto(client, tarjeta, 0.5, 0.5) == 1
