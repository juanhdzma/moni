from backend.core import db

from .helpers_api import HOY, fila_guardada, tx, txs_guardadas


def _borrado(client, prestamo):
    client.put(f"/api/pasivo/{prestamo['id']}", json={"nombre": "Credito", "dia_cuota": HOY.day})
    assert client.delete(f"/api/pasivo/{prestamo['id']}").status_code == 204
    return prestamo["id"]


def test_un_pasivo_borrado_no_aparece_en_ninguna_vista(client, prestamo):
    id_ = _borrado(client, prestamo)
    resumen = client.get("/api/pasivos/resumen").json()
    assert (resumen["total"], resumen["creditos"], resumen["terminadas"]) == (0, [], [])
    assert resumen["texto_vacio"] is not None
    assert client.get("/api/dashboard/resumen").json()["patrimonio"] == 0
    assert client.get("/api/proximas-operaciones").json()["items"] == []
    assert client.get("/api/intro").json()["pasos"][1]["items"] == []
    assert client.get("/api/bootstrap").json()["mostrar_intro"] is True
    assert fila_guardada("pasivos", id_)["eliminado"] == 1


def test_un_pasivo_borrado_no_admite_acciones(client, prestamo):
    id_ = _borrado(client, prestamo)
    assert client.get(f"/api/pasivo/{id_}").status_code == 404
    assert client.delete(f"/api/pasivo/{id_}").status_code == 404
    assert client.put(f"/api/pasivo/{id_}", json={"nombre": "X"}).status_code == 404
    pago = {"modo": "abono", "nuevo_saldo": 0, "total_pagado": 1}
    assert client.post(f"/api/pasivo/{id_}/pago", json=pago).status_code == 404
    with db.conexion() as conn:
        conn.execute(
            "INSERT INTO ops_ocultas (clave, tipo, fuente_id, fecha, creada_en) VALUES (?, 'pasivo', ?, '2026-07-15', 'x')",
            (f"pasivo:{id_}:2026-07-15", id_),
        )
        conn.commit()
    assert "ya no existe" in client.get("/api/ops-ocultas").json()["items"][0]["texto"]


def test_una_tx_de_tarjeta_borrada_se_edita_y_se_borra_sin_error(client, tarjeta):
    fila = tx(client, tarjeta_id=tarjeta["id"])
    otra = tx(client)
    client.delete(f"/api/pasivo/{tarjeta['id']}")
    cuerpo = {"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": 700, "tarjeta_id": tarjeta["id"]}
    r = client.put(f"/api/tx/{fila['id']}", json=cuerpo)
    assert r.status_code == 200 and r.json()["tarjeta_id"] == tarjeta["id"]
    assert client.get("/api/cartera").json()["saldo"] == -1000
    for ruta, metodo in (("/api/tx", client.post), (f"/api/tx/{otra['id']}", client.put)):
        r = metodo(ruta, json=cuerpo)
        assert (r.status_code, r.json()) == (400, {"detail": "La tarjeta indicada no existe"})
    assert client.delete(f"/api/tx/{fila['id']}").status_code == 204
    assert [t["id"] for t in txs_guardadas()] == [otra["id"]]
