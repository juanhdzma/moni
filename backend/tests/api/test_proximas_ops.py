import datetime

import pytest

from backend.core import db
from backend.core.ops_ocultas import podar_ocultas

from .helpers_api import HOY, HOY_ISO, guardadas, post_rechazado, sembrar


def test_proximas_operaciones_forma_y_no_poda(client):
    s = sembrar(client)
    r = client.get("/api/proximas-operaciones").json()
    assert set(r) == {"items", "extra", "texto_ver_todas", "texto_ver_menos", "frase", "texto_vacio"}
    pasivo = next(i for i in r["items"] if i["tipo"] == "pasivo")
    assert set(pasivo) == {
        "clave", "tipo", "fuente_id", "fecha", "dia", "mes_corto", "etiqueta", "sub", "monto", "sin_monto", "monto_tono", "monto_signo", "texto_dias", "vencida", "aria_omitir", "aria_registrar",
    }
    fecha = (HOY + datetime.timedelta(days=3)).isoformat()
    assert pasivo["clave"] == f"pasivo:{s['pasivo']['id']}:{fecha}"
    assert (pasivo["monto"], pasivo["sin_monto"], pasivo["texto_dias"], pasivo["vencida"], pasivo["sub"]) == (-100_000, False, "en 3d", False, "Cuota pasivo")
    assert (pasivo["monto_tono"], pasivo["monto_signo"]) == ("negativo", "−")

    assert client.post("/api/ops-ocultas", json={"clave": pasivo["clave"]}).status_code == 201
    r2 = client.get("/api/proximas-operaciones").json()
    assert pasivo["clave"] not in [i["clave"] for i in r2["items"]]
    claves = [i["clave"] for i in client.get("/api/ops-ocultas").json()["items"]]
    assert claves == [pasivo["clave"]]


def test_ops_ocultas_crud(client):
    s = sembrar(client)
    fecha = (HOY + datetime.timedelta(days=3)).isoformat()
    clave = f"pasivo:{s['pasivo']['id']}:{fecha}"
    assert client.get("/api/ops-ocultas").json() == {"items": [], "texto_vacio": "Ninguna operación oculta."}
    r = client.post("/api/ops-ocultas", json={"clave": clave})
    assert r.status_code == 201 and r.json() == {"clave": clave}
    assert client.post("/api/ops-ocultas", json={"clave": clave}).status_code == 201
    items = client.get("/api/ops-ocultas").json()["items"]
    assert items == [{"clave": clave, "texto": "Cuota · Credito · 18 jul. 2026"}]
    huerfana = "inversion:999:2026-11-25"
    with db.conexion() as conn:
        conn.execute("INSERT INTO ops_ocultas (clave, tipo, fuente_id, fecha, creada_en) VALUES (?, 'inversion', 999, '2026-11-25', 'x')", (huerfana,))
        conn.commit()
    assert {i["clave"]: i["texto"] for i in client.get("/api/ops-ocultas").json()["items"]}[huerfana] == "Rendimiento · ya no existe · 25 nov. 2026"
    assert client.delete("/api/ops-ocultas", params={"clave": clave}).status_code == 204
    assert client.delete("/api/ops-ocultas", params={"clave": huerfana}).status_code == 204
    borrado = client.delete("/api/ops-ocultas", params={"clave": clave})
    assert (borrado.status_code, borrado.json()) == (404, {"detail": "Operación oculta no encontrada"})
    assert client.delete("/api/ops-ocultas").status_code == 204
    assert client.get("/api/ops-ocultas").json() == {"items": [], "texto_vacio": "Ninguna operación oculta."}


def test_ops_ocultas_rechaza_claves_bien_formadas_que_no_son_candidatas(client):
    s = sembrar(client)
    ajena = f"pasivo:{s['pasivo']['id']}:2020-01-01"
    for clave in ("pasivo:999:2026-11-25", ajena):
        r = client.post("/api/ops-ocultas", json={"clave": clave})
        assert (r.status_code, r.json()) == (404, {"detail": "Esa operación no está entre tus próximas operaciones"})
    assert client.get("/api/ops-ocultas").json()["items"] == []


@pytest.mark.parametrize("clave", ["", "x:1:2026-01-01", "pasivo:a:2026-01-01", "pasivo:1:2026-13-45", "pasivo:1:2026-1-1"])
def test_ops_ocultas_rechaza_claves_invalidas(client, clave):
    post_rechazado(client, "/api/ops-ocultas", {"clave": clave}, ["body", "clave"], "Clave: Operación inválida", "ops_ocultas")


def test_op_clave_se_oculta_atomicamente_en_tx_pago_y_rendimiento(client, prestamo):
    clave_tx = "recurrente:1:2026-01-01"
    assert client.post("/api/tx", json={"fecha": HOY_ISO, "tipo": "gasto", "categoria": "Otros", "monto": 1, "op_clave": clave_tx}).status_code == 200
    clave_pago = f"pasivo:{prestamo['id']}:2026-01-01"
    body = {"modo": "abono", "nuevo_saldo": 900_000, "total_pagado": 100_000, "fecha": HOY_ISO, "op_clave": clave_pago}
    assert client.post(f"/api/pasivo/{prestamo['id']}/pago", json=body).status_code == 200
    inv = client.post("/api/inv", json={"nombre": "C", "tipo": "fija", "monto_invertido": 10, "valor_actual": 10, "tasa_ea": 10}).json()
    clave_rend = f"inversion:{inv['id']}:2026-01-01"
    assert client.post(f"/api/inv/{inv['id']}/rendimiento", json={"monto": 5, "fecha": HOY_ISO, "op_clave": clave_rend}).status_code == 200
    claves = {i["clave"] for i in client.get("/api/ops-ocultas").json()["items"]}
    assert claves == {clave_tx, clave_pago, clave_rend}


def test_op_clave_no_oculta_si_la_mutacion_falla(client, prestamo):
    body = {"modo": "abono", "nuevo_saldo": 2_000_000, "total_pagado": 1, "fecha": HOY_ISO, "op_clave": "pasivo:1:2026-01-01"}
    assert client.post(f"/api/pasivo/{prestamo['id']}/pago", json=body).status_code == 400
    post_rechazado(client, "/api/tx", {"fecha": HOY_ISO, "tipo": "gasto", "categoria": "Otros", "monto": 1, "op_clave": "mala"}, ["body", "op_clave"], "Operación pendiente: Operación inválida", "transacciones")
    assert client.get("/api/ops-ocultas").json() == {"items": [], "texto_vacio": "Ninguna operación oculta."}


def test_la_poda_borra_las_obsoletas_y_conserva_las_vigentes(client):
    vigente = "recurrente:1:2030-01-01"
    conn = db.get_conn()
    conn.execute("INSERT INTO ops_ocultas (clave, tipo, fuente_id, fecha, creada_en) VALUES (?, 'recurrente', 1, '2030-01-01', 'x')", (vigente,))
    conn.execute("INSERT INTO ops_ocultas (clave, tipo, fuente_id, fecha, creada_en) VALUES ('pasivo:99:2030-01-01', 'pasivo', 99, '2030-01-01', 'x')")
    conn.execute("INSERT INTO recurrentes (nombre, tipo, monto, frecuencia, activo, fecha_inicio) VALUES ('r', 'gasto', 1, 'mensual', 1, '2030-01-01')")
    conn.commit()
    podar_ocultas(conn, datetime.date(2029, 12, 30))
    claves = [r["clave"] for r in conn.execute("SELECT clave FROM ops_ocultas")]
    conn.close()
    assert claves == [vigente]


def test_poda_sin_operaciones_proximas_borra_todo(client):
    conn = db.get_conn()
    conn.execute("INSERT INTO ops_ocultas (clave, tipo, fuente_id, fecha, creada_en) VALUES ('pasivo:99:2030-01-01', 'pasivo', 99, '2030-01-01', 'x')")
    podar_ocultas(conn, datetime.date(2029, 12, 30))
    n = conn.execute("SELECT COUNT(*) FROM ops_ocultas").fetchone()[0]
    conn.close()
    assert n == 0


def test_ocultar_op_guarda_creada_en_como_utc_con_segundos(client, reloj):
    s = sembrar(client)
    clave = f"pasivo:{s['pasivo']['id']}:{(HOY + datetime.timedelta(days=3)).isoformat()}"
    assert client.post("/api/ops-ocultas", json={"clave": clave}).status_code == 201
    with db.conexion() as conn:
        creada_en = conn.execute("SELECT creada_en FROM ops_ocultas WHERE clave = ?", (clave,)).fetchone()["creada_en"]
    assert creada_en == "2026-01-01T12:00:00"


def test_ocultar_dos_veces_la_misma_operacion_no_cambia_su_lugar_ni_duplica(client, reloj):
    sembrar(client)
    claves = sorted(i["clave"] for i in client.get("/api/proximas-operaciones").json()["items"])
    a, b = claves[0], claves[1]
    for clave in (a, b, a):
        client.post("/api/ops-ocultas", json={"clave": clave})
        reloj.avanzar(hours=1)
    assert [r["clave"] for r in guardadas("ops_ocultas")] == [a, b]
    assert [i["clave"] for i in client.get("/api/ops-ocultas").json()["items"]] == [a, b]
