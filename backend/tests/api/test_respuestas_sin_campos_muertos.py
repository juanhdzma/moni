from .helpers_api import guardadas, sembrar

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
    assert client.post("/api/ops-ocultas", json={"clave": "pasivo:1:2026-01-01"}).status_code == 201
    assert set(client.get("/api/ops-ocultas").json()["items"][0]) == {"clave", "texto"}
    listado = client.get("/api/tx").json()
    assert not {"monto", "notas", "tarjeta_id"} & set(listado["items"][0])
    assert set(listado["filtros"]) == {"mes", "cat"}
