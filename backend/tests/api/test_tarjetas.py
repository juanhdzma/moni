import pytest

from backend.core.db import conexion
from .helpers_api import guardadas, saldo_pasivo


def _gasto(client, tarjeta_id, monto, **kw):
    body = {"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": monto}
    if tarjeta_id is not None:
        body["tarjeta_id"] = tarjeta_id
    body.update(kw)
    return client.post("/api/tx", json=body)


def test_gasto_con_tarjeta_sube_el_saldo(client, tarjeta):
    _gasto(client, tarjeta["id"], 500)
    assert saldo_pasivo(tarjeta["id"]) == 500


def test_editar_monto_reajusta_el_saldo(client, tarjeta):
    tx = _gasto(client, tarjeta["id"], 500).json()
    client.put(
        f"/api/tx/{tx['id']}",
        json={"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": 800, "tarjeta_id": tarjeta["id"]},
    )
    assert saldo_pasivo(tarjeta["id"]) == 800


def test_borrar_gasto_devuelve_el_saldo(client, tarjeta):
    tx = _gasto(client, tarjeta["id"], 500).json()
    client.delete(f"/api/tx/{tx['id']}")
    assert saldo_pasivo(tarjeta["id"]) == 0


def test_mover_gasto_entre_tarjetas(client, tarjeta):
    otra = client.post(
        "/api/pasivo",
        json={"nombre": "Amex", "monto_inicial": 0, "saldo_actual": 0, "clase_pasivo": "tarjeta"},
    ).json()
    tx = _gasto(client, tarjeta["id"], 500).json()
    client.put(
        f"/api/tx/{tx['id']}",
        json={"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": 500, "tarjeta_id": otra["id"]},
    )
    assert saldo_pasivo(tarjeta["id"]) == 0
    assert saldo_pasivo(otra["id"]) == 500


def test_cambiar_gasto_a_ingreso_libera_el_saldo(client, tarjeta):
    tx = _gasto(client, tarjeta["id"], 500).json()
    client.put(
        f"/api/tx/{tx['id']}",
        json={"fecha": "2026-07-01", "tipo": "ingreso", "categoria": "Sueldo", "monto": 500},
    )
    assert saldo_pasivo(tarjeta["id"]) == 0


def test_borrar_tarjeta_es_logico_y_no_toca_la_cartera(client, tarjeta):
    tx = _gasto(client, tarjeta["id"], 500).json()
    cartera = client.get("/api/cartera").json()["saldo"]
    assert client.delete(f"/api/pasivo/{tarjeta['id']}").status_code == 204
    assert [t["tarjeta_id"] for t in guardadas("transacciones")] == [tarjeta["id"]]
    assert client.get("/api/cartera").json()["saldo"] == cartera == 0
    assert guardadas("pasivos")[0]["eliminado"] == 1
    fila = client.get(f"/api/tx/{tx['id']}").json()
    assert (fila["metodo_pago"], fila["tarjeta_id"]) == ("Visa", tarjeta["id"])


def test_tx_huerfana_se_puede_editar_y_borrar(client, tarjeta):
    tx = _gasto(client, tarjeta["id"], 500).json()
    with conexion() as conn:
        conn.execute("DELETE FROM pasivos WHERE id = ?", (tarjeta["id"],))
        conn.commit()

    edit = client.put(
        f"/api/tx/{tx['id']}",
        json={"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": 600, "tarjeta_id": None},
    )
    assert edit.status_code == 200
    assert (edit.json()["monto"], edit.json()["tarjeta_id"]) == (600, None)
    assert client.delete(f"/api/tx/{tx['id']}").status_code == 204


def test_tarjeta_id_se_anula_si_no_es_gasto(client, tarjeta):
    base = {"fecha": "2026-05-01", "categoria": "Salario", "monto": 100, "tarjeta_id": tarjeta["id"]}
    ingreso = client.post("/api/tx", json={**base, "tipo": "ingreso"}).json()
    assert ingreso["tarjeta_id"] is None
    saldo = client.get(f"/api/pasivo/{tarjeta['id']}").json()["saldo_actual"]
    gasto = client.post("/api/tx", json={**base, "tipo": "gasto"}).json()
    assert gasto["tarjeta_id"] == tarjeta["id"]
    editado = client.put(f"/api/tx/{gasto['id']}", json={**base, "tipo": "ingreso"}).json()
    assert editado["tarjeta_id"] is None
    assert client.get(f"/api/pasivo/{tarjeta['id']}").json()["saldo_actual"] == saldo


def test_gasto_fraccionario_en_tarjeta_aplicar_y_deshacer_es_inverso(client):
    tarjeta = client.post(
        "/api/pasivo", json={"nombre": "Visa", "saldo_actual": 101, "clase_pasivo": "tarjeta", "cupo": 1_000_000}
    ).json()
    tx = _gasto(client, tarjeta["id"], 10.5).json()
    assert tx["monto"] == 11
    assert saldo_pasivo(tarjeta["id"]) == 112
    client.delete(f"/api/tx/{tx['id']}")
    assert saldo_pasivo(tarjeta["id"]) == 101


def test_no_se_cambia_el_tipo_de_un_pasivo_con_movimientos_ligados(client, tarjeta):
    _gasto(client, tarjeta["id"], 500)
    cuerpo = {"nombre": "Visa", "saldo_actual": 500, "monto_inicial": 500, "clase_pasivo": "prestamo"}
    r = client.put(f"/api/pasivo/{tarjeta['id']}", json=cuerpo)
    assert r.status_code == 400 and "movimientos ligados" in r.json()["detail"]
    assert client.get(f"/api/pasivo/{tarjeta['id']}").json()["clase_pasivo"] == "tarjeta"


def test_editar_una_tarjeta_con_gastos_ligados_guarda_nombre_y_cupo(client, tarjeta):
    _gasto(client, tarjeta["id"], 500)
    cuerpo = {"nombre": "Visa Oro", "saldo_actual": 500, "clase_pasivo": "tarjeta", "cupo": 2_000_000}
    r = client.put(f"/api/pasivo/{tarjeta['id']}", json=cuerpo)
    assert r.status_code == 200, r.text
    assert (r.json()["nombre"], r.json()["cupo"], r.json()["saldo_actual"]) == ("Visa Oro", 2_000_000, 500)


def test_se_cambia_el_tipo_de_un_pasivo_sin_movimientos(client, tarjeta):
    cuerpo = {"nombre": "Visa", "saldo_actual": 500, "monto_inicial": 500, "clase_pasivo": "prestamo"}
    r = client.put(f"/api/pasivo/{tarjeta['id']}", json=cuerpo)
    assert (r.status_code, r.json()["clase_pasivo"]) == (200, "prestamo")


def test_gasto_con_tarjeta_inexistente_es_400(client):
    r = _gasto(client, 999, 500)
    assert r.status_code == 400 and r.json()["detail"] == "La tarjeta indicada no existe"
    assert guardadas("transacciones") == []


def test_gasto_con_pasivo_que_no_es_tarjeta_es_400(client, prestamo):
    assert _gasto(client, prestamo["id"], 500).status_code == 400


def test_editar_hacia_tarjeta_inexistente_es_400_y_no_toca_el_saldo(client, tarjeta):
    tx = _gasto(client, tarjeta["id"], 500).json()
    cuerpo = {"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": 500, "tarjeta_id": 999}
    assert client.put(f"/api/tx/{tx['id']}", json=cuerpo).status_code == 400
    assert saldo_pasivo(tarjeta["id"]) == 500


def test_borrar_tx_con_tarjeta_huerfana_sigue_funcionando(client, tarjeta):
    tx = _gasto(client, tarjeta["id"], 500).json()
    with conexion() as conn:
        conn.execute("DELETE FROM pasivos WHERE id = ?", (tarjeta["id"],))
        conn.commit()
    assert client.delete(f"/api/tx/{tx['id']}").status_code == 204


@pytest.mark.parametrize("monto", [1, 2, 1000])
def test_gasto_de_pocos_pesos_crea_edita_y_borra_el_efecto_en_la_tarjeta(client, tarjeta, monto):
    tx = _gasto(client, tarjeta["id"], monto).json()
    assert saldo_pasivo(tarjeta["id"]) == monto
    r = client.put(
        f"/api/tx/{tx['id']}",
        json={"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": monto + 1, "tarjeta_id": tarjeta["id"]},
    )
    assert r.status_code == 200
    assert saldo_pasivo(tarjeta["id"]) == monto + 1
    assert client.delete(f"/api/tx/{tx['id']}").status_code == 204
    assert saldo_pasivo(tarjeta["id"]) == 0
