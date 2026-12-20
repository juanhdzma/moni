from .helpers_api import guardadas, tx


def cartera(client):
    return client.get("/api/cartera").json()


def test_saldo_inicial_sube_patrimonio_sin_contar_como_ingreso(client):
    assert cartera(client)["registrada"] is False
    r = client.put("/api/cartera", json={"saldo": 500_000})
    assert (r.status_code, r.content, r.headers["X-Moni-Afectadas"]) == (204, b"", "cartera")
    assert cartera(client)["saldo"] == 500_000 and "texto" not in cartera(client)
    assert client.get("/api/dashboard/resumen").json()["patrimonio"] == 500_000
    assert client.get("/api/dashboard/este-mes").json()["ingresos"] == 0
    assert client.get("/api/tx").json()["hay_movimientos"] is False


def test_los_movimientos_mueven_el_saldo_y_actualizar_lo_fija(client):
    tx(client, categoria="Transporte", monto=200)
    assert cartera(client)["saldo"] == -200 and cartera(client)["tono"] == "pasivos"
    client.put("/api/cartera", json={"saldo": 1000})
    tx(client, categoria="Transporte", monto=300)
    assert cartera(client)["saldo"] == 700
    assert client.put("/api/cartera", json={"saldo": 50}).status_code == 204
    assert cartera(client)["saldo"] == 50


def test_mis_activos_incluye_la_cartera(client):
    client.put("/api/cartera", json={"saldo": 900})
    r = client.get("/api/mis-activos/resumen").json()
    assert r["total"] == 900 and r["texto_vacio"] is None and r["texto_posiciones"] is None
    assert [s["label"] for s in r["segmentos"]] == ["Cartera"]


def test_un_saldo_negativo_se_reenvia_y_se_fija(client):
    client.put("/api/cartera", json={"saldo": 1000})
    tx(client, categoria="Transporte", monto=5000)
    assert client.put("/api/cartera", json={"saldo": cartera(client)["saldo"]}).status_code == 204
    assert cartera(client)["saldo"] == -4000
    assert client.put("/api/cartera", json={"saldo": -200}).status_code == 204
    assert cartera(client)["saldo"] == -200


def test_se_guarda_la_base(client):
    client.put("/api/cartera", json={"saldo": 80})
    assert guardadas("cartera") == [{"id": 1, "base": 80}]
