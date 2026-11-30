from .helpers_api import dominio_422, HOY_ISO, fila_guardada, tx


def _put(client, ruta, tabla, creado, cuerpo):
    antes = fila_guardada(tabla, creado["id"])
    r = client.put(f"/api/{ruta}/{creado['id']}", json=cuerpo)
    assert r.status_code == 200, r.text
    return antes, fila_guardada(tabla, creado["id"])


def _sin_cambios(client, ruta, tabla, alta, minimo):
    creado = client.post(f"/api/{ruta}", json=alta).json()
    antes, despues = _put(client, ruta, tabla, creado, minimo)
    assert despues == antes


def test_inversion_conserva_lo_omitido(client):
    alta = {"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000, "valor_actual": 5000, "tasa_ea": 12,
            "pago": "mensual", "dia_pago": 7, "fecha_inicio": "2026-01-02"}
    _sin_cambios(client, "inv", "inversiones", alta, {"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000})


def test_bien_conserva_lo_omitido(client):
    alta = {"nombre": "Casa", "valor_inicial": 1000, "valor_actual": 9000, "fecha_adquisicion": "2026-01-02"}
    _sin_cambios(client, "activo", "activos", alta, {"nombre": "Casa", "valor_inicial": 1000})


def test_por_cobrar_conserva_lo_omitido(client):
    alta = {"nombre": "Ana", "monto_prestado": 1000, "saldo_actual": 200, "fecha": "2026-01-02",
            "fecha_cobro": "2026-08-01", "notas": "n"}
    _sin_cambios(client, "cobrar", "por_cobrar", alta, {"nombre": "Ana", "monto_prestado": 1000})


def test_por_cobrar_rechaza_dejar_el_saldo_por_encima_de_lo_prestado_y_permite_borrar_la_fecha_de_cobro(client):
    creado = client.post("/api/cobrar", json={"nombre": "Ana", "monto_prestado": 1000, "fecha_cobro": "2026-08-01"}).json()
    r = client.put(f"/api/cobrar/{creado['id']}", json={"nombre": "Ana", "monto_prestado": 500})
    assert (r.status_code, r.json()) == (422, dominio_422("El saldo no puede superar lo prestado"))
    _, despues = _put(client, "cobrar", "por_cobrar", creado, {"nombre": "Ana", "monto_prestado": 1000, "fecha_cobro": ""})
    assert (despues["fecha_cobro"], despues["saldo_actual"]) == ("", 1000)
    assert client.put("/api/cobrar/999", json={"nombre": "A", "monto_prestado": 1}).status_code == 404


def test_prestamo_conserva_lo_omitido(client):
    alta = {"nombre": "Banco", "monto_inicial": 900, "saldo_actual": 800, "tasa_ea": 20, "cuota_mensual": 100,
            "fecha_inicio": "2026-01-02", "dia_cuota": 5}
    _sin_cambios(client, "pasivo", "pasivos", alta, {"nombre": "Banco"})


def test_tarjeta_con_saldo_a_favor_conserva_clase_y_saldo(client):
    alta = {"nombre": "Visa", "clase_pasivo": "tarjeta", "saldo_actual": -50, "cupo": 1000, "franquicia": "Amex"}
    _sin_cambios(client, "pasivo", "pasivos", alta, {"nombre": "Visa"})


def test_recurrente_conserva_lo_omitido(client):
    base = {"nombre": "N", "tipo": "gasto", "monto": 10, "frecuencia": "mensual"}
    alta = {**base, "activo": False, "fecha_inicio": "2026-01-02", "notas": "n"}
    _sin_cambios(client, "rec", "recurrentes", alta, base)


def test_movimiento_conserva_lo_omitido_aunque_la_fecha_sea_vieja_con_hora(client, tarjeta):
    fila = tx(client, tarjeta_id=tarjeta["id"], notas="n", descripcion="d")
    base = {"tipo": "gasto", "categoria": "Comida", "monto": 1000}
    from backend.core import db

    with db.conexion() as conn:
        conn.execute("UPDATE transacciones SET fecha = '2026-01-02T08:30'")
        conn.commit()
    antes, despues = _put(client, "tx", "transacciones", fila, base)
    assert despues == antes
    assert fila_guardada("pasivos", tarjeta["id"])["saldo_actual"] == 1000
    assert client.get(f"/api/tx/{fila['id']}").json()["fecha"] == "2026-01-02T08:30"
    assert antes["fecha"] != HOY_ISO
