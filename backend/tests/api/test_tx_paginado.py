import pytest

from backend.tests.helpers_frases import texto_de

from .helpers_api import tx


def test_la_lista_trae_50_y_el_resumen_cubre_todo_lo_filtrado(client):
    for _ in range(105):
        tx(client, monto=10)
    tx(client, tipo="ingreso", categoria="Salario", monto=5000)
    r = client.get("/api/tx", params={"tipo": "gasto"}).json()
    assert (len(r["items"]), r["siguiente_limite"], r["texto_ver_mas"]) == (50, 100, "Ver más")
    assert texto_de(r["resumen"]["dato"]) == "salió $1.050"
    r = client.get("/api/tx", params={"tipo": "gasto", "limite": r["siguiente_limite"]}).json()
    assert (len(r["items"]), r["siguiente_limite"]) == (100, 150)
    r = client.get("/api/tx", params={"tipo": "gasto", "limite": 150}).json()
    assert (len(r["items"]), r["siguiente_limite"], r["texto_ver_mas"]) == (105, None, None)


def test_justo_una_pagina_no_ofrece_ver_mas(client):
    for _ in range(50):
        tx(client)
    r = client.get("/api/tx").json()
    assert len(r["items"]) == 50 and r["siguiente_limite"] is None


def test_el_limite_debe_ser_positivo(client):
    r = client.get("/api/tx", params={"limite": 0})
    assert r.status_code == 422 and r.json()["detail"][0]["msg"] == "Cantidad a mostrar: Debe ser mayor o igual que 1"


@pytest.mark.parametrize("valor", ["abc", "", "2"])
def test_una_direccion_invalida_se_rechaza_en_espanol(client, valor):
    r = client.get("/api/tx", params={"dir": valor})
    assert r.status_code == 422 and r.json()["detail"][0]["msg"] == "Dirección: Opción inválida"
