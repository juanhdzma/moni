from backend.openapi import meta_sin_dispositivo


def test_el_meta_de_las_pruebas_del_front_es_el_de_la_api(client):
    assert meta_sin_dispositivo() == client.get("/api/meta", headers={"user-agent": ""}).json()
