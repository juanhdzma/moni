import datetime

import pytest

from backend.calculos.operaciones.defaults import CATEGORIA_TX_NO_PERMITIDA, TIPO_TX_NO_PERMITIDO

from .helpers_api import HOY_ISO, post_rechazado, rechazado, tx, tx_directa, txs_guardadas

BASE = {"fecha": HOY_ISO, "tipo": "gasto", "categoria": "Mercado", "monto": 1000}


@pytest.mark.parametrize(
    "cambios, mensaje",
    [
        ({"tipo": "transfer", "categoria": "Pago pasivo"}, TIPO_TX_NO_PERMITIDO),
        ({"categoria": "Compra activos"}, CATEGORIA_TX_NO_PERMITIDA),
        ({"tipo": "ingreso", "categoria": "Retiro inversión"}, CATEGORIA_TX_NO_PERMITIDA),
        ({"categoria": "Inventada"}, CATEGORIA_TX_NO_PERMITIDA),
        ({"tipo": "ingreso", "categoria": "Transporte"}, CATEGORIA_TX_NO_PERMITIDA),
    ],
)
def test_post_rechaza_tipo_y_categorias_que_el_formulario_no_ofrece(client, cambios, mensaje):
    post_rechazado(client, "/api/tx", {**BASE, **cambios}, ["body"], mensaje, "transacciones")


def test_post_acepta_categorias_manuales_propias_y_de_sistema_visibles(client):
    client.post("/api/categorias", json={"tipo": "gasto", "nombre": "Mascotas"})
    for tipo, categoria in [("gasto", "Mascotas"), ("gasto", "Transporte"), ("ingreso", "Salario"), ("ingreso", "Intereses")]:
        assert tx(client, tipo=tipo, categoria=categoria)["categoria"] == categoria


def test_post_acepta_fecha_futura(client):
    futura = (datetime.date.fromisoformat(HOY_ISO) + datetime.timedelta(days=30)).isoformat()
    assert tx(client, fecha=futura)["fecha"] == futura


def test_put_rechaza_cambiar_a_categoria_interna_o_inexistente(client):
    fila = tx(client)
    for categoria in ("Compra activos", "Inventada"):
        r = client.put(f"/api/tx/{fila['id']}", json={**BASE, "categoria": categoria})
        rechazado(r, ["body"], CATEGORIA_TX_NO_PERMITIDA)
    rechazado(client.put(f"/api/tx/{fila['id']}", json={**BASE, "tipo": "transfer"}), ["body"], TIPO_TX_NO_PERMITIDO)
    assert txs_guardadas()[0]["categoria"] == "Mercado"


def test_put_deja_editar_una_tx_que_ya_tiene_categoria_interna(client):
    fila = tx_directa(categoria="Compra activos")
    r = client.put(f"/api/tx/{fila['id']}", json={**BASE, "categoria": "Compra activos", "monto": 5})
    assert r.status_code == 200 and r.json()["monto"] == 5
    interna = tx_directa(tipo="transfer", categoria="Pago pasivo")
    r = client.put(f"/api/tx/{interna['id']}", json={**BASE, "tipo": "transfer", "categoria": "Pago pasivo", "monto": 7})
    assert r.status_code == 200
