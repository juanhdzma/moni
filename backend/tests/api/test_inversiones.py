import pytest

from backend.calculos.base.fechas import hoy_bogota

from .helpers_inversiones import crear, fila_inv


def test_crear_sin_valor_actual_usa_monto_y_fecha_inicio(client):
    inv = crear(client, fecha_inicio="2026-03-01")
    assert inv["valor_actual"] == 1000
    assert fila_inv(client, inv["id"])["valor_actualizado_en"] == "2026-03-01"


def test_crear_sin_fechas_usa_hoy(client):
    inv = crear(client)
    assert inv["fecha_inicio"] == hoy_bogota().isoformat()
    assert fila_inv(client, inv["id"])["valor_actualizado_en"] == inv["fecha_inicio"]


def test_crear_con_crear_tx_registra_el_gasto(client):
    inv = crear(client, fecha_inicio="2026-03-01", crear_tx=True)
    tx = client.get("/api/backup").json()["transacciones"][0]
    assert (tx["tipo"], tx["monto"], tx["fecha"], tx["descripcion"]) == ("gasto", 1000, "2026-03-01", f"Nueva inversión · {inv['nombre']}")


@pytest.mark.parametrize("campos", [{"nombre": "   "}, {"monto_invertido": 0}, {"valor_actual": 0}])
def test_crear_rechaza_nombre_vacio_y_montos_cero(client, campos):
    body = {"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000, **campos}
    assert client.post("/api/inv", json=body).status_code == 422


def test_editar_conserva_fecha_si_el_valor_no_cambia_y_usa_hoy_si_cambia(client):
    inv = crear(client, valor_actual=1000, valor_actualizado_en="2026-01-05")
    base = {"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000, "valor_actual": 1000}
    igual = client.put(f"/api/inv/{inv['id']}", json=base).json()
    assert fila_inv(client, inv["id"])["valor_actualizado_en"] == "2026-01-05"
    cambia = client.put(f"/api/inv/{inv['id']}", json={**base, "valor_actual": 1200}).json()
    actualizado = fila_inv(client, cambia["id"])["valor_actualizado_en"]
    assert actualizado.startswith(hoy_bogota().isoformat()) and "T" in actualizado


def test_editar_respeta_fecha_explicita(client):
    inv = crear(client)
    r = client.put(f"/api/inv/{inv['id']}", json={
        "nombre": "CDT", "tipo": "fija", "monto_invertido": 1000, "valor_actual": 900, "valor_actualizado_en": "2026-02-02",
    }).json()
    assert fila_inv(client, r["id"])["valor_actualizado_en"] == "2026-02-02"


@pytest.mark.parametrize("pago,esperado", [("vencimiento", True), ("mensual", False), (None, False)])
def test_capitaliza_default_segun_pago(client, pago, esperado):
    inv = crear(client, pago=pago, dia_pago=15 if pago == "mensual" else None)
    assert client.get(f"/api/inv/{inv['id']}").json()["capitaliza_default"] is esperado


def test_resumen_trae_texto_de_posiciones_y_tipos(client):
    assert client.get("/api/inv/resumen").json()["texto_posiciones"] == "0 posiciones"
    crear(client)
    assert client.get("/api/inv/resumen").json()["texto_posiciones"] == "1 posición"


def test_normaliza_segun_tipo_y_vacios(client):
    variable = crear(client, tipo="variable", tasa_ea=12, pago="mensual", dia_pago=5)
    assert (variable["tasa_ea"], variable["pago"], variable["dia_pago"]) == (None, None, None)
    vencimiento = crear(client, pago="vencimiento", dia_pago=15, tasa_ea=8)
    assert (vencimiento["tasa_ea"], vencimiento["pago"], vencimiento["dia_pago"]) == (8, "vencimiento", None)
    mensual = crear(client, pago="mensual", dia_pago=15)
    assert mensual["dia_pago"] == 15
    crudo = crear(client, tasa_ea="", dia_pago="", valor_actual="", pago="vencimiento")
    assert (crudo["tasa_ea"], crudo["dia_pago"], crudo["valor_actual"]) == (None, None, 1000)
    sin_tasa = crear(client, tasa_ea=0)
    assert sin_tasa["tasa_ea"] is None


def test_valor_actualiza_valor_y_fecha(client):
    inv = crear(client, tipo="variable", valor_actual=1000)
    r = client.post(f"/api/inv/{inv['id']}/valor", json={"nuevo_valor": 1234.6, "fecha": "2026-05-05"}).json()
    assert (r["valor_actual"], fila_inv(client, inv["id"])["valor_actualizado_en"]) == (1235, "2026-05-05")
    sin_fecha = client.post(f"/api/inv/{inv['id']}/valor", json={"nuevo_valor": 900}).json()
    actualizado = fila_inv(client, sin_fecha["id"])["valor_actualizado_en"]
    assert actualizado.startswith(hoy_bogota().isoformat()) and "T" in actualizado
    assert client.post("/api/inv/999/valor", json={"nuevo_valor": 1}).status_code == 404
    assert client.post(f"/api/inv/{inv['id']}/valor", json={"nuevo_valor": 0}).status_code == 422


def test_inv_tasa_tipo_mv_se_guarda_como_ea(client):
    base = {"nombre": "CDT", "tipo": "fija", "monto_invertido": 100, "valor_actual": 100, "tasa_ea": 1, "tasa_tipo": "mv"}
    creada = client.post("/api/inv", json=base).json()
    assert round(creada["tasa_ea"], 2) == 12.68 and "tasa_tipo" not in creada
    actualizada = client.put(f"/api/inv/{creada['id']}", json={**base, "tasa_ea": 24, "tasa_tipo": "ea"}).json()
    assert actualizada["tasa_ea"] == 24
    assert client.post("/api/inv", json={**base, "tasa_tipo": "x"}).status_code == 422


def test_valor_con_fecha_y_hora_o_solo_fecha_se_guarda_tal_cual(client):
    inv = crear(client, tipo="variable")
    r = client.post(f"/api/inv/{inv['id']}/valor", json={"nuevo_valor": 5, "fecha": "2026-05-05T09:30"}).json()
    assert fila_inv(client, r["id"])["valor_actualizado_en"] == "2026-05-05T09:30"


def test_es_desactualizado_acepta_fecha_sola_y_con_hora():
    from datetime import date

    from backend.calculos.base.fechas import es_desactualizado

    hoy = date(2026, 7, 1)
    assert es_desactualizado("2026-05-01", hoy) and es_desactualizado("2026-05-01T09:30", hoy)
    assert not es_desactualizado("2026-06-20", hoy) and not es_desactualizado("2026-06-20T09:30", hoy)


@pytest.mark.parametrize("campo", ["monto_invertido", "valor_actual"])
def test_montos_de_inversion_se_redondean_a_pesos(client, campo):
    assert crear(client, **{campo: 100.5})[campo] == 101
    assert client.post("/api/inv", json={"nombre": "x", "tipo": "fija", "monto_invertido": 0.4}).status_code == 422


def test_tasa_se_guarda_como_ea_con_dos_decimales(client):
    assert crear(client, tasa_ea=12.3456)["tasa_ea"] == 12.35
