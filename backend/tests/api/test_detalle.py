from .helpers_api import (
    ACTIVO_DERIVADOS,
    HOY,
    INV_DERIVADOS,
    PASIVO_DERIVADOS,
    REC_DERIVADOS,
    TX_DERIVADOS,
    guardadas,
    sembrar,
)


def _crear_uno_de_cada(client):
    sembrar(client)
    ids = {}
    for ruta, nombre in (("tx", "transacciones"), ("pasivo", "pasivos"), ("inv", "inversiones"), ("rec", "recurrentes")):
        ids[ruta] = [r["id"] for r in guardadas(nombre)]
    return ids


def test_detalle_devuelve_la_fila_con_derivados(client):
    client.post("/api/rec", json={"nombre": "Netflix", "tipo": "gasto", "monto": 10, "frecuencia": "mensual", "fecha_inicio": HOY.isoformat()})
    ids = _crear_uno_de_cada(client)
    esperados = {"tx": TX_DERIVADOS, "pasivo": PASIVO_DERIVADOS, "inv": INV_DERIVADOS, "rec": REC_DERIVADOS}
    for ruta, derivados in esperados.items():
        fila = client.get(f"/api/{ruta}/{ids[ruta][0]}").json()
        assert derivados <= set(fila), ruta
        assert fila["id"] == ids[ruta][0]


def test_detalle_no_pisa_rutas_fijas(client):
    assert "fijas" in client.get("/api/inv/resumen").json()
    assert "neto_mensual" in client.get("/api/rec/resumen").json()
    assert {"categorias", "inicial"} <= set(client.get("/api/tx/opciones").json())


def test_detalle_tx_trae_la_tarjeta(client):
    tarjeta = client.post("/api/pasivo", json={"nombre": "Visa", "clase_pasivo": "tarjeta", "cupo": 1000, "franquicia": "Visa"}).json()
    tx = client.post("/api/tx", json={"tipo": "gasto", "categoria": "Transporte", "monto": 5, "tarjeta_id": tarjeta["id"]}).json()
    assert client.get(f"/api/tx/{tx['id']}").json()["metodo_pago"] == "Visa"


def test_detalle_activo_trae_derivados_y_404(client):
    a = client.post("/api/activo", json={"nombre": "Moto", "valor_inicial": 1000, "valor_actual": 1500}).json()
    fila = client.get(f"/api/activo/{a['id']}").json()
    assert ACTIVO_DERIVADOS <= set(fila) and fila["id"] == a["id"]
    assert client.get("/api/activo/999").status_code == 404


def test_rutas_de_id_solo_aceptan_enteros(client):
    assert client.delete("/api/pasivo/abc").status_code in (404, 405)
    assert client.put("/api/pasivo/abc", json={"nombre": "x"}).status_code in (404, 405)
    assert client.put("/api/activo/abc", json={"nombre": "x", "valor_inicial": 1}).status_code in (404, 405)


def test_las_filas_traen_sus_textos_en_resumen_y_detalle(client):
    s = sembrar(client)
    activo = client.get("/api/activos/resumen").json()["items"][0]
    assert activo["textos"]["compra"].startswith("Compra $")
    assert client.get(f"/api/activo/{activo['id']}").json()["textos"] == activo["textos"]
    resumen = client.get("/api/inv/resumen").json()
    inv = (resumen["fijas"] + resumen["variables"])[0]
    assert client.get(f"/api/inv/{inv['id']}").json()["textos"] == inv["textos"]
    recurrentes = client.get("/api/rec/resumen").json()
    for rec in recurrentes["ingresos"] + recurrentes["gastos"]:
        assert rec["mensual_tono"] == ("cartera" if rec["tipo"] == "ingreso" else "gasto")
        assert client.get(f"/api/rec/{rec['id']}").json()["textos"] == rec["textos"]
    pasivo = client.get(f"/api/pasivo/{s['pasivo']['id']}").json()
    assert pasivo["frases"]["confirmar_eliminar"] == f'¿Eliminar "{pasivo["nombre"]}"?'


def test_seguridad_trae_sus_frases(client):
    (sesion,) = client.get("/api/auth/sesiones").json()
    assert sesion["titulo"] and " · clave · " in sesion["detalle"]
    assert sesion["confirmar_eliminar"] == "Confirma con tu clave para revocar la sesión de «otro dispositivo»."
    textos = client.get("/api/meta").json()["textos"]["seguridad"]
    assert "{nombre}" in textos["confirmar_agregar"]
