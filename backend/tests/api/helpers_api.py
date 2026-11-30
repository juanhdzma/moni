import datetime
import re

from backend.main import app
from backend.schemas.pasivo import PasivoIn

HOY = datetime.date(2026, 7, 15)
AHORA = datetime.datetime(2026, 7, 15, 10, 30, tzinfo=datetime.timezone(datetime.timedelta(hours=-5)))
HOY_ISO = HOY.isoformat()
MES = HOY_ISO[:7]

TX_KEYS = {"id", "fecha", "tipo", "categoria", "descripcion", "monto", "notas", "tarjeta_id"}
TX_DERIVADOS = {"monto_firmado", "monto_signo", "tarjeta_nombre", "metodo_pago", "editable", "tono", "icono_url"}
PASIVO_DERIVADOS = {
    "progreso_pct", "capital_pagado", "nivel_progreso",
    "disponible", "uso_pct", "modos_disponibles", "icono_url", "tono_progreso", "tono_uso",
}
INV_DERIVADOS = {"ganancia", "ganancia_pct", "proximo_pago", "rendimiento_esperado", "desactualizado", "texto_tasa", "capitaliza_default"}
ACTIVO_DERIVADOS = {"cambio", "cambio_pct", "desactualizado"}
REC_DERIVADOS = {"frecuencia_label", "mensual", "proximo_pago"}


def rutas_api():
    for path, metodos in app.openapi()["paths"].items():
        if path.startswith("/api"):
            for metodo in metodos:
                if metodo in {"get", "post", "put", "delete", "patch"}:
                    yield metodo.upper(), re.sub(r"\{[^}]+\}", "1", path)


def fila_guardada(client, coleccion, row_id):
    return next(f for f in client.get("/api/backup").json()[coleccion] if f["id"] == row_id)


def txs_guardadas(client):
    return client.get("/api/backup").json()["transacciones"]


def editable(pasivo):
    return {k: v for k, v in pasivo.items() if k in PasivoIn.model_fields}


def tx(client, **kw):
    body = {"fecha": HOY_ISO, "tipo": "gasto", "categoria": "Comida", "descripcion": "x", "monto": 1000, **kw}
    r = client.post("/api/tx", json=body)
    assert r.status_code == 200, r.text
    return r.json()


def sembrar(client):
    tx(client, tipo="ingreso", categoria="Salario", monto=4_000_000)
    tx(client, monto=900_000, categoria="Comida")
    tx(client, monto=100_000, categoria="Transporte")
    pasivo = client.post("/api/pasivo", json={
        "nombre": "Credito", "monto_inicial": 1_000_000, "saldo_actual": 500_000, "tasa_ea": 24,
        "cuota_mensual": 100_000, "proxima_cuota": (HOY + datetime.timedelta(days=3)).isoformat(),
    }).json()
    inv = client.post("/api/inv", json={
        "nombre": "CDT", "tipo": "fija", "monto_invertido": 1_000_000, "valor_actual": 1_100_000,
        "tasa_ea": 12, "pago": "mensual", "dia_pago": 15,
    }).json()
    var = client.post("/api/inv", json={
        "nombre": "Acciones", "tipo": "variable", "monto_invertido": 500_000, "valor_actual": 400_000,
        "valor_actualizado_en": "2020-01-01",
    }).json()
    activo = client.post("/api/activo", json={"nombre": "Casa", "valor_inicial": 3_000_000, "valor_actual": 3_500_000}).json()
    rec = client.post("/api/rec", json={
        "nombre": "Arriendo", "tipo": "gasto", "monto": 800_000, "frecuencia": "mensual", "fecha_inicio": "2026-01-05",
    }).json()
    return {"pasivo": pasivo, "inv": inv, "var": var, "activo": activo, "rec": rec}
