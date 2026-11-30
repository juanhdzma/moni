from .helpers_api import fila_guardada


def crear(client, **extra):
    body = {"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000, "tasa_ea": 10, **extra}
    return client.post("/api/inv", json=body).json()


def fila_inv(inv_id):
    return fila_guardada("inversiones", inv_id)
