from .helpers_api import fila_guardada, patrimonio, txs_guardadas


def _patrimonio_hace_un_mes(client):
    return client.get("/api/dashboard/evolucion", params={"periodo": "3M"}).json()["puntos"][-2]["valor"]


def test_los_intereses_de_un_pago_bajan_el_patrimonio_solo_desde_su_mes(client, prestamo):
    antes = patrimonio(client)
    client.post(f"/api/pasivo/{prestamo['id']}/pago", json={"modo": "abono", "nuevo_saldo": 950_000, "total_pagado": 80_000})
    assert txs_guardadas()[0]["costo"] == 30_000
    assert patrimonio(client) == antes - 30_000
    assert _patrimonio_hace_un_mes(client) == antes
    assert client.get("/api/cartera").json()["saldo"] == -80_000


def test_la_comision_del_adelanto_queda_en_el_movimiento(client, tarjeta):
    url = f"/api/pasivo/{tarjeta['id']}/adelanto"
    r = client.post(url, json={"monto": 100, "nuevo_saldo": 99})
    assert (r.status_code, r.json()) == (400, {"detail": "El saldo de la tarjeta debe subir al menos lo que recibes"})
    assert txs_guardadas() == []
    assert client.post(url, json={"monto": 100, "nuevo_saldo": 110}).status_code == 200
    assert txs_guardadas()[0]["costo"] == 10
    assert patrimonio(client) == -10 and _patrimonio_hace_un_mes(client) == 0


def test_editar_el_pago_conserva_el_costo_y_recategorizarlo_lo_quita(client, prestamo):
    client.post(f"/api/pasivo/{prestamo['id']}/pago", json={"modo": "abono", "nuevo_saldo": 950_000, "total_pagado": 80_000})
    fila = txs_guardadas()[0]
    cuerpo = {"tipo": "transfer", "categoria": "Pago pasivo", "monto": 80_000, "notas": "n"}
    assert client.put(f"/api/tx/{fila['id']}", json=cuerpo).status_code == 200
    assert fila_guardada("transacciones", fila["id"])["costo"] == 30_000
    client.put(f"/api/tx/{fila['id']}", json={**cuerpo, "tipo": "gasto", "categoria": "Otros"})
    assert fila_guardada("transacciones", fila["id"])["costo"] == 0


def test_un_retiro_usa_la_categoria_de_sistema(client):
    inv = client.post("/api/inv", json={"nombre": "F", "tipo": "variable", "monto_invertido": 100}).json()
    client.post(f"/api/inv/{inv['id']}/retiro", json={"tipo": "total", "monto": 100})
    assert txs_guardadas()[0]["categoria"] == "Retiro inversión"


def test_cambiar_el_monto_del_pago_ajusta_el_costo(client, prestamo):
    client.post(f"/api/pasivo/{prestamo['id']}/pago", json={"modo": "abono", "nuevo_saldo": 950_000, "total_pagado": 80_000})
    fila = txs_guardadas()[0]
    cuerpo = {"tipo": "transfer", "categoria": "Pago pasivo", "monto": 60_000}
    assert client.put(f"/api/tx/{fila['id']}", json=cuerpo).status_code == 200
    assert fila_guardada("transacciones", fila["id"])["costo"] == 10_000
    assert patrimonio(client) - _patrimonio_hace_un_mes(client) == -10_000


def test_cambiar_el_monto_del_adelanto_ajusta_el_costo_y_no_mueve_la_historia(client, tarjeta):
    client.post(f"/api/pasivo/{tarjeta['id']}/adelanto", json={"monto": 1_000_000, "nuevo_saldo": 1_050_000})
    fila = txs_guardadas()[0]
    cuerpo = {"tipo": "ingreso", "categoria": "Avance de tarjeta", "monto": 10_000}
    assert client.put(f"/api/tx/{fila['id']}", json=cuerpo).status_code == 200
    assert fila_guardada("transacciones", fila["id"])["costo"] == 1_040_000
    assert patrimonio(client) == -1_040_000 and _patrimonio_hace_un_mes(client) == 0


def _intereses(client, pasivo_id):
    return fila_guardada("pasivos", pasivo_id)["total_intereses"]


def test_editar_y_borrar_el_pago_mantiene_total_intereses(client, prestamo):
    client.post(f"/api/pasivo/{prestamo['id']}/pago", json={"modo": "abono", "nuevo_saldo": 950_000, "total_pagado": 80_000})
    fila = txs_guardadas()[0]
    assert _intereses(client, prestamo["id"]) == 30_000
    cuerpo = {"tipo": "transfer", "categoria": "Pago pasivo", "monto": 60_000}
    client.put(f"/api/tx/{fila['id']}", json=cuerpo)
    assert _intereses(client, prestamo["id"]) == 10_000
    client.put(f"/api/tx/{fila['id']}", json={**cuerpo, "tipo": "gasto", "categoria": "Otros"})
    assert _intereses(client, prestamo["id"]) == 0
    client.put(f"/api/tx/{fila['id']}", json={**cuerpo, "monto": 80_000})
    client.post(f"/api/pasivo/{prestamo['id']}/pago", json={"modo": "abono", "nuevo_saldo": 900_000, "total_pagado": 60_000})
    segunda = txs_guardadas()[-1]
    assert _intereses(client, prestamo["id"]) == 10_000
    assert client.delete(f"/api/tx/{segunda['id']}").status_code == 204
    assert _intereses(client, prestamo["id"]) == 0
