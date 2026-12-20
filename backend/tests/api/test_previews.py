import pytest

from .helpers_api import inv_resumen


def test_previews_de_pasivo(client, prestamo, tarjeta):
    r = client.post(f"/api/pasivo/{prestamo['id']}/pago/preview", json={"total_pagado": 150_000, "nuevo_saldo": 900_000})
    assert r.status_code == 200 and r.json() == {"capital": 100_000, "intereses": 50_000}
    r = client.post(f"/api/pasivo/{tarjeta['id']}/adelanto/preview", json={"monto": 100_000, "nuevo_saldo": 110_000})
    assert r.json() == {"comision": 10_000, "nuevo_saldo": 110_000, "hay_comision": True}
    assert client.post("/api/pasivo/999/pago/preview", json={"total_pagado": 1, "nuevo_saldo": 0}).status_code == 404
    assert client.get("/api/pasivos/resumen").json()["creditos"][0]["saldo_actual"] == 1_000_000


def test_previews_de_inversion(client):
    inv = client.post("/api/inv", json={"nombre": "A", "tipo": "variable", "monto_invertido": 1000, "valor_actual": 1200}).json()
    r = client.post(f"/api/inv/{inv['id']}/valor/preview", json={"nuevo_valor": 1500})
    assert r.json() == {
        "delta": 300, "delta_tono": "positivo", "delta_signo": "+",
        "total": 500, "total_tono": "positivo", "total_signo": "+", "total_pct": 50.0,
    }
    r = client.post(f"/api/inv/{inv['id']}/aporte/preview", json={"monto": 300})
    assert r.json() == {"nuevo_valor_estimado": 1500, "texto_estimado": "Estimado: $1.500. Ajusta si el mercado se movió."}
    assert client.post("/api/inv/999/valor/preview", json={"nuevo_valor": 1}).status_code == 404
    assert inv_resumen(client)["variable"][0]["valor_actual"] == 1200


def test_previews_de_activo(client):
    a = client.post("/api/activo", json={"nombre": "Casa", "valor_inicial": 1000, "valor_actual": 1200}).json()
    r = client.post(f"/api/activo/{a['id']}/valor/preview", json={"nuevo_valor": 1500})
    assert r.json() == {
        "delta": 300, "delta_tono": "positivo", "delta_signo": "+",
        "total": 500, "total_tono": "positivo", "total_signo": "+", "total_pct": 50.0,
    }
    r = client.post(f"/api/activo/{a['id']}/venta/preview", json={"precio": 1100})
    assert r.json() == {
        "vs_inicial": 100, "vs_inicial_tono": "positivo", "vs_inicial_signo": "+",
        "vs_actual": -100, "vs_actual_tono": "negativo", "vs_actual_signo": "−",
    }
    assert client.post("/api/activo/999/venta/preview", json={"precio": 1}).status_code == 404
    assert client.get("/api/activos/resumen").json()["items"][0]["valor_actual"] == 1200



def test_pago_preview_sin_datos_para_calcular_responde_null(client, prestamo):
    url = f"/api/pasivo/{prestamo['id']}/pago/preview"
    assert client.post(url, json={"total_pagado": 0, "nuevo_saldo": 900_000}).json() is None
    assert client.post(url, json={"total_pagado": 100}).json() is None
    assert client.post(url, json={"total_pagado": 100, "nuevo_saldo": None}).json() is None


def test_previews_con_input_cero_responden_null(client):
    inv = client.post("/api/inv", json={"nombre": "CDT", "tipo": "variable", "monto_invertido": 1000}).json()
    a = client.post("/api/activo", json={"nombre": "Moto", "valor_inicial": 1000, "valor_actual": 1000}).json()
    for url, body in (
        (f"/api/inv/{inv['id']}/valor/preview", {"nuevo_valor": 0}),
        (f"/api/inv/{inv['id']}/aporte/preview", {"monto": 0}),
        (f"/api/activo/{a['id']}/valor/preview", {"nuevo_valor": 0}),
        (f"/api/activo/{a['id']}/venta/preview", {"precio": 0}),
    ):
        r = client.post(url, json=body)
        assert r.status_code == 200 and r.json() is None, url
    assert client.post("/api/inv/999/aporte/preview", json={"monto": 0}).status_code == 404


def test_calc_tasa(client):
    assert client.get("/api/calc/tasa", params={"valor": 12.68, "tipo": "ea"}).json() == {"texto": "Equivale a 1,00% MV"}
    assert client.get("/api/calc/tasa", params={"valor": 1, "tipo": "mv"}).json() == {"texto": "Equivale a 12,68% EA"}
    assert client.get("/api/calc/tasa", params={"valor": 12.68}).json() == {"texto": "Equivale a 1,00% MV"}
    assert client.get("/api/calc/tasa", params={"valor": 0}).json() == {"texto": None}
    assert client.get("/api/calc/tasa", params={"valor": 1, "tipo": "x"}).status_code == 422


@pytest.mark.parametrize("valor", ["nan", "inf", "-inf", "1e308", "1001"])
def test_calc_tasa_rechaza_valores_fuera_de_rango(client, valor):
    r = client.get("/api/calc/tasa", params={"valor": valor, "tipo": "mv"})
    assert r.status_code == 422
