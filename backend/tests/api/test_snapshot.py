import pytest

from backend.api import bootstrap, recurrentes, transacciones
from backend.core import estado, ops_ocultas
from backend.core import db
from backend.core.db import conexion

from .helpers_api import HOY


def _escribir_desde_otra_conexion():
    with conexion() as otra:
        otra.execute("INSERT INTO activos (nombre, valor_inicial, valor_actual) VALUES ('Nuevo', 1, 1)")
        otra.commit()


def test_cargar_estado_lee_todas_las_tablas_del_mismo_snapshot(client, monkeypatch):
    original = estado.filas

    def filas_con_escritura(conn, tabla):
        resultado = original(conn, tabla)
        if tabla == "transacciones":
            _escribir_desde_otra_conexion()
        return resultado

    monkeypatch.setattr(estado, "filas", filas_con_escritura)
    with conexion() as conn:
        assert estado.cargar_estado(conn, HOY, ("transacciones", "activos"))["activos"] == []


@pytest.mark.parametrize("modulo,lectura,ruta", [
    (estado, "get_row", "/api/activo/1"),
    (transacciones, "coleccion", "/api/tx/opciones"),
    (estado, "_derivar", "/api/tx"),
    (bootstrap, "alertas", "/api/bootstrap"),
    (recurrentes, "categorias", "/api/rec/resumen"),
    (recurrentes, "categorias", "/api/rec/1"),
    (ops_ocultas, "filas", "/api/ops-ocultas"),
    (ops_ocultas, "claves_ocultas", "/api/proximas-operaciones"),
])
def test_las_lecturas_de_varias_tablas_fijan_un_snapshot(client, monkeypatch, modulo, lectura, ruta):
    client.post("/api/activo", json={"nombre": "A", "valor_inicial": 1})
    client.post("/api/rec", json={"nombre": "R", "tipo": "gasto", "monto": 1, "frecuencia": "mensual"})
    original = getattr(modulo, lectura)
    en_transaccion = []

    def espia(*args):
        en_transaccion.append(abiertas[-1].in_transaction)
        return original(*args)

    abiertas = []
    real = db.get_conn

    def registrar_conexion():
        abiertas.append(real())
        return abiertas[-1]

    monkeypatch.setattr(modulo, lectura, espia)
    monkeypatch.setattr(db, "get_conn", registrar_conexion)
    assert client.get(ruta).status_code == 200
    assert en_transaccion and en_transaccion[-1] is True
