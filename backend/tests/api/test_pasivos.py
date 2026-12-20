from .helpers_api import HOY_ISO, editable, fila_guardada, post_rechazado, rechazado, txs_guardadas


def test_crear_pasivo_con_crear_tx_registra_el_credito(client):
    client.post(
        "/api/pasivo",
        json={"nombre": "Credito", "monto_inicial": 500_000, "saldo_actual": 500_000, "crear_tx": True},
    )
    tx = txs_guardadas()[0]
    assert (tx["tipo"], tx["monto"], tx["categoria"]) == ("ingreso", 500_000, "Crédito recibido")


def test_crear_tarjeta_nunca_registra_tx(client):
    client.post(
        "/api/pasivo",
        json={"nombre": "Visa", "monto_inicial": 0, "saldo_actual": 0, "clase_pasivo": "tarjeta", "crear_tx": True},
    )
    assert txs_guardadas() == []


def test_tarjeta_ignora_los_campos_de_prestamo(client):
    r = client.post(
        "/api/pasivo",
        json={
            "nombre": "  Visa  ", "clase_pasivo": "tarjeta", "monto_inicial": 5, "tasa_ea": 30, "cuota_mensual": 9,
            "fecha_inicio": "2026-01-01", "dia_cuota": 1, "cupo": 1000, "franquicia": "Visa",
            "crear_tx": True,
        },
    ).json()
    assert r["nombre"] == "Visa" and r["cupo"] == 1000 and r["franquicia"] == "Visa"
    assert (r["monto_inicial"], r["tasa_ea"], r["cuota_mensual"], r["fecha_inicio"], r["proxima_cuota"], r["dia_cuota"]) == (0, 0, 0, "", "", None)
    assert txs_guardadas() == []


def test_prestamo_ignora_cupo_y_exige_saldo(client):
    sin_saldo = client.post("/api/pasivo", json={"nombre": "X", "monto_inicial": 100})
    assert sin_saldo.status_code == 422 and "Saldo requerido" in sin_saldo.text
    r = client.post("/api/pasivo", json={"nombre": "X", "saldo_actual": 100, "cupo": 5, "franquicia": "Visa"}).json()
    assert (r["cupo"], r["franquicia"]) == (0, "")


def test_franquicia_invalida_y_nombre_vacio_son_422(client):
    base = {"nombre": "V", "clase_pasivo": "tarjeta"}
    post_rechazado(client, "/api/pasivo", {**base, "franquicia": "Diners"}, ["body", "franquicia"], "Franquicia: Opción inválida", "pasivos")
    post_rechazado(client, "/api/pasivo", {**base, "nombre": "   "}, ["body", "nombre"], "Nombre: No puede estar vacío", "pasivos")


def test_resumen_trae_frases_resueltas(client, prestamo, tarjeta):
    r = client.get("/api/pasivos/resumen").json()
    assert r["dato"] == {
        "partes": [{"texto": "$100.000", "tono": "fuerte"}, {"texto": "/mes en cuotas", "tono": None}],
    }
    credito = r["creditos"][0]["frases"]
    assert credito["detalle"] == "24,00% EA · $100.000/mes"
    assert credito["progreso_texto"] == "0,0% pagado"
    assert r["tarjetas"][0]["frases"]["detalle"] == "Cupo $1.000.000"


def test_get_pasivo_devuelve_frases_como_el_resumen(client, prestamo):
    pasivo = client.get(f"/api/pasivo/{prestamo['id']}").json()
    resumen = client.get("/api/pasivos/resumen").json()
    assert pasivo["frases"] == resumen["creditos"][0]["frases"]


def test_normalizar_tasa_convierte_mv_a_ea():
    from backend.calculos.operaciones import normalizar_tasa

    assert normalizar_tasa({"tasa_ea": 12.5}) == {"tasa_ea": 12.5}
    convertida = normalizar_tasa({"tasa_ea": 2, "tasa_tipo": "mv"})
    assert "tasa_tipo" not in convertida and convertida["tasa_ea"] > 26


def test_clase_pasivo_sale_en_las_filas_y_progreso_no_pasa_de_100(client, prestamo):
    assert prestamo["clase_pasivo"] == "prestamo"
    tarjeta = client.post("/api/pasivo", json={"nombre": "Visa", "clase_pasivo": "tarjeta", "cupo": 1000}).json()
    assert tarjeta["clase_pasivo"] == "tarjeta"
    assert client.get(f"/api/pasivo/{tarjeta['id']}").json()["clase_pasivo"] == "tarjeta"
    sobrepagada = client.put(f"/api/pasivo/{prestamo['id']}", json={**editable(prestamo), "monto_inicial": 100, "saldo_actual": 0})
    assert sobrepagada.json()["clase_pasivo"] == "prestamo"
    creciente = client.put(f"/api/pasivo/{prestamo['id']}", json={**editable(prestamo), "monto_inicial": 100, "saldo_actual": 500}).json()
    pasivo = client.get(f"/api/pasivo/{creciente['id']}").json()
    assert pasivo["progreso_pct"] == 0 and "intereses_pagados" not in pasivo


def test_credito_con_crear_tx_sin_fecha_usa_hoy_y_el_listado_responde(client):
    pasivo = client.post(
        "/api/pasivo", json={"nombre": "Libre", "monto_inicial": 500_000, "saldo_actual": 500_000, "crear_tx": True}
    ).json()
    assert pasivo["fecha_inicio"] == HOY_ISO
    assert txs_guardadas()[0]["fecha"] == pasivo["fecha_inicio"]
    listado = client.get("/api/tx").json()["items"]
    assert [(t["monto_firmado"], t["categoria"], t["fecha"]) for t in listado] == [(500_000, "Crédito recibido", pasivo["fecha_inicio"])]


def test_resumen_frases_de_tarjeta_texto_vacio_y_campos_retirados(client, tarjeta):
    r = client.get("/api/pasivos/resumen").json()
    frases = r["tarjetas"][0]["frases"]
    assert frases["disponible_texto"] == "$1.000.000" and frases["intereses_texto"] is None
    assert r["tarjetas"][0]["tiene_cupo"] is True
    assert "total_cuotas" not in r and "meses_restantes" not in r["tarjetas"][0]


def test_tiene_cupo_en_el_detalle(client, prestamo, tarjeta):
    assert client.get(f"/api/pasivo/{tarjeta['id']}").json()["tiene_cupo"] is True
    assert client.get(f"/api/pasivo/{prestamo['id']}").json()["tiene_cupo"] is False


def test_credito_saldado_se_puede_editar_pero_no_crear_sin_saldo(client):
    pasivo = client.post("/api/pasivo", json={"nombre": "X", "monto_inicial": 100, "saldo_actual": 100}).json()
    editada = client.put(f"/api/pasivo/{pasivo['id']}", json={"nombre": "X2", "monto_inicial": 100, "saldo_actual": 0})
    assert editada.status_code == 200
    assert (editada.json()["nombre"], editada.json()["saldo_actual"]) == ("X2", 0)
    post_rechazado(client, "/api/pasivo", {"nombre": "Y", "monto_inicial": 100}, ["body"], "Saldo requerido", "pasivos")


def test_montos_de_pasivo_se_redondean_a_pesos(client):
    r = client.post("/api/pasivo", json={
        "nombre": "P", "monto_inicial": 100.5, "saldo_actual": 100.5, "cuota_mensual": 10.5, "crear_tx": True,
    }).json()
    assert (r["monto_inicial"], r["saldo_actual"], r["cuota_mensual"]) == (101, 101, 11)
    assert [t["monto_firmado"] for t in client.get("/api/tx").json()["items"]] == [101]
    post_rechazado(client, "/api/pasivo", {"nombre": "P", "saldo_actual": 0.4}, ["body"], "Saldo requerido", "pasivos")


def test_clase_pasivo_sale_en_las_filas_sin_es_tarjeta(client):
    t = client.post("/api/pasivo", json={"nombre": "V", "clase_pasivo": "tarjeta", "cupo": 10}).json()
    assert t["clase_pasivo"] == "tarjeta" and "es_tarjeta" not in t
    p = client.post("/api/pasivo", json={"nombre": "P", "saldo_actual": 5}).json()
    assert p["clase_pasivo"] == "prestamo" and "es_tarjeta" not in p
    assert client.get(f"/api/pasivo/{t['id']}").json()["clase_pasivo"] == "tarjeta"
    resumen = client.get("/api/pasivos/resumen").json()
    assert {d["clase_pasivo"] for d in resumen["creditos"] + resumen["tarjetas"]} == {"tarjeta", "prestamo"}
    assert not {"es_tarjeta", "activa", "vigente"} & set(resumen["creditos"][0])
    post_rechazado(client, "/api/pasivo", {"nombre": "X", "clase_pasivo": "otra"}, ["body", "clase_pasivo"], "Tipo de pasivo: Opción inválida", "pasivos")


def test_tasa_pasivo_ea_a_dos_decimales_y_mv_convertida():
    from backend.calculos.operaciones import normalizar_tasa

    assert normalizar_tasa({"tasa_ea": 12.3456}) == {"tasa_ea": 12.35}
    assert normalizar_tasa({"tasa_ea": 1, "tasa_tipo": "mv"})["tasa_ea"] == 12.68


def test_es_tarjeta_en_el_body_se_rechaza_en_espanol(client, prestamo):
    body = {"nombre": "Visa", "es_tarjeta": True, "cupo": 1000}
    for r in (client.post("/api/pasivo", json=body), client.put(f"/api/pasivo/{prestamo['id']}", json=body)):
        rechazado(r, ["body", "es_tarjeta"], "Campo no permitido")


def test_sugerencia_de_pago_de_un_prestamo(client, prestamo):
    pago = client.get(f"/api/pasivo/{prestamo['id']}").json()["pago"]
    assert pago["cuota"]["monto"] == 100_000 and pago["cuota"]["nuevo_saldo"] is None
    assert pago["abono"]["monto"] is None
    assert pago["liquidar"]["monto"] == 1_000_000 and pago["liquidar"]["nuevo_saldo"] == 0
    assert all(pago[m]["hint"] for m in pago)


def test_la_cuota_sugerida_no_pasa_del_saldo_y_sin_cuota_no_hay_monto(client, prestamo):
    url = f"/api/pasivo/{prestamo['id']}"
    cuerpo = {**editable(prestamo), "saldo_actual": 40_000}
    client.put(url, json=cuerpo)
    assert client.get(url).json()["pago"]["cuota"]["monto"] == 40_000
    client.put(url, json={**cuerpo, "cuota_mensual": 0})
    sin_cuota = client.get(url).json()["pago"]["cuota"]
    assert sin_cuota["monto"] is None and sin_cuota["hint"] == "Ingresa el monto de la cuota."


def test_sugerencia_de_pago_de_una_tarjeta(client):
    t = client.post("/api/pasivo", json={"nombre": "Visa", "clase_pasivo": "tarjeta", "cupo": 1000, "saldo_actual": 300}).json()
    pago = client.get(f"/api/pasivo/{t['id']}").json()["pago"]
    assert pago["cuota"]["monto"] is None
    assert pago["liquidar"]["monto"] == 300


def test_crear_prestamo_sin_monto_inicial_lo_iguala_al_saldo_y_las_frases_cuadran(client):
    p = client.post("/api/pasivo", json={"nombre": "Libre", "saldo_actual": 300_000, "crear_tx": True}).json()
    assert p["monto_inicial"] == 300_000
    assert txs_guardadas()[0]["monto"] == 300_000
    columnas = {c["etiqueta"]: c["texto"] for c in client.get(f"/api/pasivo/{p['id']}").json()["frases"]["columnas"]}
    assert columnas["Total"] == "$300.000" and columnas["Capital"] == "$0"
