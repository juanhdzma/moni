from backend.core.reloj import hoy_bogota

REC = {"nombre": "Netflix", "tipo": "gasto", "monto": 30_000, "frecuencia": "mensual", "fecha_inicio": "2026-08-20"}


def _crear(client, **extra):
    r = client.post("/api/rec", json={**REC, **extra})
    assert r.status_code == 200, r.text
    return r.json()


def test_pausar_fija_el_estado_y_es_idempotente(client):
    rec = _crear(client)
    assert rec["activo"] is True
    url = f"/api/rec/{rec['id']}/pausar"
    for _ in range(2):
        assert client.post(url, json={"activo": False}).json() == {"id": rec["id"], "activo": False}
    assert client.post(url, json={"activo": True}).json()["activo"] is True


def test_pausar_exige_activo_y_rechaza_extras(client):
    url = f"/api/rec/{_crear(client)['id']}/pausar"
    assert client.post(url, json={}).status_code == 422
    assert client.post(url, json={"activo": False, "otro": 1}).status_code == 422


def test_pausar_inexistente_da_404(client):
    assert client.post("/api/rec/999/pausar", json={"activo": False}).status_code == 404


def test_editar_sin_activo_conserva_el_estado(client):
    rec = _crear(client, activo=False)
    r = client.put(f"/api/rec/{rec['id']}", json={**REC, "monto": 40_000})
    assert r.json()["activo"] is False and r.json()["monto"] == 40_000


def test_editar_con_activo_explicito_lo_aplica(client):
    rec = _crear(client, activo=False)
    r = client.put(f"/api/rec/{rec['id']}", json={**REC, "activo": True})
    assert r.json()["activo"] is True


def test_resumen_y_detalle_exponen_categoria_sugerida(client):
    cats = client.get("/api/bootstrap").json()["categorias"]
    conocida = cats["ingreso"][-1]["nombre"]
    propia = _crear(client, nombre=conocida, tipo="ingreso")
    _crear(client, nombre="Inventado")
    resumen = client.get("/api/rec/resumen").json()
    assert "frecuencias" not in resumen
    assert client.get(f"/api/rec/{propia['id']}").json()["categoria_sugerida"] == conocida
    assert resumen["ingresos"][0]["categoria_sugerida"] == conocida
    assert resumen["gastos"][0]["categoria_sugerida"] == "Mercado"


def test_validacion_de_dominio_en_422(client):
    assert client.post("/api/rec", json={**REC, "monto": 0}).status_code == 422
    assert client.post("/api/rec", json={**REC, "nombre": ""}).status_code == 422
    assert client.post("/api/rec", json={**REC, "frecuencia": "diaria"}).status_code == 422


def test_activo_por_defecto_y_update_sin_activo_lo_conserva(client):
    body = {"nombre": "Netflix", "tipo": "gasto", "monto": 10, "frecuencia": "mensual"}
    rec = client.post("/api/rec", json=body).json()
    assert rec["activo"] == 1 or rec["activo"] is True
    client.post(f"/api/rec/{rec['id']}/pausar", json={"activo": False})
    editado = client.put(f"/api/rec/{rec['id']}", json={**body, "monto": 20}).json()
    assert editado["monto"] == 20 and not editado["activo"]


def test_monto_de_recurrente_se_redondea_a_pesos(client):
    assert client.post("/api/rec", json={**REC, "monto": 100.5}).json()["monto"] == 101
    assert client.post("/api/rec", json={**REC, "monto": 0.4}).status_code == 422


def test_crear_sin_fecha_inicio_usa_hoy_y_aparece_en_proximas_operaciones(client):
    sin_fecha = {k: v for k, v in REC.items() if k != "fecha_inicio"}
    r = client.post("/api/rec", json=sin_fecha)
    assert r.status_code == 200, r.text
    assert r.json()["fecha_inicio"] == hoy_bogota().isoformat()
    assert client.get(f"/api/rec/{r.json()['id']}").json()["proximo_pago"] is not None


def test_editar_sin_fecha_conserva_la_guardada_y_con_fecha_vacia_tambien(client):
    rec = _crear(client)
    sin_fecha = {k: v for k, v in REC.items() if k != "fecha_inicio"}
    assert client.put(f"/api/rec/{rec['id']}", json=sin_fecha).json()["fecha_inicio"] == REC["fecha_inicio"]
    assert client.put(f"/api/rec/{rec['id']}", json={**REC, "fecha_inicio": ""}).json()["fecha_inicio"] == REC["fecha_inicio"]


def test_post_put_y_get_devuelven_activo_y_frecuencia_con_el_mismo_tipo(client):
    rec = _crear(client)
    editado = client.put(f"/api/rec/{rec['id']}", json=REC).json()
    leido = client.get(f"/api/rec/{rec['id']}").json()
    for fila in (rec, editado, leido):
        assert type(fila["activo"]) is bool and fila["frecuencia"] == "mensual"
