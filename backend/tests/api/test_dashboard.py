import pytest

from .helpers_api import HOY_ISO, rechazado, sembrar, tx
from backend.tests.calculos.helpers_calculos import texto_de


def test_dashboard_resumen(client):
    sembrar(client)
    r = client.get("/api/dashboard/resumen").json()
    assert set(r) == {"patrimonio", "patrimonio_tono", "patrimonio_signo", "proy_delta", "proy_delta_tono", "proy_delta_signo", "texto_proyeccion", "partes", "texto_vacio"}
    assert r["texto_proyeccion"] == "de proyección hasta cerrar tu primer mes"
    assert r["proy_delta"] == 0
    assert r["patrimonio"] == 3_000_000 + 1_500_000 + 3_500_000 - 500_000
    assert [p["id"] for p in r["partes"]] == ["activos", "inversiones", "cartera", "pasivos"]
    assert r["partes"][1]["detalle"] == "$0 (0,0%)"
    assert r["partes"][3]["detalle"] == "$100.000/mes · 1 pasivo"


def test_dashboard_evolucion(client):
    sembrar(client)
    r = client.get("/api/dashboard/evolucion").json()
    assert set(r) == {"puntos", "nombre_serie", "tono", "descripcion_grafico", "frase"}
    assert r["nombre_serie"] == "Patrimonio" and len(r["puntos"]) == 6
    assert set(r["puntos"][0]) == {"mes", "valor"}
    inv = client.get("/api/dashboard/evolucion", params={"serie": "inversiones", "periodo": "3M"}).json()
    assert texto_de(inv["frase"]).startswith("Te mantuviste en inversiones") and len(inv["puntos"]) == 3 and inv["puntos"][-1]["valor"] == 1_500_000


@pytest.mark.parametrize(
    "params, campo, msg",
    [({"periodo": "2W"}, "periodo", "Periodo: Opción inválida"), ({"serie": "otra"}, "serie", "Serie: Opción inválida")],
)
def test_dashboard_evolucion_rechaza_parametros(client, params, campo, msg):
    rechazado(client.get("/api/dashboard/evolucion", params=params), ["query", campo], msg)


def test_dashboard_este_mes(client):
    sembrar(client)
    r = client.get("/api/dashboard/este-mes").json()
    assert set(r) == {"ingresos", "gastos_firmado", "quedo", "tono_ingresos", "tono_gastos", "tono_quedo", "signo_ingresos", "signo_gastos", "signo_quedo", "titulo", "etiqueta_ingresos", "etiqueta_gastos", "titulo_quedo", "texto_tarjeta", "frase", "descripcion_grafico", "meses"}
    assert (r["ingresos"], -r["gastos_firmado"], r["quedo"]) == (4_000_000, 1_000_000, 3_000_000)
    assert texto_de(r["frase"]) == "Te quedó el 75,0% de lo que entró."
    assert r["titulo_quedo"] == "Te quedó"
    assert (r["gastos_firmado"], r["tono_ingresos"], r["tono_gastos"], r["tono_quedo"]) == (-1_000_000, "positivo", "pasivos", "positivo")
    assert r["texto_tarjeta"] == "Lo pagado con tarjeta no sale de la cartera."
    assert len(r["meses"]) == 6 and set(r["meses"][-1]) == {"mes", "entro", "salio"}
    assert r["meses"][-1]["entro"] == 4_000_000 and r["meses"][-1]["salio"] == 1_000_000


def test_dashboard_gastos(client):
    sembrar(client)
    r = client.get("/api/dashboard/gastos", params={"periodo": "1W"}).json()
    assert set(r) == {"total", "frase", "categorias", "texto_vacio", "texto_total"}
    assert (r["texto_vacio"], r["texto_total"]) == ("Sin gastos para este período", "Total gastado, con tarjetas")
    assert "la última semana" in texto_de(r["frase"]) and r["total"] == 1_000_000
    assert [c["categoria"] for c in r["categorias"]] == ["Mercado", "Transporte"]
    assert set(r["categorias"][0]) == {"categoria", "valor", "detalle", "restantes_texto", "pct"}
    assert r["categorias"][0]["restantes_texto"] is None
    assert r["categorias"][0]["pct"] == 100 and r["categorias"][1]["pct"] == pytest.approx(100 / 9)
    assert set(r["categorias"][0]["detalle"][0]) == {"id", "fecha", "descripcion", "categoria", "monto"}
    assert texto_de(r["frase"]) == "Mercado se lleva el 90% de lo que gastaste en la última semana."
    assert client.get("/api/dashboard/gastos").status_code == 200
    rechazado(client.get("/api/dashboard/gastos", params={"periodo": "9Y"}), ["query", "periodo"], "Periodo: Opción inválida")


def test_dashboard_gastos_vacio(client):
    r = client.get("/api/dashboard/gastos").json()
    assert r["frase"] is None and r["categorias"] == [] and r["total"] == 0


def test_dashboard_movimientos(client):
    for i in range(7):
        tx(client, descripcion=f"t{i}", fecha=f"2026-01-0{i + 1}")
    r = client.get("/api/dashboard/movimientos").json()
    assert set(r) == {"items", "texto_vacio"} and len(r["items"]) == 5
    assert r["texto_vacio"] == {"titulo": "Sin movimientos", "texto": "Registra un ingreso o gasto y aparece aquí."}
    assert set(r["items"][0]) == {"id", "fecha", "tipo", "categoria", "descripcion", "monto_firmado", "monto_signo", "tono"}
    assert r["items"][0]["tono"] == "gasto"
    assert r["items"][0]["descripcion"] == "t6"
    assert r["items"][0]["monto_firmado"] < 0
    assert r["items"][0]["monto_signo"] == "−"


def test_dashboard_gastos_restantes_texto(client):
    for i in range(8):
        tx(client, categoria="Mercado", monto=10 + i)
    cat = client.get("/api/dashboard/gastos", params={"periodo": "1W"}).json()["categorias"][0]
    assert cat["restantes_texto"] == "y 2 más en Transacciones"


def test_dashboard_evolucion_rechaza_1m(client):
    rechazado(client.get("/api/dashboard/evolucion", params={"periodo": "1M"}), ["query", "periodo"], "Periodo: Opción inválida")


def test_te_quedo_es_la_misma_cifra_en_el_dashboard_y_en_transacciones(client, prestamo, tarjeta):
    for body in (
        {"tipo": "ingreso", "categoria": "Salario", "monto": 5_000},
        {"tipo": "gasto", "categoria": "Mercado", "monto": 700},
        {"tipo": "gasto", "categoria": "Otros", "monto": 400, "tarjeta_id": tarjeta["id"]},
    ):
        assert client.post("/api/tx", json={"fecha": HOY_ISO, **body}).status_code == 200
    pago = {"modo": "abono", "nuevo_saldo": 900_000, "total_pagado": 1_000, "fecha": HOY_ISO}
    assert client.post(f"/api/pasivo/{prestamo['id']}/pago", json=pago).status_code == 200
    dashboard = client.get("/api/dashboard/este-mes").json()
    pestana = client.get("/api/tx", params={"mes": HOY_ISO[:7]}).json()["resumen"]
    assert dashboard["quedo"] == pestana["neto"] == 5_000 - 700 - 1_000
    resumen_tx = client.get("/api/tx", params={"mes": HOY_ISO[:7]}).json()["resumen"]
    assert texto_de(resumen_tx["dato"]) == "entró $5.000 · salió $700"
    assert (dashboard["ingresos"], -dashboard["gastos_firmado"]) == (5_000, 700)


def test_resumen_sin_datos_trae_un_solo_vacio_y_con_datos_ninguno(client):
    assert client.get("/api/dashboard/resumen").json()["texto_vacio"]["titulo"] == "Todavía no hay datos"
    client.post("/api/activo", json={"nombre": "Moto", "valor_inicial": 100, "valor_actual": 100})
    assert client.get("/api/dashboard/resumen").json()["texto_vacio"] is None


def test_solo_un_recurrente_deja_el_dashboard_vacio(client):
    client.post("/api/rec", json={"nombre": "Netflix", "tipo": "gasto", "monto": 10, "frecuencia": "mensual"})
    assert client.get("/api/dashboard/resumen").json()["texto_vacio"]["titulo"] == "Todavía no hay datos"


def test_el_saldo_en_cartera_y_los_prestamos_cuentan_en_el_resumen_y_la_evolucion(client):
    client.put("/api/cartera", json={"saldo": 500_000})
    client.post("/api/cobrar", json={"nombre": "Ana", "monto_prestado": 70_000})
    assert client.get("/api/dashboard/resumen").json()["patrimonio"] == 570_000
    assert client.get("/api/dashboard/evolucion").json()["puntos"][-1]["valor"] == 570_000
