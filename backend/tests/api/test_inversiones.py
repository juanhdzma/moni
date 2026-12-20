import pytest

from .helpers_api import HOY_ISO, crear_inv, dominio_422, fila_guardada, guardadas, post_rechazado


def test_crear_sin_valor_actual_usa_monto_y_fecha_inicio(client):
    inv = crear_inv(client, fecha_inicio="2026-03-01")
    assert inv["valor_actual"] == 1000
    assert fila_guardada("inversiones", inv["id"])["valor_actualizado_en"] == "2026-03-01"


def test_crear_sin_fechas_usa_hoy(client):
    inv = crear_inv(client)
    assert inv["fecha_inicio"] == HOY_ISO
    assert fila_guardada("inversiones", inv["id"])["valor_actualizado_en"] == inv["fecha_inicio"]


def test_crear_con_crear_tx_registra_el_gasto(client):
    inv = crear_inv(client, fecha_inicio="2026-03-01", crear_tx=True)
    tx = guardadas("transacciones")[0]
    assert (tx["tipo"], tx["monto"], tx["fecha"], tx["descripcion"]) == ("gasto", 1000, "2026-03-01", f"Nueva inversión · {inv['nombre']}")


@pytest.mark.parametrize(
    "campos, campo, msg",
    [
        ({"nombre": "   "}, "nombre", "Nombre: No puede estar vacío"),
        ({"monto_invertido": 0}, "monto_invertido", "Monto invertido: Debe ser mayor que 0"),
        ({"valor_actual": -1}, "valor_actual", "Valor actual: Debe ser mayor o igual que 0"),
    ],
)
def test_crear_rechaza_nombre_vacio_y_montos_cero(client, campos, campo, msg):
    body = {"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000, "tasa_ea": 10, **campos}
    post_rechazado(client, "/api/inv", body, ["body", campo], msg, "inversiones")


def test_editar_conserva_fecha_si_el_valor_no_cambia_y_usa_hoy_si_cambia(client):
    inv = crear_inv(client, valor_actual=1000, fecha_inicio="2026-01-05")
    base = {"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000, "valor_actual": 1000, "tasa_ea": 10}
    igual = client.put(f"/api/inv/{inv['id']}", json=base).json()
    assert fila_guardada("inversiones", inv["id"])["valor_actualizado_en"] == "2026-01-05"
    cambia = client.put(f"/api/inv/{inv['id']}", json={**base, "valor_actual": 1200}).json()
    assert fila_guardada("inversiones", cambia["id"])["valor_actualizado_en"] == HOY_ISO


def test_normaliza_segun_tipo_y_vacios(client):
    variable = crear_inv(client, tipo="variable", tasa_ea=12, pago="mensual", dia_pago=5)
    assert (variable["tasa_ea"], variable["pago"], variable["dia_pago"]) == (None, None, None)
    vencimiento = crear_inv(client, pago="vencimiento", dia_pago=15, tasa_ea=8)
    assert (vencimiento["tasa_ea"], vencimiento["pago"], vencimiento["dia_pago"]) == (8, "vencimiento", None)
    mensual = crear_inv(client, pago="mensual", dia_pago=15)
    assert mensual["dia_pago"] == 15
    crudo = crear_inv(client, tipo="variable", tasa_ea="", dia_pago="", valor_actual="")
    assert (crudo["tasa_ea"], crudo["dia_pago"], crudo["valor_actual"]) == (None, None, 1000)


def test_valor_actualiza_valor_y_fecha(client):
    inv = crear_inv(client, tipo="variable", valor_actual=1000)
    r = client.post(f"/api/inv/{inv['id']}/valor", json={"nuevo_valor": 1234.6, "fecha": "2026-05-05"}).json()
    assert (r["valor_actual"], fila_guardada("inversiones", inv["id"])["valor_actualizado_en"]) == (1235, "2026-05-05")
    sin_fecha = client.post(f"/api/inv/{inv['id']}/valor", json={"nuevo_valor": 900}).json()
    assert fila_guardada("inversiones", sin_fecha["id"])["valor_actualizado_en"] == HOY_ISO
    assert client.post("/api/inv/999/valor", json={"nuevo_valor": 1}).status_code == 404
    post_rechazado(client, f"/api/inv/{inv['id']}/valor", {"nuevo_valor": 0}, ["body", "nuevo_valor"], "Nuevo valor total: Debe ser mayor que 0", "inversiones")


def test_inv_tasa_tipo_mv_se_guarda_como_ea(client):
    base = {"nombre": "CDT", "tipo": "fija", "monto_invertido": 100, "valor_actual": 100, "tasa_ea": 1, "tasa_tipo": "mv"}
    creada = client.post("/api/inv", json=base).json()
    assert round(creada["tasa_ea"], 2) == 12.68 and "tasa_tipo" not in creada
    actualizada = client.put(f"/api/inv/{creada['id']}", json={**base, "tasa_ea": 24, "tasa_tipo": "ea"}).json()
    assert actualizada["tasa_ea"] == 24
    post_rechazado(client, "/api/inv", {**base, "tasa_tipo": "x"}, ["body", "tasa_tipo"], "Tipo de tasa: Opción inválida", "inversiones")


def test_valor_con_fecha_y_hora_guarda_solo_el_dia(client):
    inv = crear_inv(client, tipo="variable")
    r = client.post(f"/api/inv/{inv['id']}/valor", json={"nuevo_valor": 5, "fecha": "2026-05-05T09:30"}).json()
    assert fila_guardada("inversiones", r["id"])["valor_actualizado_en"] == "2026-05-05"


def test_es_desactualizado_acepta_fecha_sola_y_con_hora():
    from datetime import date

    from backend.calculos.operaciones.derivados import es_desactualizado

    hoy = date(2026, 7, 1)
    assert es_desactualizado("2026-05-01", hoy) and es_desactualizado("2026-05-01T09:30", hoy)
    assert not es_desactualizado("2026-06-20", hoy) and not es_desactualizado("2026-06-20T09:30", hoy)


@pytest.mark.parametrize("campo", ["monto_invertido", "valor_actual"])
def test_montos_de_inversion_se_redondean_a_pesos(client, campo):
    assert crear_inv(client, **{campo: 100.5})[campo] == 101
    post_rechazado(client, "/api/inv", {"nombre": "x", "tipo": "fija", "monto_invertido": 0.4, "tasa_ea": 10}, ["body", "monto_invertido"], "Monto invertido: Debe ser mayor que 0", "inversiones")


def test_tasa_se_guarda_como_ea_con_dos_decimales(client):
    assert crear_inv(client, tasa_ea=12.3456)["tasa_ea"] == 12.35


ETIQUETAS_422 = {"tasa_ea": "Tasa de rendimiento", "dia_pago": "Día del mes que paga"}
TASA = "Ingresa la tasa de rendimiento"
DIA = "Ingresa el día del mes en que paga"
FIJA = {"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000, "tasa_ea": 10}


def _error(r):
    return r.status_code, [(e["loc"], e["msg"]) for e in r.json()["detail"]]


@pytest.mark.parametrize("campos,campo,detalle", [
    ({"tasa_ea": None}, "tasa_ea", TASA),
    ({"tasa_ea": 0}, "tasa_ea", TASA),
    ({"tasa_ea": ""}, "tasa_ea", TASA),
    ({"pago": "mensual"}, "dia_pago", DIA),
    ({"pago": "mensual", "dia_pago": ""}, "dia_pago", DIA),
])
def test_fija_exige_tasa_y_dia_si_paga_mensual_con_el_campo_en_el_422(client, campos, campo, detalle):
    esperado = (422, [(["body", campo], f"{ETIQUETAS_422[campo]}: {detalle}")])
    assert _error(client.post("/api/inv", json={**FIJA, **campos})) == esperado


def test_crear_fija_sin_tasa_omitida_senala_el_campo(client):
    body = {k: v for k, v in FIJA.items() if k != "tasa_ea"}
    assert _error(client.post("/api/inv", json=body)) == (422, [(["body", "tasa_ea"], f"Tasa de rendimiento: {TASA}")])


@pytest.mark.parametrize("campos", [{"tasa_ea": None}, {"tasa_ea": 0}, {"tasa_ea": ""}])
def test_editar_fija_con_tasa_vacia_senala_el_campo(client, campos):
    inv = crear_inv(client)
    r = client.put(f"/api/inv/{inv['id']}", json={**FIJA, **campos})
    assert _error(r) == (422, [(["body", "tasa_ea"], f"Tasa de rendimiento: {TASA}")])


def test_editar_a_pago_mensual_sin_dia_guardado_ni_enviado_se_rechaza(client):
    inv = crear_inv(client)
    r = client.put(f"/api/inv/{inv['id']}", json={**FIJA, "pago": "mensual"})
    assert (r.status_code, r.json()) == (422, dominio_422(DIA))


def test_editar_a_fija_sin_tasa_guardada_y_sin_enviarla_se_rechaza(client):
    inv = crear_inv(client, tipo="variable")
    body = {"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000}
    r = client.put(f"/api/inv/{inv['id']}", json=body)
    assert (r.status_code, r.json()) == (422, dominio_422(TASA))


def test_editar_inversion_en_cero_sin_tocar_el_valor(client):
    inv = crear_inv(client, tipo="variable")
    client.post(f"/api/inv/{inv['id']}/aporte", json={"monto": 500, "nuevo_valor": 0}).raise_for_status()
    body = {"nombre": "Fondo", "tipo": "variable", "monto_invertido": 1500, "valor_actual": 0}
    res = client.put(f"/api/inv/{inv['id']}", json=body)
    assert res.status_code == 200, res.text
    assert res.json()["valor_actual"] == 0

