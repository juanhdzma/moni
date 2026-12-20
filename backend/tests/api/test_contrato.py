import json
import subprocess
import sys

import pytest
from fastapi.testclient import TestClient

from backend.api import bootstrap
from backend.main import app
from backend.seguridad.middleware import CSP

from .helpers_api import HOY_ISO, clave_proxima, guardadas, sembrar, tx


def _hidden(client):
    return [i["clave"] for i in client.get("/api/ops-ocultas").json()["items"]]


@pytest.mark.parametrize("metodo", ["post", "put"])
def test_pasivo_acepta_tasa_mv_y_guarda_ea_redondeada(client, metodo):
    cuerpo = {"nombre": "D", "saldo_actual": 1000, "monto_inicial": 1000, "tasa_ea": 2, "tasa_tipo": "mv"}
    if metodo == "post":
        r = client.post("/api/pasivo", json=cuerpo)
    else:
        base = client.post("/api/pasivo", json={"nombre": "D", "saldo_actual": 1000}).json()
        r = client.put(f"/api/pasivo/{base['id']}", json=cuerpo)
    assert r.status_code == 200, r.text
    assert r.json()["tasa_ea"] == 26.82
    assert "tasa_tipo" not in r.json()


def test_fecha_opcional_en_rendimiento_aporte_y_retiro(client):
    inv = client.post("/api/inv", json={"nombre": "I", "tipo": "variable", "monto_invertido": 1000, "valor_actual": 1000}).json()
    for accion, cuerpo in [
        ("rendimiento", {"monto": 10}),
        ("aporte", {"monto": 10}),
        ("retiro", {"tipo": "parcial", "monto": 10, "saldo_queda": 500}),
    ]:
        assert client.post(f"/api/inv/{inv['id']}/{accion}", json=cuerpo).status_code == 200, accion
    fechas = [t["fecha"] for t in guardadas("transacciones")]
    assert fechas == ["2026-07-15"] * 3


def _acciones(client):
    inv = client.post("/api/inv", json={"nombre": "I", "tipo": "variable", "monto_invertido": 1000, "valor_actual": 1000}).json()
    activo = client.post("/api/activo", json={"nombre": "A", "valor_inicial": 100, "valor_actual": 100}).json()
    pasivo = client.post("/api/pasivo", json={"nombre": "D", "saldo_actual": 1000, "monto_inicial": 1000}).json()
    tarjeta = client.post("/api/pasivo", json={"nombre": "T", "clase_pasivo": "tarjeta", "cupo": 1000}).json()
    return [
        (f"/api/pasivo/{pasivo['id']}/pago", {"modo": "abono", "nuevo_saldo": 900, "total_pagado": 100, "fecha": HOY_ISO}, True),
        (f"/api/pasivo/{tarjeta['id']}/adelanto", {"monto": 10, "nuevo_saldo": 10, "fecha": HOY_ISO}, False),
        (f"/api/inv/{inv['id']}/rendimiento", {"monto": 10}, True),
        (f"/api/inv/{inv['id']}/aporte", {"monto": 10}, False),
        (f"/api/inv/{inv['id']}/retiro", {"tipo": "parcial", "monto": 10, "saldo_queda": 500}, False),
        (f"/api/inv/{inv['id']}/valor", {"nuevo_valor": 900}, False),
        (f"/api/activo/{activo['id']}/valor", {"nuevo_valor": 90}, False),
        (f"/api/activo/{activo['id']}/venta", {"precio": 90}, False),
    ]


def test_op_clave_solo_se_acepta_donde_se_consume(client):
    for n, (url, cuerpo, consume) in enumerate(_acciones(client)):
        clave = f"pasivo:{n}:2026-01-01"
        r = client.post(url, json={**cuerpo, "op_clave": clave})
        assert r.status_code == (200 if consume else 422), (url, r.text)
        assert (clave in _hidden(client)) == consume, url


CUERPOS = [
    ("post", "/api/tx", {"tipo": "gasto", "categoria": "Transporte", "monto": 10}),
    ("post", "/api/pasivo", {"nombre": "D", "saldo_actual": 10}),
    ("post", "/api/inv", {"nombre": "I", "tipo": "variable", "monto_invertido": 10}),
    ("post", "/api/rec", {"nombre": "R", "tipo": "gasto", "monto": 10, "frecuencia": "mensual"}),
    ("post", "/api/activo", {"nombre": "A", "valor_inicial": 10}),
    ("post", "/api/categorias", {"tipo": "gasto", "nombre": "Viajes"}),
]


@pytest.mark.parametrize("metodo,url,cuerpo", CUERPOS)
def test_un_campo_desconocido_da_422_en_espanol(client, metodo, url, cuerpo):
    ok = getattr(client, metodo)(url, json=cuerpo)
    assert ok.status_code in (200, 201), ok.text
    r = getattr(client, metodo)(url, json={**cuerpo, "monto_firmado": 1})
    assert r.status_code == 422
    assert [e["msg"] for e in r.json()["detail"]] == ["Campo no permitido"]


def test_put_de_tx_rechaza_la_fila_con_derivados(client):
    fila = tx(client)
    assert client.put(f"/api/tx/{fila['id']}", json=fila).status_code == 422


@pytest.mark.parametrize("metodo,ruta", [("put", "/api/tx/abc"), ("post", "/api/pasivo/abc/pago"), ("post", "/api/rec/abc/pausar")])
def test_los_ids_no_numericos_no_matchean_la_ruta(client, metodo, ruta):
    assert getattr(client, metodo)(ruta, json={}).status_code in (404, 405)


NO_LEIDOS_PASIVO = {"es_tarjeta", "activa", "vigente"}


def test_pasivo_sale_sin_es_tarjeta_activa_ni_vigente(client):
    s = sembrar(client)
    filas = [client.get(f"/api/pasivo/{s['pasivo']['id']}").json(), *client.get("/api/pasivos/resumen").json()["creditos"]]
    assert all(not NO_LEIDOS_PASIVO & set(f) for f in filas)
    assert "es_tarjeta" not in client.post("/api/pasivo", json={"nombre": "P", "saldo_actual": 5}).json()


def test_inversion_y_activo_salen_sin_valor_actualizado_en(client):
    s = sembrar(client)
    inv_id, activo_id = s["inv"]["id"], s["activo"]["id"]
    filas = [
        client.get(f"/api/inv/{inv_id}").json(),
        client.get(f"/api/activo/{activo_id}").json(),
        client.post(f"/api/inv/{inv_id}/valor", json={"nuevo_valor": 5}).json(),
        client.post(f"/api/activo/{activo_id}/valor", json={"nuevo_valor": 5}).json(),
        *client.get("/api/inv/resumen").json()["fijas"],
        *client.get("/api/activos/resumen").json()["items"],
    ]
    assert all("valor_actualizado_en" not in f for f in filas)
    assert "valor_actualizado_en" in guardadas("inversiones")[0]


def test_proximas_no_trae_hoy(client):
    assert "hoy" not in client.get("/api/proximas-operaciones").json()


def test_las_frases_solo_traen_partes(client):
    frase = client.get("/api/dashboard/este-mes").json()["frase"]
    assert set(frase) == {"partes"}


def test_meta_trae_columnas_tipadas_y_los_limites_completos(client):
    meta = client.get("/api/meta").json()
    assert "categoria_largo_max" not in meta and meta["limites"]["categoria"] == 25
    assert [c["col"] for c in meta["columnas_transaccion"] if not c["ordenable"]] == ["metodo_pago"]


def test_las_sesiones_las_ocultas_y_la_lista_de_tx_no_traen_campos_sin_lector(client):
    sembrar(client)
    (sesion,) = client.get("/api/auth/sesiones").json()
    assert not {"ip", "user_agent", "metodo", "ultimo_uso_texto"} & set(sesion)
    assert client.post("/api/ops-ocultas", json={"clave": clave_proxima(client)}).status_code == 201
    assert set(client.get("/api/ops-ocultas").json()["items"][0]) == {"clave", "texto"}
    listado = client.get("/api/tx").json()
    assert not {"monto", "notas", "tarjeta_id"} & set(listado["items"][0])
    assert set(listado["filtros"]) == {"mes", "cat"}


METODOS = {"get", "post", "put", "delete"}


def _respuestas_exitosas():
    for path, metodos in app.openapi()["paths"].items():
        if not path.startswith("/api"):
            continue
        for metodo, operacion in metodos.items():
            if metodo not in METODOS:
                continue
            exito = [(codigo, r) for codigo, r in operacion["responses"].items() if codigo.startswith("2")]
            yield metodo.upper(), path, exito


@pytest.mark.parametrize("metodo,path,exito", sorted(_respuestas_exitosas(), key=lambda x: x[:2]))
def test_ruta_declara_respuesta_modelada(metodo, path, exito):
    assert exito, f"{metodo} {path} no declara respuesta 2xx"
    for codigo, respuesta in exito:
        if codigo == "204":
            assert "content" not in respuesta
            continue
        esquema = respuesta["content"]["application/json"]["schema"]
        assert esquema != {}, f"{metodo} {path} responde sin modelo"


def test_python_m_backend_scripts_openapi_imprime_el_spec():
    salida = subprocess.run(
        [sys.executable, "-m", "backend.scripts.openapi"], capture_output=True, text=True, check=True
    ).stdout
    assert json.loads(salida)["paths"].keys() == app.openapi()["paths"].keys()


def test_un_error_inesperado_responde_500_con_detail(client, monkeypatch, caplog):
    def fallar():
        raise RuntimeError("boom")

    monkeypatch.setattr(bootstrap, "hoy_bogota", fallar)
    suelto = TestClient(app, raise_server_exceptions=False, cookies=client.cookies)
    r = suelto.get("/api/bootstrap")
    assert (r.status_code, r.json()) == (500, {"detail": "Error interno del servidor"})
    assert r.headers["content-security-policy"] == CSP
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    assert r.headers["cache-control"] == "no-store"
    (registro,) = [x for x in caplog.records if x.name == "moni" and x.levelname == "ERROR"]
    assert registro.getMessage() == "error no manejado method=GET path='/api/bootstrap'"
    assert registro.exc_info[0] is RuntimeError
