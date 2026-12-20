from backend.scripts.seed_demo import payload, sembrar
from backend.core.reloj import hoy_bogota
from backend.tests.api.helpers_api import inv_resumen


def test_sembrar_llena_la_base_y_todas_las_vistas_responden(client):
    sembrar()
    for ruta in ("/api/bootstrap", "/api/tx", "/api/pasivos/resumen", "/api/inv/resumen", "/api/activos/resumen",
                 "/api/por-cobrar/resumen", "/api/rec/resumen", "/api/dashboard/resumen", "/api/proximas-operaciones"):
        assert client.get(ruta).status_code == 200, ruta
    resumen = client.get("/api/pasivos/resumen").json()
    assert (len(resumen["creditos"]), len(resumen["tarjetas"])) == (1, 1)
    assert client.get("/api/bootstrap").json()["alertas"]["activos"] is True
    assert len(inv_resumen(client)["fija"]) == len([i for i in payload(hoy_bogota())["inversiones"] if i["tipo"] == "fija"])
    boot = client.get("/api/bootstrap").json()
    assert boot["mostrar_intro"] is False
    for tx in payload(hoy_bogota())["transacciones"]:
        if tx["tipo"] != "transfer":
            assert tx["categoria"] in [c["nombre"] for c in boot["categorias"][tx["tipo"]]], tx["categoria"]
