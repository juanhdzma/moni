from backend.core import db
from backend.core.persistencia import persistir_cambio
from backend.core.sql import insert_row


def _tx(monto):
    return {"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "descripcion": "x", "monto": monto, "notas": "", "tarjeta_id": None}


def _activo(conn):
    return insert_row(conn, "activos", ["nombre", "valor_inicial", "valor_actual"], {"nombre": "A", "valor_inicial": 1, "valor_actual": 1})


def test_actualiza_columnas_e_inserta_la_tx(client):
    with db.conexion() as conn:
        activo = _activo(conn)
        assert persistir_cambio(conn, "activos", activo, {"valor_actual": 9}, _tx(5)) is True
        assert conn.execute("SELECT valor_actual FROM activos WHERE id = ?", (activo,)).fetchone()[0] == 9
        assert [r["monto"] for r in conn.execute("SELECT monto FROM transacciones")] == [5]


def test_sin_tx_no_inserta_nada_y_devuelve_false(client):
    with db.conexion() as conn:
        activo = _activo(conn)
        assert persistir_cambio(conn, "activos", activo, {"valor_actual": 9}, None) is False
        assert conn.execute("SELECT COUNT(*) FROM transacciones").fetchone()[0] == 0


def test_borrar_elimina_la_fila_e_inserta_la_tx(client):
    with db.conexion() as conn:
        activo = _activo(conn)
        assert persistir_cambio(conn, "activos", activo, {}, _tx(7), borrar=True) is True
        assert conn.execute("SELECT COUNT(*) FROM activos").fetchone()[0] == 0
        assert [r["monto"] for r in conn.execute("SELECT monto FROM transacciones")] == [7]
