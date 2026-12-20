import pytest

from .helpers_api import fila_guardada, tx, txs_guardadas

FECHA = "2026-03-04"


def test_editar_la_fecha_de_un_movimiento_la_guarda(client):
    fila = tx(client)
    cuerpo = {"fecha": FECHA, "tipo": "gasto", "categoria": "Transporte", "descripcion": "x", "monto": 1000, "notas": "n"}
    assert client.put(f"/api/tx/{fila['id']}", json=cuerpo).status_code == 200
    guardada = fila_guardada("transacciones", fila["id"])
    assert (guardada["fecha"], guardada["notas"]) == (FECHA, "n")


INV = ("/api/inv", {"nombre": "CDT", "tipo": "variable", "monto_invertido": 1000, "valor_actual": 1000})
ACTIVO = ("/api/activo", {"nombre": "Moto", "valor_inicial": 100, "valor_actual": 100})
COBRAR = ("/api/cobrar", {"nombre": "Ana", "monto_prestado": 1000})
PRESTAMO = ("/api/pasivo", {"nombre": "Banco", "monto_inicial": 1000, "saldo_actual": 1000})
TARJETA = ("/api/pasivo", {"nombre": "Visa", "clase_pasivo": "tarjeta", "cupo": 1000})


@pytest.mark.parametrize("alta,accion,cuerpo,asiento", [
    (ACTIVO, "venta", {"precio": 90}, ("ingreso", "Venta activos", "Venta · Moto", 90, 0)),
    (COBRAR, "cobro", {"monto": 400}, ("ingreso", "Cobro préstamo", "Cobro · Ana", 400, 0)),
    (COBRAR, "prestar", {"monto": 200}, ("gasto", "Préstamo otorgado", "Préstamo · Ana", 200, 0)),
    (INV, "aporte", {"monto": 300}, ("gasto", "Inversión", "Aporte · CDT", 300, 0)),
    (INV, "rendimiento", {"monto": 30}, ("ingreso", "Intereses", "Rendimiento · CDT", 30, 0)),
    (INV, "retiro", {"tipo": "parcial", "monto": 100, "saldo_queda": 900},
     ("ingreso", "Retiro inversión", "Retiro parcial · CDT", 100, 0)),
    (INV, "retiro", {"tipo": "total", "monto": 1000},
     ("ingreso", "Retiro inversión", "Retiro total · CDT", 1000, 0)),
    (PRESTAMO, "pago", {"modo": "abono", "nuevo_saldo": 900, "total_pagado": 100},
     ("transfer", "Pago pasivo", "Abono · Banco (capital $100, intereses $0)", 100, 0)),
    (TARJETA, "adelanto", {"monto": 100, "nuevo_saldo": 105},
     ("ingreso", "Avance de tarjeta", "Adelanto · Visa", 100, 5)),
])
def test_cada_accion_asienta_la_fila_completa_con_la_fecha_elegida(client, alta, accion, cuerpo, asiento):
    ruta, datos = alta
    creado = client.post(ruta, json=datos).json()
    r = client.post(f"{ruta}/{creado['id']}/{accion}", json={**cuerpo, "fecha": FECHA, "notas": "ojo"})
    assert r.status_code == 200, r.text
    (fila,) = txs_guardadas()
    campos = ("fecha", "tipo", "categoria", "descripcion", "monto", "costo", "notas", "tarjeta_id")
    assert tuple(fila[c] for c in campos) == (FECHA, *asiento, "ojo", None)
