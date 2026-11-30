import pytest

from backend.calculos.operaciones.tasas import equivalencia_tasa


def test_calc_tasa(client):
    assert client.get("/api/calc/tasa", params={"valor": 12.68, "tipo": "ea"}).json() == {"texto": "Equivale a 0,9998% MV"}
    assert client.get("/api/calc/tasa", params={"valor": 1, "tipo": "mv"}).json() == {"texto": "Equivale a 12,68% EA"}
    assert client.get("/api/calc/tasa", params={"valor": 0}).json() == {"texto": None}
    assert client.get("/api/calc/tasa", params={"valor": 1, "tipo": "x"}).status_code == 422


def test_calc_tasa_ida_y_vuelta_no_acumula_error_de_float():
    ea = equivalencia_tasa(0.1, "mv")["ea"]
    assert equivalencia_tasa(ea, "ea")["mv"] == pytest.approx(0.1, abs=1e-12)


@pytest.mark.parametrize("valor", ["nan", "inf", "-inf", "1e308", "1001"])
def test_calc_tasa_rechaza_valores_fuera_de_rango(client, valor):
    r = client.get("/api/calc/tasa", params={"valor": valor, "tipo": "mv"})
    assert r.status_code == 422
