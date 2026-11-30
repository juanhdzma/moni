from .helpers_api import tx


def cartera(client):
    return client.get("/api/cartera").json()


def test_saldo_inicial_sube_patrimonio_sin_contar_como_ingreso(client):
    assert cartera(client)["registrada"] is False
    assert client.put("/api/cartera", json={"saldo": 500_000}).json()["saldo"] == 500_000
    assert client.get("/api/dashboard/resumen").json()["patrimonio"] == 500_000
    assert client.get("/api/dashboard/este-mes").json()["ingresos"] == 0
    assert client.get("/api/tx").json()["hay_movimientos"] is False


def test_los_movimientos_mueven_el_saldo_y_actualizar_lo_fija(client):
    tx(client, categoria="Comida", monto=200)
    assert cartera(client)["saldo"] == -200 and cartera(client)["tono"] == "pasivos"
    client.put("/api/cartera", json={"saldo": 1000})
    tx(client, categoria="Comida", monto=300)
    assert cartera(client)["saldo"] == 700
    assert client.put("/api/cartera", json={"saldo": 50}).json()["saldo"] == 50


def test_mis_activos_incluye_la_cartera(client):
    client.put("/api/cartera", json={"saldo": 900})
    r = client.get("/api/mis-activos/resumen").json()
    assert r["total"] == 900 and r["texto_vacio"] is None and r["texto_posiciones"] is None
    assert [s["label"] for s in r["segmentos"]] == ["Cartera"]


def test_saldo_negativo_es_422_y_el_backup_conserva_la_base(client):
    assert client.put("/api/cartera", json={"saldo": -1}).status_code == 422
    client.put("/api/cartera", json={"saldo": 80})
    assert client.get("/api/backup").json()["cartera"] == [{"id": 1, "base": 80}]
