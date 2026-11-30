def crear(client, **extra):
    body = {"nombre": "CDT", "tipo": "fija", "monto_invertido": 1000, **extra}
    return client.post("/api/inv", json=body).json()


def fila_inv(client, inv_id):
    return next(i for i in client.get("/api/backup").json()["inversiones"] if i["id"] == inv_id)
