from .helpers_api import tx, tx_directa


def _tarjeta(client, nombre="Visa Oro"):
    return client.post(
        "/api/pasivo", json={"nombre": nombre, "monto_inicial": 0, "saldo_actual": 0, "clase_pasivo": "tarjeta"}
    ).json()


def test_opciones_de_movimiento_nuevo(client):
    t = _tarjeta(client)
    client.post("/api/pasivo", json={"nombre": "Credito", "monto_inicial": 10, "saldo_actual": 10})
    client.post("/api/categorias", json={"tipo": "gasto", "nombre": "Mascotas"})
    o = client.get("/api/tx/opciones").json()
    assert o["tarjetas"] == [{"id": t["id"], "nombre": "Visa Oro"}]
    assert o["categorias"] == {"gasto": ["Mercado", "Transporte", "Otros", "Mascotas"], "ingreso": ["Salario", "Otros", "Intereses", "Dividendos"]}
    assert o["categoria_default"] == {"ingreso": o["categorias"]["ingreso"][0], "gasto": o["categorias"]["gasto"][0]}
    assert o["inicial"]["tipo"] == "gasto"
    assert o["inicial"]["categoria"] == o["categoria_default"]["gasto"]
    assert o["inicial"]["tarjeta_id"] is None
    assert o["inicial"]["fecha"] == "2026-07-15"
    assert o["categoria_default"] == {"ingreso": "Salario", "gasto": "Mercado"}


def test_opciones_de_edicion_conservan_categoria_vieja_y_tarjeta(client):
    t = _tarjeta(client)
    fila = tx_directa(categoria="Categoría vieja", tarjeta_id=t["id"], fecha="2026-03-10")
    o = client.get("/api/tx/opciones", params={"tx_id": fila["id"]}).json()
    assert o["categorias"]["gasto"][-1] == "Categoría vieja"
    assert "Categoría vieja" not in o["categorias"]["ingreso"]
    assert o["inicial"] == {"tipo": "gasto", "categoria": "Categoría vieja", "tarjeta_id": t["id"], "fecha": "2026-03-10"}


def test_opciones_ingreso_y_tarjeta_borrada(client):
    t = _tarjeta(client)
    fila = tx(client, tarjeta_id=t["id"])
    client.delete(f"/api/pasivo/{t['id']}")
    o = client.get("/api/tx/opciones", params={"tx_id": fila["id"]}).json()
    assert o["inicial"]["tarjeta_id"] == t["id"]
    assert o["tarjetas"] == [{"id": t["id"], "nombre": "Visa Oro (eliminada)"}]
    assert client.get("/api/tx/opciones").json()["tarjetas"] == []
    ing = tx(client, tipo="ingreso", categoria="Salario")
    o = client.get("/api/tx/opciones", params={"tx_id": ing["id"]}).json()
    assert o["inicial"]["tipo"] == "ingreso" and "Salario" in o["categorias"]["ingreso"]


def test_opciones_tx_inexistente(client):
    assert client.get("/api/tx/opciones", params={"tx_id": 999}).status_code == 404


def test_fecha_omitida_toma_hoy_de_bogota(client):
    r = client.post("/api/tx", json={"tipo": "gasto", "categoria": "Transporte", "monto": 10})
    assert r.status_code == 200
    assert r.json()["fecha"] == "2026-07-15" and r.json()["monto"] == 10


def test_listado_trae_etiquetas_de_tipo(client):
    tx(client, tipo="ingreso", categoria="Salario")
    tx(client)
    body = client.get("/api/tx").json()
    assert {i["tipo_label"] for i in body["items"]} == {"Ingreso", "Gasto"}
    assert body["opciones"]["tipos"] == [{"value": "ingreso", "label": "Ingresos"}, {"value": "gasto", "label": "Gastos"}]


def test_columna_invalida_422(client):
    assert client.get("/api/tx", params={"col": "nada"}).status_code == 422


def test_editar_un_movimiento_interno_conserva_su_categoria(client):
    fila = tx_directa(categoria="Compra activos")
    o = client.get("/api/tx/opciones", params={"tx_id": fila["id"]}).json()
    assert o["inicial"]["categoria"] == "Compra activos" and o["categorias"]["gasto"][-1] == "Compra activos"
    assert o["categoria_default"]["gasto"] == "Mercado"
    assert client.get("/api/tx", params={"cat": "Compra activos"}).json()["opciones"]["categorias"] == ["Compra activos"]
