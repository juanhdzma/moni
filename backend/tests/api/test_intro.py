from backend.core.backup import vaciar_tablas
from backend.core.db import conexion

ACTIVO = {"nombre": "Moto", "valor_inicial": 100, "valor_actual": 100}


def mostrar(client):
    return client.get("/api/bootstrap").json()["mostrar_intro"]


def test_sin_datos_muestra_la_intro_y_con_datos_previos_no(client):
    assert mostrar(client) is True
    client.post("/api/activo", json=ACTIVO)
    assert mostrar(client) is False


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
