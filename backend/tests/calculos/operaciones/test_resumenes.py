import pytest

from backend.calculos.operaciones import (
    con_categoria_sugerida,
    preview_venta_activo,
    resumen_activos,
    resumen_cartera,
    resumen_pasivos,
    resumen_inversiones,
    resumen_recurrentes,
)
from backend.calculos.operaciones.textos import con_textos_activo, con_textos_inversion
from backend.tests.calculos.helpers_calculos import texto_de


def fila_pasivo(id, saldo, cuota, tarjeta=False, **kw):
    activa = saldo >= 1
    return {
        "id": id, "nombre": f"D{id}", "saldo_actual": saldo, "cuota_mensual": cuota, "es_tarjeta": tarjeta,
        "activa": activa, "vigente": tarjeta or activa, "monto_inicial": 1000, "total_intereses": 0, "tasa_ea": 0, **kw,
    }


def test_resumen_pasivos_totales_y_listas():
    credito, tarjeta, saldada, tarjeta_en_cero = (
        fila_pasivo(1, 600, 100), fila_pasivo(2, 300, 50, True), fila_pasivo(3, 0, 20), fila_pasivo(4, 0, 30, True),
    )
    r = resumen_pasivos([credito, tarjeta, saldada, tarjeta_en_cero])
    assert r == {
        "total": 900, "total_cuotas": 180, "total_intereses": 0, "intereses_aproximado": False,
        "segmentos": [{"key": "1", "label": "D1", "valor": 600, "opacidad": 1}, {"key": "2", "label": "D2", "valor": 300, "opacidad": 0.65}],
        "creditos": [credito], "tarjetas": [tarjeta, tarjeta_en_cero], "terminadas": [saldada],
    }


def test_resumen_pasivos_suma_intereses_exactos_y_marca_aproximado_si_hay_estimados():
    exacto = fila_pasivo(1, 100, 10, total_intereses=40)
    otro = fila_pasivo(2, 50, 10, total_intereses=60)
    assert resumen_pasivos([exacto, otro])["total_intereses"] == 100
    assert resumen_pasivos([exacto, otro])["intereses_aproximado"] is False
    estimado = fila_pasivo(3, 500, 100, monto_inicial=1000, tasa_ea=12)
    r = resumen_pasivos([exacto, estimado])
    assert r["intereses_aproximado"] is True
    assert r["total_intereses"] == 40 + 44


def test_resumen_pasivos_vacio():
    r = resumen_pasivos([])
    assert r["total"] == 0 and r["intereses_aproximado"] is False and r["segmentos"] == []


def fila_inv(id, tipo, invertido, actual):
    return {"id": id, "nombre": f"I{id}", "tipo": tipo, "monto_invertido": invertido, "valor_actual": actual}


def test_resumen_inversiones_total_y_separadas_por_tipo():
    fija, variable = fila_inv(1, "fija", 1000, 1300), fila_inv(2, "variable", 500, 450)
    assert resumen_inversiones([fija, variable]) == {
        "total_actual": 1750,
        "secciones": [
            {"id": "fija", "titulo": "Fijas", "filas": [con_textos_inversion(fija)]},
            {"id": "variable", "titulo": "Variables", "filas": [con_textos_inversion(variable)]},
        ],
    }
    assert [(s["id"], s["titulo"]) for s in resumen_inversiones([fija])["secciones"]] == [("fija", None)]


def test_segmentos_agrupan_en_otros_a_partir_del_sexto():
    filas = [fila_pasivo(i, v, 0) for i, v in enumerate([50, 40, 30, 20, 10, 5], start=1)]
    segmentos = resumen_pasivos(filas)["segmentos"]
    assert [s["valor"] for s in segmentos] == [50, 40, 30, 20, 15]
    assert segmentos[-1] == {"key": "__otros", "label": "Otros", "valor": 15, "opacidad": 0.2}


def fila_activo(id, inicial, actual):
    return {"id": id, "nombre": f"A{id}", "valor_inicial": inicial, "valor_actual": actual}


def test_resumen_activos():
    a, b = fila_activo(1, 1000, 1200), fila_activo(2, 500, 400)
    assert resumen_activos([a, b]) == {"total_actual": 1600, "items": [con_textos_activo(a), con_textos_activo(b)]}
    assert resumen_activos([]) == {"total_actual": 0, "items": []}


def test_preview_venta_activo():
    assert preview_venta_activo(fila_activo(1, 1000, 1200), 1500) == {
        "vs_inicial": 500, "vs_actual": 300,
        "vs_inicial_tono": "positivo", "vs_inicial_signo": "+", "vs_actual_tono": "positivo", "vs_actual_signo": "+",
    }
    assert preview_venta_activo(fila_activo(1, 1000, 1200), 900) == {
        "vs_inicial": -100, "vs_actual": -300,
        "vs_inicial_tono": "negativo", "vs_inicial_signo": "−", "vs_actual_tono": "negativo", "vs_actual_signo": "−",
    }


CATEGORIAS = {
    "gasto": [{"nombre": "Otros", "sistema": False}, {"nombre": "Comida", "sistema": False}],
    "ingreso": [{"nombre": "Extra", "sistema": False}, {"nombre": "Salario", "sistema": False}],
}


def fila_rec(id, tipo, mensual, activo=True, nombre=None):
    return {"id": id, "nombre": nombre or f"R{id}", "tipo": tipo, "mensual": mensual, "activo": activo, "monto": mensual, "frecuencia": "mensual"}


def test_con_categoria_sugerida():
    assert con_categoria_sugerida(fila_rec(1, "gasto", 10, nombre="Comida"), CATEGORIAS)["categoria_sugerida"] == "Comida"
    assert con_categoria_sugerida(fila_rec(1, "gasto", 10), CATEGORIAS)["categoria_sugerida"] == "Otros"


def test_resumen_recurrentes_ordena_por_monto_y_excluye_pausadas_de_los_totales():
    sueldo = fila_rec(1, "ingreso", 5000, nombre="Salario")
    arriendo, gym, pausado = fila_rec(2, "gasto", 2000), fila_rec(3, "gasto", 3000, nombre="Comida"), fila_rec(4, "gasto", 900, activo=False)
    r = resumen_recurrentes([sueldo, arriendo, gym, pausado], CATEGORIAS)
    assert r["neto_mensual"] == 5000 - 5000
    assert texto_de(r["dato"]) == "entran $5.000 · salen $5.000 en fijos"
    assert [x["id"] for x in r["gastos"]] == [3, 2, 4]
    assert [x["id"] for x in r["ingresos"]] == [1]
    assert r["ingresos"][0]["categoria_sugerida"] == "Salario"
    assert r["gastos"][0]["categoria_sugerida"] == "Comida" and r["gastos"][1]["categoria_sugerida"] == "Otros"
    assert [s["key"] for s in r["segmentos"]] == ["3", "2"]
    assert r["texto_vacio"] is None and r["texto_cero"] == "Quedas a mano"


def test_resumen_recurrentes_simbolo_y_vacio():
    r = resumen_recurrentes([fila_rec(1, "ingreso", 100)], CATEGORIAS)
    assert texto_de(r["dato"]) == "entran $100"
    vacio = resumen_recurrentes([], CATEGORIAS)
    assert vacio["dato"] is None and vacio["texto_vacio"]["titulo"] == "No registraste recurrentes"
    assert vacio["neto_mensual"] == 0 and vacio["ingresos"] == [] and vacio["gastos"] == [] and vacio["segmentos"] == []


@pytest.mark.parametrize("base,tono", [(10, "cartera"), (0, "cartera"), (-0.5, "pasivos")])
def test_tono_del_saldo_en_cartera(base, tono):
    r = resumen_cartera([], [{"base": base}])
    assert (r["saldo"], r["tono"], r["registrada"]) == (base, tono, True)
