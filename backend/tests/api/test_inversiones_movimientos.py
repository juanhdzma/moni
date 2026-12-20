from .helpers_api import crear_inv, dominio_422, fila_guardada, guardadas


def test_aporte_sin_nuevo_valor_suma_el_monto_al_valor_actual(client):
    inv = crear_inv(client, valor_actual=1200)
    client.post(f"/api/inv/{inv['id']}/aporte", json={"monto": 300, "fecha": "2026-05-01"})
    i = fila_guardada("inversiones", inv["id"])
    assert (i["monto_invertido"], i["valor_actual"]) == (1300, 1500)


def test_rendimiento_que_capitaliza_rechaza_registrar_tx_explicito(client):
    inv = crear_inv(client, valor_actual=1000)
    r = client.post(f"/api/inv/{inv['id']}/rendimiento", json={
        "monto": 50, "fecha": "2026-05-01", "capitaliza": True, "registrar_tx": True,
    })
    assert r.status_code == 422
    assert "no se registra un movimiento" in r.json()["detail"][0]["msg"]
    assert fila_guardada("inversiones", inv["id"])["valor_actual"] == 1000


def test_rendimiento_que_capitaliza_sin_registrar_tx_no_crea_movimiento(client):
    inv = crear_inv(client, valor_actual=1000)
    client.post(f"/api/inv/{inv['id']}/rendimiento", json={"monto": 50, "fecha": "2026-05-01", "capitaliza": True})
    assert guardadas("transacciones") == []
    assert fila_guardada("inversiones", inv["id"])["valor_actual"] == 1050
    assert fila_guardada("inversiones", inv["id"])["valor_actualizado_en"] == "2026-05-01"


def test_retiro_total_borra_y_parcial_prorratea(client):
    inv = crear_inv(client, valor_actual=1000)
    r = client.post(f"/api/inv/{inv['id']}/retiro", json={"tipo": "parcial", "monto": 250, "saldo_queda": 750, "fecha": "2026-05-01"})
    assert (r.status_code, r.json()) == (200, {"ok": True})
    i = fila_guardada("inversiones", inv["id"])
    assert (i["valor_actual"], i["monto_invertido"]) == (750, 750)
    total = client.post(f"/api/inv/{inv['id']}/retiro", json={"tipo": "total", "monto": 750, "fecha": "2026-05-01"})
    assert (total.status_code, total.json()) == (200, {"ok": True})
    assert guardadas("inversiones") == []


def test_retiro_parcial_con_fraccion_medio_peso_redondea_hacia_arriba(client):
    inv = crear_inv(client, monto_invertido=5, valor_actual=1000)
    client.post(f"/api/inv/{inv['id']}/retiro", json={"tipo": "parcial", "monto": 500, "saldo_queda": 500, "fecha": "2026-05-01"})
    assert fila_guardada("inversiones", inv["id"])["monto_invertido"] == 3


def test_retiro_parcial_sin_saldo_o_con_saldo_mayor_da_422(client):
    inv = crear_inv(client, valor_actual=1000)
    url = f"/api/inv/{inv['id']}/retiro"
    base = {"tipo": "parcial", "monto": 100, "fecha": "2026-05-01"}
    assert client.post(url, json=base).status_code == 422
    assert client.post(url, json={**base, "saldo_queda": 5000}).status_code == 422


def test_rendimiento_cuenta_de_un_solo_lado(client):
    inv = crear_inv(client, valor_actual=1000)
    base = {"monto": 50, "fecha": "2026-06-01"}
    cap = client.post(f"/api/inv/{inv['id']}/rendimiento", json={**base, "capitaliza": True}).json()
    assert cap["valor_actual"] == 1050 and guardadas("transacciones") == []
    client.post(f"/api/inv/{inv['id']}/rendimiento", json=base)
    tx = guardadas("transacciones")
    assert [(t["tipo"], t["monto"], t["descripcion"]) for t in tx] == [("ingreso", 50, "Rendimiento · CDT")]
    assert fila_guardada("inversiones", inv["id"])["valor_actual"] == 1050


def test_aporte_y_retiro_registran_tx_con_su_texto(client):
    inv = crear_inv(client, valor_actual=1000)
    client.post(f"/api/inv/{inv['id']}/aporte", json={"monto": 200, "fecha": "2026-06-01"})
    assert (fila_guardada("inversiones", inv["id"])["monto_invertido"], fila_guardada("inversiones", inv["id"])["valor_actual"]) == (1200, 1200)
    client.post(f"/api/inv/{inv['id']}/retiro", json={"tipo": "total", "monto": 1200, "fecha": "2026-06-02"})
    descripciones = [t["descripcion"] for t in guardadas("transacciones")]
    assert descripciones == ["Aporte · CDT", "Retiro total · CDT"]
    assert [t["monto"] for t in guardadas("transacciones")] == [200, 1200]
    assert guardadas("inversiones") == []


def _cdt(client):
    return client.post(
        "/api/inv",
        json={"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000, "valor_actual": 1000, "tasa_ea": 12},
    ).json()


def test_aporte_suma_a_invertido_y_fija_el_valor(client):
    inv = client.post(
        "/api/inv",
        json={"nombre": "Fondo", "tipo": "variable", "monto_invertido": 1000, "valor_actual": 1000},
    ).json()
    client.post(
        f"/api/inv/{inv['id']}/aporte",
        json={"monto": 500, "nuevo_valor": 1600, "fecha": "2026-07-05"},
    )
    i = fila_guardada("inversiones", inv["id"])
    assert (i["monto_invertido"], i["valor_actual"]) == (1500, 1600)
    assert i["valor_actualizado_en"] == "2026-07-05"


def test_rendimiento_pagado_entra_al_ledger_y_no_toca_el_valor(client):
    inv = _cdt(client)
    client.post(f"/api/inv/{inv['id']}/rendimiento", json={"monto": 95, "fecha": "2026-07-01"})
    assert fila_guardada("inversiones", inv["id"])["valor_actual"] == 1000
    tx = guardadas("transacciones")
    assert len(tx) == 1
    assert (tx[0]["tipo"], tx[0]["monto"], tx[0]["categoria"]) == ("ingreso", 95, "Intereses")


def test_el_rendimiento_nunca_cuenta_de_los_dos_lados(client):
    inv = _cdt(client)
    for capitaliza in (True, False):
        client.post(
            f"/api/inv/{inv['id']}/rendimiento",
            json={"monto": 95, "fecha": "2026-07-01", "capitaliza": capitaliza},
        )
    valor = fila_guardada("inversiones", inv["id"])["valor_actual"]
    ledger = sum(t["monto"] for t in guardadas("transacciones"))
    assert (valor, ledger) == (1095, 95)


def test_rendimiento_pagado_sin_registrar_no_cambia_nada(client):
    inv = _cdt(client)
    client.post(
        f"/api/inv/{inv['id']}/rendimiento",
        json={"monto": 95, "fecha": "2026-07-01", "registrar_tx": False},
    )
    assert fila_guardada("inversiones", inv["id"])["valor_actual"] == 1000
    assert guardadas("transacciones") == []


def test_retiro_parcial_reduce_capital_a_prorrata(client):
    inv = client.post(
        "/api/inv",
        json={"nombre": "Fondo", "tipo": "variable", "monto_invertido": 1000, "valor_actual": 2000},
    ).json()
    client.post(
        f"/api/inv/{inv['id']}/retiro",
        json={"tipo": "parcial", "monto": 1000, "saldo_queda": 1000, "fecha": "2026-07-01"},
    )
    i = fila_guardada("inversiones", inv["id"])
    assert (i["monto_invertido"], i["valor_actual"]) == (500, 1000)


def test_el_retiro_parcial_deja_el_capital_en_pesos_enteros(client):
    inv = client.post(
        "/api/inv",
        json={"nombre": "Fondo", "tipo": "variable", "monto_invertido": 1000, "valor_actual": 3000},
    ).json()
    client.post(
        f"/api/inv/{inv['id']}/retiro",
        json={"tipo": "parcial", "monto": 1000, "saldo_queda": 2000, "fecha": "2026-07-01"},
    )
    i = fila_guardada("inversiones", inv["id"])
    assert i["monto_invertido"] == 667
    assert i["monto_invertido"] == int(i["monto_invertido"])


def _retirar(client, inv_id, **cuerpo):
    return client.post(f"/api/inv/{inv_id}/retiro", json={"tipo": "parcial", "fecha": "2026-07-01", **cuerpo})


def test_retiro_parcial_que_deja_saldo_cero_se_rechaza_y_pide_retiro_total(client):
    inv = crear_inv(client, valor_actual=1000)
    r = _retirar(client, inv["id"], monto=1000, saldo_queda=0)
    assert (r.status_code, r.json()) == (422, dominio_422("Para retirar todo el valor usa el retiro total"))
    assert fila_guardada("inversiones", inv["id"])["valor_actual"] == 1000


def test_retiro_parcial_exige_monto_y_saldo_coherentes_con_el_valor_actual(client):
    inv = crear_inv(client, valor_actual=1000)
    assert _retirar(client, inv["id"], monto=1500, saldo_queda=100).json() == dominio_422("El monto retirado no puede superar el valor actual")
    r = _retirar(client, inv["id"], monto=600, saldo_queda=600)
    assert (r.status_code, r.json()) == (422, dominio_422("El monto retirado más el saldo que queda no puede superar el valor actual"))
    assert _retirar(client, inv["id"], monto=600, saldo_queda=400).status_code == 200
    assert _retirar(client, inv["id"], monto=100, saldo_queda=300).status_code == 200


def test_retiro_parcial_nunca_deja_capital_en_cero(client):
    inv = crear_inv(client, monto_invertido=1, valor_actual=1000)
    assert _retirar(client, inv["id"], monto=600, saldo_queda=400).status_code == 200
    fila = fila_guardada("inversiones", inv["id"])
    assert (fila["monto_invertido"], fila["valor_actual"]) == (1, 400)
