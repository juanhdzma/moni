import pytest

from backend.core import db
from backend.tests.calculos.helpers_calculos import texto_de

from .helpers_api import TX_DERIVADOS, TX_KEYS, rechazado, tx, tx_directa


def test_listar_tx(client):
    tx(client, tipo="ingreso", categoria="Salario", monto=500)
    tx(client, categoria="Mercado", monto=200)
    tx_directa(tipo="transfer", categoria="Pago pasivo", monto=50)
    r = client.get("/api/tx").json()
    assert set(r) == {"items", "agrupado", "hay_movimientos", "filtros", "opciones", "pills", "resumen", "texto_vacio", "siguiente_limite", "texto_ver_mas"}
    assert len(r["items"]) == 2
    assert set(r["items"][0]) == TX_KEYS - {"monto", "notas", "tarjeta_id"} | TX_DERIVADOS | {"grupo", "tipo_label", "aria_editar"}
    assert r["items"][0]["grupo"] == "Hoy"
    assert sorted(t["monto_firmado"] for t in r["items"]) == [-200, 500]
    assert r["filtros"] == {"mes": "", "cat": ""} and r["pills"] == []
    assert set(r["opciones"]) == {"meses", "categorias", "tipos"}
    assert r["opciones"]["categorias"] == ["Mercado", "Pago pasivo", "Salario"]
    assert set(r["opciones"]["meses"][0]) == {"value", "label"}
    assert set(r["resumen"]) == {"neto", "neto_tono", "neto_signo", "dato", "segmentos", "titulo", "texto_cero"}
    assert r["resumen"]["neto"] == 250
    assert r["resumen"]["titulo"] == "Te quedó"
    assert (r["resumen"]["neto_tono"], r["resumen"]["neto_signo"]) == ("positivo", "+")
    assert r["texto_vacio"]["titulo"] == "Sin movimientos"
    assert client.get("/api/tx", params={"tipo": "gasto"}).json()["resumen"]["titulo"] == "Te quedó con estos filtros"
    assert texto_de(r["resumen"]["dato"]) == "entró $500 · salió $200"


def test_listar_tx_filtros_y_orden(client):
    tx(client, tipo="ingreso", categoria="Salario", monto=500)
    tx(client, categoria="Transporte", monto=200)
    tx(client, categoria="Transporte", monto=300)
    r = client.get("/api/tx", params={"col": "monto", "dir": 1, "tipo": "gasto", "cat": "Transporte", "mes": "1999-01"}).json()
    assert [t["monto_firmado"] for t in r["items"]] == [-200, -300]
    assert r["filtros"] == {"mes": "", "cat": "Transporte"}
    assert r["pills"] == [{"campo": "tipo", "label": "Gastos"}, {"campo": "cat", "label": "Transporte"}]
    assert all(t["grupo"] is None for t in r["items"])
    rechazado(client.get("/api/tx", params={"col": "notas"}), ["query", "col"], "Columna: Opción inválida")
    rechazado(client.get("/api/tx", params={"dir": 2}), ["query", "dir"], "Dirección: Opción inválida")


def test_listar_tx_filtra_por_mes_y_respeta_la_direccion(client):
    junio = tx(client, fecha="2026-06-10")["id"]
    julio_1 = tx(client, fecha="2026-07-01")["id"]
    julio_2 = tx(client, fecha="2026-07-09")["id"]

    def ids(**params):
        return [t["id"] for t in client.get("/api/tx", params=params).json()["items"]]

    assert ids() == [julio_2, julio_1, junio]
    assert ids(dir=1) == [junio, julio_1, julio_2]
    assert ids(dir=-1) == ids(dir="-1") == [julio_2, julio_1, junio]
    assert ids(mes="2026-07", dir=1) == [julio_1, julio_2]
    assert ids(mes="2026-06") == [junio]
    assert client.get("/api/tx", params={"mes": "2026-06"}).json()["filtros"] == {"mes": "2026-06", "cat": ""}


def test_listado_tolera_tx_con_fecha_vacia_legacy(client):
    client.post("/api/tx", json={"fecha": "2026-07-01", "tipo": "gasto", "categoria": "Mercado", "monto": 100})
    conn = db.get_conn()
    conn.execute("INSERT INTO transacciones (fecha, tipo, categoria, descripcion, monto, notas) VALUES ('', 'gasto', 'Mercado', '', 50, '')")
    conn.commit()
    conn.close()
    r = client.get("/api/tx")
    assert r.status_code == 200
    assert len(r.json()["items"]) == 2
    assert [m["value"] for m in r.json()["opciones"]["meses"]] == ["2026-07"]


def test_la_lista_trae_50_y_el_resumen_cubre_todo_lo_filtrado(client):
    for _ in range(105):
        tx(client, monto=10)
    tx(client, tipo="ingreso", categoria="Salario", monto=5000)
    r = client.get("/api/tx", params={"tipo": "gasto"}).json()
    assert (len(r["items"]), r["siguiente_limite"], r["texto_ver_mas"]) == (50, 100, "Ver más")
    assert texto_de(r["resumen"]["dato"]) == "salió $1.050"
    r = client.get("/api/tx", params={"tipo": "gasto", "limite": r["siguiente_limite"]}).json()
    assert (len(r["items"]), r["siguiente_limite"]) == (100, 150)
    r = client.get("/api/tx", params={"tipo": "gasto", "limite": 150}).json()
    assert (len(r["items"]), r["siguiente_limite"], r["texto_ver_mas"]) == (105, None, None)


def test_justo_una_pagina_no_ofrece_ver_mas(client):
    for _ in range(50):
        tx(client)
    r = client.get("/api/tx").json()
    assert len(r["items"]) == 50 and r["siguiente_limite"] is None


def test_mes_y_cat_invalidos_dan_422_en_espanol(client):
    rechazado(client.get("/api/tx", params={"mes": "2026-13"}), ["query", "mes"], "Mes: Formato inválido")
    rechazado(client.get("/api/tx", params={"mes": "mayo"}), ["query", "mes"], "Mes: Formato inválido")
    rechazado(client.get("/api/tx", params={"cat": "x" * 500}), ["query", "cat"], "Categoría: Es demasiado largo (máximo 25 caracteres)")


def test_el_limite_debe_ser_positivo(client):
    r = client.get("/api/tx", params={"limite": 0})
    assert r.status_code == 422 and r.json()["detail"][0]["msg"] == "Cantidad a mostrar: Debe ser mayor o igual que 1"


@pytest.mark.parametrize("valor", ["abc", "", "2"])
def test_una_direccion_invalida_se_rechaza_en_espanol(client, valor):
    r = client.get("/api/tx", params={"dir": valor})
    assert r.status_code == 422 and r.json()["detail"][0]["msg"] == "Dirección: Opción inválida"


def test_el_listado_dice_si_va_agrupado_por_fecha(client):
    assert client.get("/api/tx").json()["agrupado"] is True
    assert client.get("/api/tx", params={"col": "monto"}).json()["agrupado"] is False
