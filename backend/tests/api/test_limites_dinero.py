import pytest

from backend.calculos.catalogo.constantes import MONTO_MAX, TASA_MAX


def _inv(client, valor=1000):
    return client.post("/api/inv", json={"nombre": "CDT", "tipo": "fija", "monto_invertido": valor}).json()


def _pago(client, pasivo_id, **extra):
    body = {"modo": "abono", "nuevo_saldo": 900_000, "total_pagado": 100_000, "registrar_tx": False, **extra}
    return client.post(f"/api/pasivo/{pasivo_id}/pago", json=body)


def test_retiro_total_no_puede_superar_el_valor_actual(client):
    inv = _inv(client)
    r = client.post(f"/api/inv/{inv['id']}/retiro", json={"tipo": "total", "monto": 999_999_999})
    assert r.status_code == 422
    assert client.get("/api/backup").json()["transacciones"] == []
    assert len(client.get("/api/backup").json()["inversiones"]) == 1


def test_retiro_total_por_el_valor_exacto_se_acepta(client):
    inv = _inv(client)
    assert client.post(f"/api/inv/{inv['id']}/retiro", json={"tipo": "total", "monto": 1000}).status_code == 200


def test_pago_que_deja_saldo_cero_pagando_menos_solo_se_admite_al_liquidar(client, prestamo):
    r = _pago(client, prestamo["id"], nuevo_saldo=0, total_pagado=1)
    assert r.status_code == 422
    assert client.get(f"/api/pasivo/{prestamo['id']}").json()["saldo_actual"] == 1_000_000
    r = _pago(client, prestamo["id"], modo="liquidar", nuevo_saldo=0, total_pagado=1)
    assert r.status_code == 200 and r.json()["saldo_actual"] == 0


def test_los_intereses_no_pueden_superar_el_total_pagado(client, prestamo):
    r = _pago(client, prestamo["id"], intereses=100_001)
    assert r.status_code == 422
    assert _pago(client, prestamo["id"], intereses=100_000, nuevo_saldo=1_000_000).status_code == 200


def test_monto_o_tasa_sobre_la_cota_es_422_y_no_rompe_los_listados(client):
    r = client.post("/api/tx", json={"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": 1e308})
    assert r.status_code == 422
    assert client.post("/api/tx", json={"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": MONTO_MAX + 1}).status_code == 422
    assert client.get("/api/tx").status_code == 200
    base = {"nombre": "X", "monto_inicial": 1000, "saldo_actual": 1000}
    assert client.post("/api/pasivo", json={**base, "tasa_ea": TASA_MAX + 1}).status_code == 422
    assert client.post("/api/pasivo", json={**base, "tasa_ea": 1e300, "tasa_tipo": "mv"}).status_code == 422


def test_tasa_mensual_cuya_equivalente_anual_supera_la_cota_es_422(client):
    base = {"nombre": "X", "monto_inicial": 1000, "saldo_actual": 1000}
    r = client.post("/api/pasivo", json={**base, "tasa_ea": 500, "tasa_tipo": "mv"})
    assert r.status_code == 422
    assert client.post("/api/pasivo", json={**base, "tasa_ea": 3, "tasa_tipo": "mv"}).status_code == 200


@pytest.mark.parametrize("campo", ["monto_max", "tasa_max"])
def test_meta_expone_las_cotas(client, campo):
    assert client.get("/api/meta").json()["limites"][campo] == {"monto_max": MONTO_MAX, "tasa_max": TASA_MAX}[campo]
