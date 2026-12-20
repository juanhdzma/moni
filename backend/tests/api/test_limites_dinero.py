from backend.calculos.catalogo.constantes import MONTO_MAX, TASA_MAX
import pytest

from .helpers_api import guardadas, pagar, post_rechazado, rechazado, saldo_pasivo


def _inv(client, valor=1000):
    return client.post("/api/inv", json={"nombre": "CDT", "tipo": "fija", "monto_invertido": valor, "tasa_ea": 10}).json()


def test_retiro_total_no_puede_superar_el_valor_actual(client):
    inv = _inv(client)
    r = client.post(f"/api/inv/{inv['id']}/retiro", json={"tipo": "total", "monto": 999_999_999})
    rechazado(r, ["body"], "El monto retirado no puede superar el valor actual")
    assert guardadas("transacciones") == []
    assert len(guardadas("inversiones")) == 1


def test_retiro_total_por_el_valor_exacto_se_acepta(client):
    inv = _inv(client)
    assert client.post(f"/api/inv/{inv['id']}/retiro", json={"tipo": "total", "monto": 1000}).status_code == 200


MSG_MENOS_EN_CERO = "Pagar menos que el saldo y dejarlo en 0 solo se admite al liquidar"


@pytest.mark.parametrize("modo, total_pagado, acepta", [
    ("abono", 1_000_000, True),
    ("abono", 999_999, False),
    ("liquidar", 999_999, True),
    ("liquidar", 1_000_000, True),
])
def test_borde_de_un_peso_al_pagar_menos_y_dejar_el_saldo_en_cero(client, prestamo, modo, total_pagado, acepta):
    r = pagar(client, prestamo["id"], modo=modo, nuevo_saldo=0, total_pagado=total_pagado)
    if acepta:
        assert r.status_code == 200 and saldo_pasivo(prestamo["id"]) == 0
    else:
        rechazado(r, ["body"], MSG_MENOS_EN_CERO)
        assert saldo_pasivo(prestamo["id"]) == 1_000_000


def test_liquidar_pagando_un_peso_menos_registra_el_perdon_como_costo(client, prestamo):
    pagar(client, prestamo["id"], modo="liquidar", nuevo_saldo=0, total_pagado=999_999, registrar_tx=True)
    (tx,) = guardadas("transacciones")
    assert (tx["monto"], tx["costo"]) == (999_999, -1)


def test_pago_que_deja_saldo_cero_pagando_menos_solo_se_admite_al_liquidar(client, prestamo):
    r = pagar(client, prestamo["id"], nuevo_saldo=0, total_pagado=1)
    rechazado(r, ["body"], MSG_MENOS_EN_CERO)
    assert client.get(f"/api/pasivo/{prestamo['id']}").json()["saldo_actual"] == 1_000_000
    r = pagar(client, prestamo["id"], modo="liquidar", nuevo_saldo=0, total_pagado=1)
    assert r.status_code == 200 and r.json()["saldo_actual"] == 0


MSG_TASA_MAX = "Tasa: Debe ser menor o igual que 1.000"
MSG_MONTO_MAX = "Monto: Debe ser menor o igual que 1.000.000.000.000"


@pytest.mark.parametrize("monto", [0, -1, 0.4])
def test_monto_de_transaccion_en_cero_o_que_redondea_a_cero_es_422(client, monto):
    cuerpo = {"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": monto}
    post_rechazado(client, "/api/tx", cuerpo, ["body", "monto"], "Monto: Debe ser mayor que 0", "transacciones")


def test_cobro_en_cero_es_422_y_no_mueve_el_saldo(client):
    fila = client.post("/api/cobrar", json={"nombre": "Amigo", "monto_prestado": 1000}).json()
    post_rechazado(client, f"/api/cobrar/{fila['id']}/cobro", {"monto": 0}, ["body", "monto"], "Monto que te pagan: Debe ser mayor que 0", "transacciones")
    assert guardadas("por_cobrar")[0]["saldo_actual"] == 1000


def test_monto_o_tasa_sobre_la_cota_es_422_y_no_rompe_los_listados(client):
    tx = {"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado"}
    post_rechazado(client, "/api/tx", {**tx, "monto": 1e308}, ["body", "monto"], MSG_MONTO_MAX, "transacciones")
    post_rechazado(client, "/api/tx", {**tx, "monto": MONTO_MAX + 1}, ["body", "monto"], MSG_MONTO_MAX, "transacciones")
    assert client.get("/api/tx").status_code == 200
    base = {"nombre": "X", "monto_inicial": 1000, "saldo_actual": 1000}
    post_rechazado(client, "/api/pasivo", {**base, "tasa_ea": TASA_MAX + 1}, ["body", "tasa_ea"], MSG_TASA_MAX, "pasivos")
    post_rechazado(client, "/api/pasivo", {**base, "tasa_ea": 1e300, "tasa_tipo": "mv"}, ["body", "tasa_ea"], MSG_TASA_MAX, "pasivos")


def test_tasa_mensual_cuya_equivalente_anual_supera_la_cota_es_422(client):
    base = {"nombre": "X", "monto_inicial": 1000, "saldo_actual": 1000}
    post_rechazado(client, "/api/pasivo", {**base, "tasa_ea": 500, "tasa_tipo": "mv"}, ["body"], "La tasa efectiva anual no puede superar 1000%", "pasivos")
    assert client.post("/api/pasivo", json={**base, "tasa_ea": 3, "tasa_tipo": "mv"}).status_code == 200
