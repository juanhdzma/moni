import pytest

from backend.calculos import operaciones as op

from ..helpers_calculos import D, pasivo, inversion, recurrente


def test_derivar_pasivo_y_tarjeta():
    d = op.derivar_pasivo(pasivo(saldo_actual=250, monto_inicial=1000, cuota_mensual=100))
    assert d["activa"] and d["vigente"] and d["progreso_pct"] == 75
    assert "meses_restantes" not in d and d["tono_progreso"] == "positivo"
    t = op.derivar_pasivo(pasivo(es_tarjeta=1, saldo_actual=0, cupo=1000, cuota_mensual=0))
    assert t["vigente"] and not t["activa"] and t["uso_pct"] == 0
    assert t["tono_uso"] == "positivo"
    assert op.derivar_pasivo(pasivo(es_tarjeta=1, saldo_actual=950, cupo=1000))["tono_uso"] == "negativo"


def test_derivar_inversion_ganancia():
    i = op.derivar_inversion(inversion(valor_actual=1_100_000, pago="vencimiento"), D(2026, 8, 1))
    assert i["ganancia"] == 100_000 and i["ganancia_pct"] == pytest.approx(10)
    assert i["proximo_pago"] is None and "tasa_mv" not in i
    assert i["rendimiento_esperado"] == op.finanzas.rendimiento_mensual_fija(1_100_000, 12)


def test_pasivo_trae_tono_de_nivel():
    d = op.derivar_pasivo(pasivo(es_tarjeta=1, saldo_actual=950, cupo=1000))
    assert d["tono_uso"] == "negativo"
    assert op.derivar_pasivo(pasivo(es_tarjeta=1, saldo_actual=0, cupo=1000))["tono_uso"] == "positivo"
    assert op.derivar_pasivo(pasivo(saldo_actual=250))["tono_progreso"] == "positivo"


TEXTO = "Valor sin actualizar hace más de 1 mes"
HOY = D(2026, 8, 15)
HINT_ABONO = "Abono extraordinario: no mueve la fecha de la próxima cuota."


def test_derivar_pasivo_objeto_completo():
    assert op.derivar_pasivo(pasivo(saldo_actual=250, monto_inicial=1000, cuota_mensual=100)) == {
        "id": 1, "nombre": "Pasivo", "saldo_actual": 250, "cuota_mensual": 100, "proxima_cuota": "", "monto_inicial": 1000,
        "total_intereses": 0, "tasa_ea": 0, "es_tarjeta": False, "clase_pasivo": "prestamo", "activa": True, "vigente": True,
        "fecha_formulario": "", "progreso_pct": 75.0, "tono_progreso": "positivo",
        "tiene_cupo": False, "uso_pct": 0, "tono_uso": "positivo",
        "modos_disponibles": ["cuota", "abono", "liquidar"],
        "icono_url": "/assets/franquicias/otra.svg",
        "pago": {
            "cuota": {"monto": 100.0, "nuevo_saldo": None, "hint": "Pre-llenado con la cuota mensual — ajusta si aplica."},
            "abono": {"monto": None, "nuevo_saldo": None, "hint": HINT_ABONO},
            "liquidar": {"monto": 250.0, "nuevo_saldo": 0, "hint": "Ajusta si el banco cobra intereses adicionales al cancelar."},
        },
    }


@pytest.mark.parametrize("saldo,tono", [
    (1000, "negativo"), (601, "negativo"), (600, "alerta"), (251, "alerta"),
    (250, "positivo"), (0, "positivo"),
])
def test_nivel_y_tono_de_progreso_en_los_bordes_40_y_75(saldo, tono):
    d = op.derivar_pasivo(pasivo(saldo_actual=saldo, monto_inicial=1000))
    assert d["tono_progreso"] == tono


@pytest.mark.parametrize("saldo,tono", [
    (0, "positivo"), (599, "positivo"), (600, "alerta"), (899, "alerta"),
    (900, "negativo"), (1000, "negativo"),
])
def test_nivel_y_tono_de_uso_en_los_bordes_60_y_90(saldo, tono):
    d = op.derivar_pasivo(pasivo(es_tarjeta=1, saldo_actual=saldo, cupo=1000))
    assert d["tono_uso"] == tono


def test_uso_y_progreso_se_acotan_a_100():
    t = op.derivar_pasivo(pasivo(es_tarjeta=1, saldo_actual=1500, cupo=1000))
    assert (t["uso_pct"], t["tiene_cupo"]) == (100, True)
    assert op.derivar_pasivo(pasivo(es_tarjeta=1, saldo_actual=1000, cupo=1000))["uso_pct"] == 100
    assert op.derivar_pasivo(pasivo(es_tarjeta=1, saldo_actual=500, cupo=1000))["uso_pct"] == 50
    assert op.derivar_pasivo(pasivo(es_tarjeta=1, saldo_actual=250, cupo=1000))["uso_pct"] == 25
    p = op.derivar_pasivo(pasivo(saldo_actual=-50, monto_inicial=1000))
    assert p["progreso_pct"] == 100
    p = op.derivar_pasivo(pasivo(saldo_actual=1500, monto_inicial=1000))
    assert p["progreso_pct"] == 0


def test_pasivo_sin_cupo_ni_monto_inicial_tiene_ceros():
    d = op.derivar_pasivo(pasivo(saldo_actual=100, monto_inicial=0, cupo=0))
    assert (d["progreso_pct"], d["uso_pct"], d["tiene_cupo"]) == (0, 0, False)
    d = op.derivar_pasivo(pasivo(saldo_actual=100, monto_inicial=1, cupo=1))
    assert (d["tiene_cupo"], d["uso_pct"], d["progreso_pct"]) == (True, 100, 0)
    d = op.derivar_pasivo(pasivo(saldo_actual=0, monto_inicial=1, cupo=None))
    assert d["tiene_cupo"] is False and d["progreso_pct"] == 100


def test_pasivo_clase_y_vigencia():
    d = op.derivar_pasivo(pasivo(es_tarjeta=1, saldo_actual=0))
    assert (d["clase_pasivo"], d["es_tarjeta"], d["vigente"], d["activa"]) == ("tarjeta", True, True, False)
    d = op.derivar_pasivo(pasivo(es_tarjeta=0, saldo_actual=0))
    assert (d["clase_pasivo"], d["es_tarjeta"], d["vigente"], d["activa"]) == ("prestamo", False, False, False)
    assert op.derivar_pasivo(pasivo(es_tarjeta=0, saldo_actual=0.5))["vigente"] is False
    assert op.derivar_pasivo(pasivo(es_tarjeta=0, saldo_actual=1))["vigente"] is True
    assert op.derivar_pasivo(pasivo())["clase_pasivo"] == "prestamo"


def test_derivar_pasivo_trae_la_sugerencia_de_pago_con_su_saldo_y_cuota():
    assert op.derivar_pasivo(pasivo(saldo_actual=80, cuota_mensual=100))["pago"]["cuota"]["monto"] == 80
    assert op.derivar_pasivo(pasivo(saldo_actual=500, cuota_mensual=0))["pago"]["cuota"]["monto"] is None


def test_derivar_inversion_fija_objeto_completo():
    assert op.derivar_inversion(inversion(), HOY) == {
        "id": 1, "nombre": "Inv", "tipo": "fija", "pago": "mensual", "dia_pago": 20, "tasa_ea": 12,
        "fecha_formulario": "2026-08-15",
        "monto_invertido": 1_000_000, "valor_actual": 1_000_000, "capitaliza_default": False, "ganancia": 0,
        "ganancia_pct": 0.0, "texto_tasa": "12,00% EA · 0,95% MV", "proximo_pago": {"texto": "en 5d"},
        "rendimiento_esperado": 9489, "desactualizado": None, "monto_retiro_total": 1_000_000,
        "ganancia_tono": "neutro", "ganancia_signo": "", "accion_principal": "rendimiento",
    }


def test_derivar_inversion_variable_sin_tasa_ni_proximo_pago():
    v = op.derivar_inversion(inversion(tipo="variable", valor_actual=1_200_000, pago="vencimiento", dia_pago=None,
                                       tasa_ea=None, valor_actualizado_en="2026-06-01"), HOY)
    assert v["capitaliza_default"] is True and v["ganancia"] == 200_000 and v["ganancia_pct"] == 20
    assert v["texto_tasa"] is None and v["proximo_pago"] is None and v["rendimiento_esperado"] is None
    assert v["desactualizado"] == TEXTO and v["accion_principal"] == "valor"


def test_texto_tasa_solo_en_fijas_con_tasa():
    assert op.derivar_inversion(inversion(tipo="variable", tasa_ea=12), HOY)["texto_tasa"] is None
    assert op.derivar_inversion(inversion(tasa_ea=0), HOY)["texto_tasa"] is None
    assert op.derivar_inversion(inversion(tasa_ea=12.5), HOY)["texto_tasa"] == "12,50% EA · 0,99% MV"


def test_inversion_desactualizada_solo_si_es_variable_y_vieja():
    viejo, nuevo = "2026-06-01", "2026-08-10"
    assert op.derivar_inversion(inversion(tipo="fija", valor_actualizado_en=viejo), HOY)["desactualizado"] is None
    assert op.derivar_inversion(inversion(tipo="variable", valor_actualizado_en=viejo), HOY)["desactualizado"] == TEXTO
    assert op.derivar_inversion(inversion(tipo="variable", valor_actualizado_en=nuevo), HOY)["desactualizado"] is None
    assert op.derivar_inversion(inversion(tipo="variable"), HOY)["desactualizado"] is None
    assert op.derivar_inversion(inversion(tipo="variable", valor_actualizado_en="2026-07-16"), HOY)["desactualizado"] == TEXTO
    assert op.derivar_inversion(inversion(tipo="variable", valor_actualizado_en="2026-07-17"), HOY)["desactualizado"] is None


def test_proximo_pago_solo_con_pago_mensual_y_dia():
    assert op.derivar_inversion(inversion(pago="vencimiento"), HOY)["proximo_pago"] is None
    assert op.derivar_inversion(inversion(pago="mensual", dia_pago=0), HOY)["proximo_pago"] is None


def test_derivar_activo():
    a = op.derivar_activo({"valor_inicial": 1000, "valor_actual": 1100, "valor_actualizado_en": ""}, D(2026, 8, 1))
    assert a["cambio"] == 100 and a["cambio_pct"] == pytest.approx(10) and a["desactualizado"] is None
    base = {"valor_actual": 1200, "valor_inicial": 1000}
    assert op.derivar_activo({**base, "valor_actualizado_en": "2026-06-01"}, HOY) == {
        **base, "valor_actualizado_en": "2026-06-01", "cambio": 200, "cambio_pct": 20.0, "desactualizado": TEXTO,
        "cambio_tono": "positivo", "cambio_signo": "+", "fecha_formulario": "2026-08-15",
    }
    assert op.derivar_activo({**base, "valor_actualizado_en": "2026-08-01"}, HOY)["desactualizado"] is None
    assert op.derivar_activo(base, HOY)["desactualizado"] is None
    assert op.derivar_activo({"valor_actual": 400, "valor_inicial": 0}, HOY)["cambio_pct"] == 0
    assert op.derivar_activo({"valor_actual": 400, "valor_inicial": 500}, HOY)["cambio"] == -100


def test_derivar_recurrente_mensualiza_segun_la_frecuencia():
    assert op.derivar_recurrente(recurrente(monto=1200, frecuencia="anual"), HOY)["mensual"] == 100
    assert op.derivar_recurrente(recurrente(monto=100, frecuencia="bimestral"), HOY)["mensual"] == 50


def test_cuota_no_aplica_a_las_tarjetas():
    assert op.derivar_pasivo(pasivo(es_tarjeta=0))["modos_disponibles"] == ["cuota", "abono", "liquidar"]
    assert op.derivar_pasivo(pasivo(es_tarjeta=1))["modos_disponibles"] == ["abono", "liquidar"]


@pytest.mark.parametrize("franquicia,archivo", [("Visa", "visa"), ("Mastercard", "mastercard"), ("Amex", "americanexpress")])
def test_tarjeta_deriva_el_icono_de_su_franquicia(franquicia, archivo):
    d = op.derivar_pasivo(pasivo(es_tarjeta=1, franquicia=franquicia))
    assert d["icono_url"] == f"/assets/franquicias/{archivo}.svg"


@pytest.mark.parametrize("es_tarjeta,saldo,modos", [
    (1, 0, ["abono"]), (1, -500, ["abono"]), (0, 0, ["cuota", "abono"]),
])
def test_sin_saldo_no_se_ofrece_liquidar(es_tarjeta, saldo, modos):
    assert op.derivar_pasivo(pasivo(es_tarjeta=es_tarjeta, saldo_actual=saldo))["modos_disponibles"] == modos


def test_derivar_recurrente():
    d = op.derivar_recurrente(recurrente(fecha_inicio="2026-01-15"), D(2026, 8, 1))
    assert d["proximo_pago"] == {"texto": "en 14d"}
    assert d["activo"] is True and d["mensual"] == 100 and "frecuencia_label" not in d
    assert op.derivar_recurrente(recurrente(fecha_inicio="2026-08-01"), D(2026, 8, 1))["proximo_pago"]["texto"] == "hoy"
    pausada = op.derivar_recurrente(recurrente(activo=0), D(2026, 8, 1))
    assert pausada["proximo_pago"] is None and pausada["activo"] is False


@pytest.mark.parametrize("tipo,tono", [("ingreso", "cartera"), ("gasto", "gasto")])
def test_el_tono_mensual_de_un_recurrente_sigue_su_tipo(tipo, tono):
    assert op.derivar_recurrente(recurrente(tipo=tipo), D(2026, 8, 1))["mensual_tono"] == tono


def test_fecha_formulario_es_solo_dia_y_cae_en_hoy_donde_el_formulario_lo_pide():
    assert op.derivar_pasivo(pasivo(fecha_inicio="2026-03-04T10:30"))["fecha_formulario"] == "2026-03-04"
    assert op.derivar_recurrente(recurrente(fecha_inicio=""), HOY)["fecha_formulario"] == ""
    assert op.derivar_inversion(inversion(fecha_inicio="2026-03-04 09:00"), HOY)["fecha_formulario"] == "2026-03-04"
    assert op.derivar_inversion(inversion(fecha_inicio=""), HOY)["fecha_formulario"] == "2026-08-15"
    assert op.derivar_activo({"valor_actual": 1, "valor_inicial": 1, "fecha_adquisicion": ""}, HOY)["fecha_formulario"] == "2026-08-15"
    cobro = op.derivar_cobrar({"saldo_actual": 5, "fecha": "", "fecha_cobro": "2026-09-01T08:00"}, HOY)
    assert (cobro["fecha_formulario"], cobro["fecha_cobro_formulario"]) == ("2026-08-15", "2026-09-01")
