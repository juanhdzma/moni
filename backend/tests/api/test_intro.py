from backend.core import db
from backend.core.truncate import vaciar_tablas
from backend.core.db import conexion

ACTIVO = {"nombre": "Moto", "valor_inicial": 100, "valor_actual": 100}


def mostrar(client):
    return client.get("/api/bootstrap").json()["mostrar_intro"]


def test_en_base_nueva_se_abre_y_agregar_datos_no_la_cierra(client):
    assert mostrar(client) is True
    client.post("/api/activo", json=ACTIVO)
    db.init_db()
    assert mostrar(client) is True


def test_una_base_con_datos_y_sin_fila_no_la_abre(client):
    client.post("/api/activo", json=ACTIVO)
    with conexion() as conn:
        conn.execute("DELETE FROM intro")
        conn.commit()
    db.init_db()
    assert mostrar(client) is False


def test_put_intro_solo_invalida_la_intro(client):
    r = client.put("/api/intro", json={"abierta": False})
    assert r.headers["X-Moni-Afectadas"] == "intro"


def test_abierta_sobrevive_al_primer_item_hasta_terminar(client):
    assert client.put("/api/intro", json={"abierta": True}).json() == {"mostrar": True}
    client.post("/api/activo", json=ACTIVO)
    assert mostrar(client) is True
    paso = next(p for p in client.get("/api/intro").json()["pasos"] if p["id"] == "activos")
    assert [(i["nombre"], i["valor"]) for i in paso["items"]] == [("Moto", "$100")]
    assert client.get("/api/tx").json()["hay_movimientos"] is False
    assert client.put("/api/intro", json={"abierta": False}).json() == {"mostrar": False}
    assert mostrar(client) is False


def test_vaciar_las_tablas_vuelve_a_mostrarla(client):
    client.put("/api/intro", json={"abierta": False})
    with conexion() as conn:
        vaciar_tablas(conn)
        conn.commit()
    assert mostrar(client) is True


def test_los_pasos_usan_pasivos_bienes_y_las_mismas_llaves_del_resto(client):
    pasos = client.get("/api/intro").json()["pasos"]
    assert [(p["id"], p["etiqueta"]) for p in pasos] == [
        ("cartera", "Cartera"), ("pasivos", "Pasivos"), ("inversiones", "Inversiones"),
        ("porCobrar", "Me deben"), ("activos", "Bienes"), ("recurrentes", "Recurrentes"),
    ]
    assert not any(palabra in str(pasos).lower() for palabra in ("deuda", "posesi"))


def test_la_intro_muestra_el_saldo_en_cartera_registrado(client):
    client.put("/api/cartera", json={"saldo": 20})
    assert client.get("/api/intro").json()["pasos"][0]["items"] == [{"id": 1, "nombre": "Efectivo y cuentas", "valor": "$20"}]


def test_el_resumen_de_activos_usa_las_llaves_de_por_cobrar_y_cartera(client):
    client.post("/api/cobrar", json={"nombre": "Ana", "monto_prestado": 10})
    client.put("/api/cartera", json={"saldo": 20})
    segmentos = client.get("/api/mis-activos/resumen").json()["segmentos"]
    assert [(s["key"], s["label"], s["tono"]) for s in segmentos] == [("cartera", "Cartera", "cartera"), ("porCobrar", "Me deben", "cartera")]
