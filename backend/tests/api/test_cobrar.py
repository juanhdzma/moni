from .helpers_api import HOY_ISO, txs_guardadas

PRESTAMO = {"nombre": "Amigo", "monto_prestado": 1000, "fecha_cobro": "2026-07-20"}


def _crear(client, **extra):
    r = client.post("/api/cobrar", json={**PRESTAMO, **extra})
    assert r.status_code == 200, r.text
    return r.json()


def _patrimonio(client):
    return client.get("/api/dashboard/resumen").json()["patrimonio"]


def test_prestar_y_cobrar_mueve_la_cartera_sin_cambiar_el_patrimonio(client):
    antes = _patrimonio(client)
    fila = _crear(client, crear_tx=True)
    assert (fila["saldo_actual"], fila["fecha"]) == (1000, HOY_ISO)
    assert _patrimonio(client) == antes

    r = client.post(f"/api/cobrar/{fila['id']}/cobro", json={"monto": 400})
    assert r.json()["saldo_actual"] == 600
    r = client.post(f"/api/cobrar/{fila['id']}/prestar", json={"monto": 200})
    assert (r.json()["saldo_actual"], r.json()["monto_prestado"]) == (800, 1200)
    assert _patrimonio(client) == antes
    assert [(t["tipo"], t["categoria"], t["monto"]) for t in txs_guardadas()] == [
        ("gasto", "Préstamo otorgado", 1000),
        ("ingreso", "Cobro préstamo", 400),
        ("gasto", "Préstamo otorgado", 200),
    ]


def test_sin_registrar_tx_lo_que_deben_suma_al_patrimonio_y_perdonar_lo_baja(client):
    fila = _crear(client)
    assert _patrimonio(client) == 1000
    assert txs_guardadas() == []
    client.put(f"/api/cobrar/{fila['id']}", json={**PRESTAMO, "saldo_actual": 0})
    assert _patrimonio(client) == 0
    resumen = client.get("/api/por-cobrar/resumen").json()
    assert resumen["items"] == [] and [f["id"] for f in resumen["terminados"]] == [fila["id"]]
    assert resumen["titulo_terminados"] == "Saldados (1)"


def test_cobro_mayor_al_saldo_y_saldo_mayor_a_lo_prestado_son_422(client):
    fila = _crear(client)
    r = client.post(f"/api/cobrar/{fila['id']}/cobro", json={"monto": 1001})
    assert r.status_code == 422
    assert client.post("/api/cobrar", json={**PRESTAMO, "saldo_actual": 2000}).status_code == 422
    assert client.get(f"/api/cobrar/{fila['id']}").json()["saldo_actual"] == 1000
    assert txs_guardadas() == []


def test_fecha_de_cobro_sale_en_proximas_y_el_cobro_la_oculta(client):
    fila = _crear(client)
    op = client.get("/api/proximas-operaciones").json()["items"][0]
    assert (op["tipo"], op["etiqueta"], op["monto"]) == ("cobro", "Amigo", 1000)
    client.post(f"/api/cobrar/{fila['id']}/cobro", json={"monto": 100, "op_clave": op["clave"]})
    assert client.get("/api/proximas-operaciones").json()["items"] == []


def test_resumen_mis_activos_suma_las_tres_secciones(client):
    client.post("/api/activo", json={"nombre": "Moto", "valor_inicial": 100, "valor_actual": 150})
    _crear(client)
    r = client.get("/api/mis-activos/resumen").json()
    assert (r["total"], r["ganancia_signo"], r["texto_posiciones"]) == (1150, "+", " · 2 posiciones")
    assert r["texto_ganancia"].startswith("$50 ") and "ganancia" not in r
    assert [(s["label"], s["tono"]) for s in r["segmentos"]] == [("Me deben", "cartera"), ("Bienes", "activos")]


def test_resumen_mis_activos_sin_nada_pide_un_solo_vacio_y_sin_posiciones(client):
    r = client.get("/api/mis-activos/resumen").json()
    assert r["texto_posiciones"] is None and r["texto_vacio"]["titulo"] == "Todavía no registraste activos"
    assert client.get("/api/tx").json()["hay_movimientos"] is False


def test_cobrar_exactamente_el_saldo_lo_deja_saldado(client):
    fila = _crear(client)
    r = client.post(f"/api/cobrar/{fila['id']}/cobro", json={"monto": 1000})
    assert (r.status_code, r.json()["saldo_actual"]) == (200, 0)
    resumen = client.get("/api/por-cobrar/resumen").json()
    assert resumen["items"] == [] and [f["id"] for f in resumen["terminados"]] == [fila["id"]]


def test_el_saldo_puede_ser_igual_a_lo_prestado_al_crear_y_al_editar(client):
    fila = _crear(client, saldo_actual=1000)
    r = client.put(f"/api/cobrar/{fila['id']}", json={**PRESTAMO, "saldo_actual": 1000})
    assert (r.status_code, r.json()["saldo_actual"]) == (200, 1000)
    r = client.put(f"/api/cobrar/{fila['id']}", json={"nombre": "Amigo", "monto_prestado": 1000})
    assert r.status_code == 200


def test_crear_un_prestamo_por_cobrar_con_mas_saldo_que_lo_prestado_lo_explica(client):
    r = client.post("/api/cobrar", json={"nombre": "Ana", "monto_prestado": 10, "saldo_actual": 11})
    assert r.status_code == 422
    assert [e["msg"] for e in r.json()["detail"]] == ["El saldo no puede superar lo prestado"]
