import pytest


@pytest.mark.parametrize("ruta,base,campo", [
    ("/api/pasivo/1/pago", {"modo": "abono", "nuevo_saldo": 0, "total_pagado": 10}, "intereses"),
    ("/api/pasivo/1/pago", {"modo": "abono", "nuevo_saldo": 0, "total_pagado": 10}, "descripcion"),
    ("/api/pasivo/1/adelanto", {"monto": 10, "nuevo_saldo": 10}, "descripcion"),
    ("/api/inv", {"nombre": "I", "tipo": "variable", "monto_invertido": 10}, "valor_actualizado_en"),
    ("/api/activo", {"nombre": "A", "valor_inicial": 10}, "valor_actualizado_en"),
    ("/api/rec", {"nombre": "R", "tipo": "gasto", "monto": 10}, "frecuencia"),
])
def test_entradas_retiradas_dan_422(client, ruta, base, campo):
    valor = "quincenal" if campo == "frecuencia" else "2026-01-01"
    r = client.post(ruta, json={**base, campo: valor})
    assert r.status_code == 422
    assert [e["loc"] for e in r.json()["detail"]] == [["body", campo]]
