from backend.tests.conftest import CLAVE_TEST
import datetime

from backend.core import db
from backend.core.sql import insert_tx
from backend.schemas.pasivo import PasivoIn

HOY = datetime.date(2026, 7, 15)
HOY_ISO = HOY.isoformat()
MES = HOY_ISO[:7]

TX_KEYS = {"id", "fecha", "tipo", "categoria", "descripcion", "monto", "notas", "tarjeta_id"}
TX_DERIVADOS = {"monto_firmado", "monto_signo", "metodo_pago", "editable", "tono", "icono_url"}
PASIVO_DERIVADOS = {
    "progreso_pct", "uso_pct", "modos_disponibles", "icono_url", "tono_progreso", "tono_uso",
}
INV_DERIVADOS = {"ganancia", "ganancia_pct", "proximo_pago", "rendimiento_esperado", "desactualizado", "texto_tasa", "capitaliza_default"}
ACTIVO_DERIVADOS = {"cambio", "cambio_pct", "desactualizado"}
REC_DERIVADOS = {"mensual", "proximo_pago"}


def dominio_422(mensaje):
    return {"detail": [{"loc": ["body"], "msg": mensaje, "type": "domain_error"}]}


def guardadas(coleccion):
    with db.conexion() as conn:
        return [dict(r) for r in conn.execute(f"SELECT * FROM {coleccion} ORDER BY rowid")]


def rechazado(r, loc, msg, tabla=None, antes=None):
    assert r.status_code == 422, r.text
    error = r.json()["detail"][0]
    assert (error["loc"], error["msg"]) == (loc, msg), error
    if tabla is not None:
        assert guardadas(tabla) == antes


def post_rechazado(client, url, cuerpo, loc, msg, tabla):
    antes = guardadas(tabla)
    rechazado(client.post(url, json=cuerpo), loc, msg, tabla, antes)


def fila_guardada(coleccion, row_id):
    return next(f for f in guardadas(coleccion) if f["id"] == row_id)


def txs_guardadas():
    return guardadas("transacciones")


def saldo_pasivo(row_id):
    return fila_guardada("pasivos", row_id)["saldo_actual"]


def pagar(client, pasivo_id, **extra):
    body = {"modo": "abono", "nuevo_saldo": 900_000, "total_pagado": 100_000, "registrar_tx": False, **extra}
    return client.post(f"/api/pasivo/{pasivo_id}/pago", json=body)


def patrimonio(client):
    return client.get("/api/dashboard/resumen").json()["patrimonio"]


def envejecer(coleccion, row_id, fecha="2020-01-01"):
    with db.conexion() as conn:
        conn.execute(f"UPDATE {coleccion} SET valor_actualizado_en = ? WHERE id = ?", (fecha, row_id))
        conn.commit()


def crear_inv(client, **extra):
    body = {"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000, "tasa_ea": 10, **extra}
    return client.post("/api/inv", json=body).json()


def editable(pasivo):
    return {k: v for k, v in pasivo.items() if k in PasivoIn.model_fields}


def tx(client, **kw):
    body = {"fecha": HOY_ISO, "tipo": "gasto", "categoria": "Mercado", "descripcion": "x", "monto": 1000, **kw}
    r = client.post("/api/tx", json=body)
    assert r.status_code == 200, r.text
    return r.json()


def tx_directa(**kw):
    campos = {"fecha": HOY_ISO, "tipo": "gasto", "categoria": "Mercado", "descripcion": "x", "monto": 1000, "notas": "", **kw}
    with db.conexion() as conn:
        row_id = insert_tx(conn, **campos)
        conn.commit()
    return fila_guardada("transacciones", row_id)


def clave_proxima(client):
    return client.get("/api/proximas-operaciones").json()["items"][0]["clave"]


def sembrar(client):
    tx(client, tipo="ingreso", categoria="Salario", monto=4_000_000)
    tx(client, monto=900_000, categoria="Mercado")
    tx(client, monto=100_000, categoria="Transporte")
    pasivo = client.post("/api/pasivo", json={
        "nombre": "Credito", "monto_inicial": 1_000_000, "saldo_actual": 500_000, "tasa_ea": 24,
        "cuota_mensual": 100_000, "dia_cuota": (HOY + datetime.timedelta(days=3)).day,
    }).json()
    inv = client.post("/api/inv", json={
        "nombre": "CDT", "tipo": "fija", "monto_invertido": 1_000_000, "valor_actual": 1_100_000,
        "tasa_ea": 12, "pago": "mensual", "dia_pago": 15,
    }).json()
    var = client.post("/api/inv", json={
        "nombre": "Acciones", "tipo": "variable", "monto_invertido": 500_000, "valor_actual": 400_000,
    }).json()
    envejecer("inversiones", var["id"])
    activo = client.post("/api/activo", json={"nombre": "Casa", "valor_inicial": 3_000_000, "valor_actual": 3_500_000}).json()
    rec = client.post("/api/rec", json={
        "nombre": "Arriendo", "tipo": "gasto", "monto": 800_000, "frecuencia": "mensual", "fecha_inicio": "2026-01-05",
    }).json()
    return {"pasivo": pasivo, "inv": inv, "var": var, "activo": activo, "rec": rec}


def inv_resumen(client) -> dict:
    return {s["id"]: s["filas"] for s in client.get("/api/inv/resumen").json()["secciones"]}


def truncar(client):
    return client.post("/api/truncate", json={"clave": CLAVE_TEST})
