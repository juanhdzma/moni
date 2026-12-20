import pytest

from backend.calculos.operaciones import derivar_pasivo
from backend.calculos.operaciones.finanzas import ea_a_mv, meses_restantes
from backend.calculos.operaciones.frases_pasivo import (
    con_frases,
    descripcion_adelanto,
    descripcion_credito,
    descripcion_pago,
    frases_pasivo,
    frases_resumen,
)

from ..helpers_calculos import pasivo

ESTIMADO = "Estimado por amortización — todavía no hay pagos registrados"


def derivada(**kw):
    base = {"es_tarjeta": 0, "tasa_ea": 12.5, "saldo_actual": 500, "cuota_mensual": 100}
    return derivar_pasivo(pasivo(**{**base, **kw}))


def test_descripciones_de_asientos_de_pasivo():
    assert descripcion_pago("Banco", 1500, 250.4) == "Cuota · Banco (capital $1.500, intereses $250)"
    assert descripcion_pago("Banco", 1500, 250) == "Cuota · Banco (capital $1.500, intereses $250)"
    assert descripcion_adelanto("Visa") == "Adelanto · Visa"
    assert descripcion_credito("Visa") == "Crédito · Visa"


def test_frases_prestamo_activo_con_intereses_estimados():
    assert frases_pasivo(derivada()) == {
        "saldo_texto": "$500",
        "saldo_nota": None,
        "saldo_tono": "pasivos",
        "detalle": "12,50% EA · $100/mes",
        "meses_restantes_texto": "~6m",
        "progreso_texto": "50,0% pagado",
        "intereses_texto": "~$46",
        "intereses_ayuda": ESTIMADO,
        "disponible_texto": None,
        "intereses_saldada_texto": "~$46 en intereses",
        "saldada_badge": "Saldado",
        "capital_pagado_texto": "capital total pagado",
        "columnas": [
            {"etiqueta": "Capital", "texto": "$500", "ayuda": None, "tono": None},
            {"etiqueta": "Intereses", "texto": "~$46", "ayuda": ESTIMADO, "tono": "pasivos"},
            {"etiqueta": "Total", "texto": "$1.000", "ayuda": None, "tono": None},
        ],
        "titulos_pago": {"cuota": "Pagar cuota · Pasivo", "abono": "Abonar · Pasivo", "liquidar": "Liquidar · Pasivo"},
        "titulo_adelanto": "Pedir adelanto · Pasivo",
        "confirmar_eliminar": '¿Eliminar "Pasivo"?',
    }


def test_frases_prestamo_con_intereses_exactos_y_simbolo():
    f = frases_pasivo(derivada(total_intereses=1234))
    assert f["detalle"] == "12,50% EA · $100/mes"
    assert f["intereses_texto"] == "$1.234"
    assert f["intereses_ayuda"] == "Suma de los pagos registrados en Moni"
    assert f["intereses_saldada_texto"] == "$1.234 en intereses"


def test_frases_prestamo_saldado_sin_cuota_ni_meses():
    f = frases_pasivo(derivada(saldo_actual=0))
    assert f["detalle"] == "12,50% EA"
    assert f["meses_restantes_texto"] is None
    assert f["progreso_texto"] == "100,0% pagado"
    assert f["intereses_texto"] == "~$58"


def test_meses_restantes_redondea_hacia_arriba_y_sin_cuota_es_none():
    sin_tasa = {"tasa_ea": 0}
    assert frases_pasivo(derivada(saldo_actual=501, **sin_tasa))["meses_restantes_texto"] == "~6m"
    assert frases_pasivo(derivada(saldo_actual=500, **sin_tasa))["meses_restantes_texto"] == "~5m"
    assert frases_pasivo(derivada(cuota_mensual=0))["meses_restantes_texto"] is None


def test_meses_restantes_cuenta_los_intereses():
    assert meses_restantes(10_000_000, 26.824179, 300_000) == 56
    assert meses_restantes(10_000_000, 26.824179, 150_000) is None
    assert meses_restantes(10_000_000, 0, 300_000) == 34
    assert meses_restantes(0.5, 12, 100) is None


def test_prestamo_sin_intereses_calculables_no_tiene_texto_de_intereses():
    f = frases_pasivo(derivada(tasa_ea=0))
    assert f["intereses_texto"] is None
    assert f["intereses_saldada_texto"] is None
    assert f["intereses_ayuda"] == ESTIMADO


def test_tarjeta_con_cupo_muestra_disponible():
    f = frases_pasivo(derivada(es_tarjeta=1, cupo=1000, saldo_actual=300))
    assert f["detalle"] == "Cupo $1.000"
    assert f["disponible_texto"] == "$700"
    assert frases_pasivo(derivada(es_tarjeta=1, cupo=1000, saldo_actual=300))["detalle"] == "Cupo $1.000"


def test_tarjeta_sin_cupo_no_muestra_disponible():
    f = frases_pasivo(derivada(es_tarjeta=1, cupo=0, saldo_actual=300))
    assert f["detalle"] == "Sin cupo definido"
    assert f["disponible_texto"] is None
    assert frases_pasivo(derivada(es_tarjeta=1, saldo_actual=300))["detalle"] == "Sin cupo definido"


def partes(resumen):
    return [(p["texto"], p["tono"]) for p in frases_resumen(resumen)["partes"]]


def test_frases_resumen_con_intereses_aproximados_y_exactos():
    r = {"total_cuotas": 1500, "total_intereses": 2500, "intereses_aproximado": True}
    cuotas = [("$1.500", "fuerte"), ("/mes en cuotas", None)]
    sufijo = (" pagados en intereses", None)
    assert partes(r) == [*cuotas, (" · ", None), ("~$2.500", "negativo"), sufijo]
    assert partes({**r, "intereses_aproximado": False})[3] == ("$2.500", "negativo")
    assert partes({**r, "total_intereses": 0}) == cuotas
    assert partes({**r, "total_cuotas": 0}) == [("~$2.500", "negativo"), sufijo]


def test_con_frases_anota_cada_fila_y_oculta_campos_internos():
    c, t, s = derivada(id=1), derivada(id=2, es_tarjeta=1, cupo=1000), derivada(id=3, saldo_actual=0)
    resumen = {
        "creditos": [c], "tarjetas": [t], "terminadas": [s], "otro": "x",
        "total": 100, "total_cuotas": 100, "total_intereses": 0, "intereses_aproximado": False,
    }
    out = con_frases(resumen)
    assert set(out) == {"creditos", "tarjetas", "terminadas", "otro", "total", "texto_vacio", "texto_cero", "dato"}
    assert out["otro"] == "x"
    assert out["creditos"] == [{**c, "frases": frases_pasivo(c)}]
    assert out["tarjetas"] == [{**t, "frases": frases_pasivo(t)}]
    assert out["terminadas"] == [{**s, "frases": frases_pasivo(s)}]
    assert out["dato"] == frases_resumen(resumen)
    assert out["texto_vacio"] is None


def test_bordes_de_cuota_cupo_e_intereses_de_un_peso():
    assert frases_pasivo(derivada(saldo_actual=7, cuota_mensual=1, tasa_ea=0))["meses_restantes_texto"] == "~7m"
    assert frases_pasivo(derivada(es_tarjeta=1, cupo=1, saldo_actual=0))["detalle"] == "Cupo $1"
    assert frases_pasivo(derivada(es_tarjeta=1, cupo=1000, saldo_actual=300))["disponible_texto"] == "$700"
    r = {"total_cuotas": 1500, "total_intereses": 1, "intereses_aproximado": False}
    assert [t for t, tono in partes(r) if tono] == ["$1.500", "$1"]


def test_una_tarjeta_trae_titulo_para_todo_modo_de_pago_que_la_api_acepta():
    assert frases_pasivo(derivada(es_tarjeta=1))["titulos_pago"]["cuota"] == "Pagar cuota · Pasivo"


def test_el_resumen_calla_sin_cuotas_ni_intereses_y_dice_estas_al_dia():
    assert frases_resumen({"total_cuotas": 0, "total_intereses": 0, "intereses_aproximado": False}) is None
    assert partes({"total_cuotas": 1, "total_intereses": 0, "intereses_aproximado": False}) == [("$1", "fuerte"), ("/mes en cuotas", None)]
    vacio = {"creditos": [], "tarjetas": [], "terminadas": [], "total_cuotas": 0, "total_intereses": 0, "intereses_aproximado": False}
    assert con_frases({**vacio, "total": 0})["texto_cero"] == "Estás al día"
    assert con_frases({**vacio, "total": 1})["texto_cero"] is None
    assert con_frases({**vacio, "total": -5})["texto_cero"] == "Tienes $5 a favor"
    assert con_frases({**vacio, "total": 0})["texto_vacio"] is not None
    assert con_frases({**vacio, "total": 0, "terminadas": [derivada(saldo_actual=0)]})["texto_vacio"] is None


@pytest.mark.parametrize("saldo,esperado", [
    (0, ("$0", None, "pasivos", "$1.000")),
    (-1, ("$1", "Saldo a favor", "positivo", "$1.001")),
])
def test_la_tarjeta_en_cero_no_tiene_saldo_a_favor(saldo, esperado):
    f = frases_pasivo(derivada(es_tarjeta=1, cupo=1000, saldo_actual=saldo))
    assert (f["saldo_texto"], f["saldo_nota"], f["saldo_tono"], f["disponible_texto"]) == esperado


@pytest.mark.parametrize("saldo,tasa_ea,cuota", [(1_000_000, 24, 100_000), (5_000_000, 60, 250_000), (800_000, 5, 33_000)])
def test_meses_restantes_con_tasa_coincide_con_amortizar_mes_a_mes(saldo, tasa_ea, cuota):
    mensual = (1 + tasa_ea / 100) ** (1 / 12) - 1
    pendiente, meses = saldo, 0
    while pendiente > 1e-6:
        pendiente = pendiente * (1 + mensual) - cuota
        meses += 1
    assert meses_restantes(saldo, tasa_ea, cuota) == meses


def test_meses_restantes_en_los_bordes_de_la_tasa():
    mensual = ea_a_mv(24) / 100
    assert meses_restantes(1_000_000, 24, 1_000_000 * mensual) is None
    dos_exactas = 1_000_000 * mensual / (1 - (1 + mensual) ** -2)
    assert meses_restantes(1_000_000, 24, dos_exactas) == 2
    assert meses_restantes(1_000_000, 24, dos_exactas - 1) == 3
