import pytest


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
