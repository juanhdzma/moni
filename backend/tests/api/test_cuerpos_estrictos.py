import pytest

from backend.main import app

from .helpers_api import tx


GIGANTE = 2**63
TX = {"tipo": "gasto", "categoria": "Mercado", "monto": 10}


def _esquemas_de_cuerpo():
    spec = app.openapi()
    pendientes = [
        (f"{metodo} {ruta}", contenido["schema"])
        for ruta, metodos in spec["paths"].items()
        for metodo, op in metodos.items()
        for contenido in op.get("requestBody", {}).get("content", {}).values()
    ]
    while pendientes:
        origen, esquema = pendientes.pop()
        if "$ref" in esquema:
            esquema = spec["components"]["schemas"][esquema["$ref"].rsplit("/", 1)[1]]
        pendientes += [(origen, s) for s in esquema.get("anyOf", [])]
        if "properties" in esquema:
            yield origen, esquema
            pendientes += [(origen, s) for s in esquema["properties"].values() if "$ref" in s]


def test_todos_los_cuerpos_prohiben_campos_extra():
    esquemas = list(_esquemas_de_cuerpo())
    assert len(esquemas) > 25
    assert [o for o, e in esquemas if e.get("additionalProperties") is not False] == []


def test_la_suscripcion_push_admite_expiration_time(client):
    sub = {"endpoint": "https://web.push.apple.com/x", "keys": {"p256dh": "BNcRdreALRFXTkOOUHK1EtK2wtaz5Ry4YfYCA_0QTpQtUbVlUls0VJXg7A8u-Ts1XbjhazAkj7I99e8QcYP7DkM", "auth": "tBHItJI5svbpez7KI4CCXg"}, "expirationTime": None}
    assert client.post("/api/push/subscribe", json=sub).status_code == 200
    assert client.post("/api/push/subscribe", json={**sub, "otro": 1}).status_code == 422


@pytest.mark.parametrize("metodo,ruta,cuerpo", [
    ("get", f"/api/tx/{GIGANTE}", None),
    ("delete", f"/api/tx/{GIGANTE}", None),
    ("get", f"/api/tx/opciones?tx_id={GIGANTE}", None),
    ("get", f"/api/pasivo/{GIGANTE}", None),
    ("put", f"/api/rec/{GIGANTE}", {"nombre": "R", "tipo": "gasto", "monto": 1, "frecuencia": "mensual"}),
    ("post", f"/api/cobrar/{GIGANTE}/cobro", {"monto": 1}),
    ("delete", f"/api/auth/sesiones/{GIGANTE}", None),
    ("delete", f"/api/auth/passkeys/{GIGANTE}", None),
    ("delete", f"/api/push/suscripciones/{GIGANTE}", None),
    ("post", "/api/tx", {**TX, "tarjeta_id": GIGANTE}),
    ("post", "/api/ops-ocultas", {"clave": f"pasivo:{GIGANTE}:2026-01-01"}),
    ("post", "/api/tx", {**TX, "op_clave": f"pasivo:{GIGANTE}:2026-01-01"}),
])
def test_un_id_fuera_de_rango_es_422_y_no_500(client, metodo, ruta, cuerpo):
    r = client.request(metodo, ruta, json=cuerpo)
    assert r.status_code == 422, r.text


@pytest.mark.parametrize("ruta,base,campo", [
    ("/api/tx", TX, {"op_clave": "pasivo:1:2026-01-01"}),
    ("/api/inv", {"nombre": "I", "tipo": "variable", "monto_invertido": 10}, {"crear_tx": True}),
    ("/api/activo", {"nombre": "A", "valor_inicial": 10}, {"crear_tx": True}),
])
def test_los_flags_solo_se_aceptan_al_crear(client, ruta, base, campo):
    creado = client.post(ruta, json={**base, **campo})
    assert creado.status_code == 200, creado.text
    r = client.put(f"{ruta}/{creado.json()['id']}", json={**base, **campo})
    assert r.status_code == 422 and r.json()["detail"][0]["type"] == "extra_forbidden"


@pytest.mark.parametrize("categoria", ["   ", "\t"])
def test_una_categoria_en_blanco_se_rechaza(client, categoria):
    r = client.post("/api/tx", json={**TX, "categoria": categoria})
    assert r.status_code == 422 and r.json()["detail"][0]["msg"] == "Categoría: No puede estar vacío"
    fila = tx(client)
    assert client.put(f"/api/tx/{fila['id']}", json={**TX, "categoria": categoria}).status_code == 422


def test_la_categoria_se_guarda_sin_espacios_alrededor(client):
    assert tx(client, categoria="  Mercado  ")["categoria"] == "Mercado"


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
