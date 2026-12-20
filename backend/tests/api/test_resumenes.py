from backend.schemas.activo import ActivoIn

from .helpers_api import ACTIVO_DERIVADOS, PASIVO_DERIVADOS, inv_resumen, sembrar
from backend.tests.calculos.helpers_calculos import texto_de


def test_put_ignora_campos_derivados(client):
    sembrar(client)
    fila = client.get("/api/activos/resumen").json()["items"][0]
    assert ACTIVO_DERIVADOS <= set(fila)
    editables = {k: v for k, v in fila.items() if k in ActivoIn.model_fields}
    r = client.put(f"/api/activo/{fila['id']}", json={**editables, "valor_actual": 4_000_000})
    assert r.status_code == 200 and r.json()["valor_actual"] == 4_000_000


def test_put_rechaza_campos_derivados(client):
    sembrar(client)
    fila = client.get("/api/activos/resumen").json()["items"][0]
    r = client.put(f"/api/activo/{fila['id']}", json=fila)
    assert r.status_code == 422
    assert {e["msg"] for e in r.json()["detail"]} == {"Campo no permitido"}


def test_pasivos_resumen(client, tarjeta):
    s = sembrar(client)
    saldada = client.post("/api/pasivo", json={"nombre": "Saldada", "monto_inicial": 100, "saldo_actual": 100}).json()
    client.post(f"/api/pasivo/{saldada['id']}/pago", json={"modo": "liquidar", "nuevo_saldo": 0, "total_pagado": 100})
    r = client.get("/api/pasivos/resumen").json()
    assert set(r) == {"total", "segmentos", "creditos", "tarjetas", "terminadas", "dato", "texto_vacio", "texto_cero"}
    assert r["texto_vacio"] is None and r["texto_cero"] is None
    assert r["terminadas"][0]["frases"]["saldada_badge"] == "Saldado" and r["terminadas"][0]["frases"]["capital_pagado_texto"] == "capital total pagado"
    assert r["total"] == 500_000
    assert [d["id"] for d in r["creditos"]] == [s["pasivo"]["id"]]
    assert [d["id"] for d in r["tarjetas"]] == [tarjeta["id"]]
    assert [d["nombre"] for d in r["terminadas"]] == ["Saldada"]
    assert r["segmentos"] == [{"key": str(s["pasivo"]["id"]), "label": "Credito", "valor": 500_000, "opacidad": 1}]
    assert "total_intereses" not in r and any(p["tono"] == "negativo" and p["texto"].startswith("~") for p in r["dato"]["partes"])
    assert all("intereses_pagados" not in d for d in r["creditos"])
    assert set(r["creditos"][0]) >= PASIVO_DERIVADOS | {"tiene_cupo"}
    assert "meses_restantes" not in r["creditos"][0]


def test_inv_resumen(client):
    s = sembrar(client)
    r = client.get("/api/inv/resumen").json()
    assert set(r) == {"total_actual", "secciones"}
    assert r["total_actual"] == 1_500_000
    fijas, variables = inv_resumen(client)["fija"], inv_resumen(client)["variable"]
    assert [i["id"] for i in fijas] == [s["inv"]["id"]] and [i["id"] for i in variables] == [s["var"]["id"]]
    assert [(x["id"], x["titulo"]) for x in r["secciones"]] == [("fija", "Fijas"), ("variable", "Variables")]
    assert fijas[0]["desactualizado"] is None
    assert variables[0]["desactualizado"] == "Valor sin actualizar hace más de 1 mes"
    assert fijas[0]["texto_tasa"] == "12,00% EA · 0,95% MV" and variables[0]["texto_tasa"] is None


def test_activos_resumen(client):
    sembrar(client)
    r = client.get("/api/activos/resumen").json()
    assert set(r) == {"total_actual", "items"}
    assert r["total_actual"] == 3_500_000 and len(r["items"]) == 1


def test_rec_resumen(client):
    sembrar(client)
    client.post("/api/rec", json={"nombre": "Sueldo", "tipo": "ingreso", "monto": 4_000_000, "frecuencia": "mensual", "fecha_inicio": "2026-01-01"})
    client.post("/api/rec", json={"nombre": "Pausada", "tipo": "gasto", "monto": 10, "frecuencia": "mensual", "activo": False})
    r = client.get("/api/rec/resumen").json()
    assert set(r) == {"neto_mensual", "neto_mensual_tono", "neto_mensual_signo", "dato", "segmentos", "ingresos", "gastos", "texto_vacio", "texto_cero"}
    assert r["neto_mensual"] == 3_200_000
    assert (r["neto_mensual_tono"], r["neto_mensual_signo"]) == ("positivo", "+")
    assert texto_de(r["dato"]) == "entran $4.000.000 · salen $800.000 en fijos"
    assert [x["nombre"] for x in r["ingresos"]] == ["Sueldo"]
    assert [x["nombre"] for x in r["gastos"]] == ["Arriendo", "Pausada"]
    assert [x["label"] for x in r["segmentos"]] == ["Arriendo"]
    assert r["gastos"][1]["activo"] is False and r["gastos"][1]["proximo_pago"] is None
