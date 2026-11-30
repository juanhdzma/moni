from .helpers_api import dominio_422, editable, fila_guardada, tx


def _leer(client, pasivo_id):
    return client.get(f"/api/pasivo/{pasivo_id}").json()


def _con_saldo_a_favor(client, tarjeta):
    gasto = tx(client, monto=100, tarjeta_id=tarjeta["id"])
    client.post(f"/api/pasivo/{tarjeta['id']}/pago", json={"modo": "liquidar", "nuevo_saldo": 0, "total_pagado": 100})
    assert client.delete(f"/api/tx/{gasto['id']}").status_code == 204
    return _leer(client, tarjeta["id"])


def test_la_tarjeta_con_saldo_a_favor_se_puede_editar_y_se_pinta(client, tarjeta):
    d = _con_saldo_a_favor(client, tarjeta)
    assert (d["saldo_actual"], d["uso_pct"]) == (-100, 0)
    f = d["frases"]
    assert f["disponible_texto"] == "$1.000.100"
    assert (f["saldo_texto"], f["saldo_nota"], f["saldo_tono"]) == ("$100", "Saldo a favor", "positivo")
    assert d["pago"]["liquidar"]["monto"] == 0 and d["pago"]["cuota"]["monto"] is None
    r = client.put(f"/api/pasivo/{d['id']}", json={**editable(tarjeta), "saldo_actual": -100, "nombre": "Otra"})
    assert r.status_code == 200 and r.json()["saldo_actual"] == -100
    r = client.post("/api/pasivo", json={"nombre": "Nueva", "clase_pasivo": "tarjeta", "saldo_actual": -50.4})
    assert r.status_code == 200 and r.json()["saldo_actual"] == -50


def test_el_saldo_a_favor_suma_al_patrimonio(client, tarjeta):
    _con_saldo_a_favor(client, tarjeta)
    resumen = client.get("/api/pasivos/resumen").json()
    assert (resumen["total"], resumen["texto_cero"]) == (-100, "Tienes $100 a favor")
    dash = client.get("/api/dashboard/resumen").json()
    assert dash["patrimonio"] == fila_cartera(client) + 100
    parte = next(p for p in dash["partes"] if p["id"] == "pasivos")
    assert (parte["valor_firmado"], parte["valor_signo"], parte["tono"]) == (100, "+", "cartera")
    assert parte["detalle"] == "Saldo a favor · 1 pasivo"
    paso = next(p for p in client.get("/api/intro").json()["pasos"] if p["id"] == "pasivos")
    assert paso["items"][0]["valor"] == "$100 a favor"


def fila_cartera(client):
    return client.get("/api/cartera").json()["saldo"]


def test_un_pago_o_adelanto_de_tarjeta_pueden_quedar_a_favor(client, tarjeta):
    url = f"/api/pasivo/{tarjeta['id']}"
    cuerpo = {"total_pagado": 200, "nuevo_saldo": -200}
    assert client.post(f"{url}/pago/preview", json=cuerpo).json() == {"capital": 200, "intereses": 0}
    assert client.post(f"{url}/pago", json={"modo": "abono", **cuerpo}).json()["saldo_actual"] == -200
    r = client.post(f"{url}/adelanto", json={"monto": 50, "nuevo_saldo": -150})
    assert r.status_code == 200 and fila_guardada("pasivos", tarjeta["id"])["saldo_actual"] == -150


def test_un_prestamo_no_admite_saldo_negativo(client, prestamo):
    url = f"/api/pasivo/{prestamo['id']}"
    msg = "El saldo de un préstamo no puede ser negativo"
    r = client.post("/api/pasivo", json={"nombre": "P", "saldo_actual": -1})
    assert (r.status_code, r.json()) == (422, dominio_422(msg))
    r = client.put(url, json={**editable(prestamo), "saldo_actual": -1})
    assert (r.status_code, r.json()) == (422, dominio_422(msg))
    r = client.post(f"{url}/pago", json={"modo": "abono", "nuevo_saldo": -1, "total_pagado": 2_000_000})
    assert (r.status_code, r.json()) == (422, dominio_422(msg))
    assert _leer(client, prestamo["id"])["saldo_actual"] == 1_000_000
