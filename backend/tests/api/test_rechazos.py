from .helpers_api import dominio_422


def test_dejar_el_saldo_en_cero_pagando_menos_sin_liquidar_lo_explica(client, prestamo):
    r = client.post(f"/api/pasivo/{prestamo['id']}/pago", json={"modo": "abono", "nuevo_saldo": 0, "total_pagado": 1})
    assert (r.status_code, r.json()) == (422, dominio_422("Pagar menos que el saldo y dejarlo en 0 solo se admite al liquidar"))


def test_crear_un_prestamo_por_cobrar_con_mas_saldo_que_lo_prestado_lo_explica(client):
    r = client.post("/api/cobrar", json={"nombre": "Ana", "monto_prestado": 10, "saldo_actual": 11})
    assert r.status_code == 422
    assert [e["msg"] for e in r.json()["detail"]] == ["El saldo no puede superar lo prestado"]
