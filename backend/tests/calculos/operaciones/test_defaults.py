import datetime

from backend.calculos import operaciones

HOY = datetime.date(2026, 7, 1)


def _inv(**kw):
    return {"tipo": "variable", "monto_invertido": 500, "valor_actual": None, "fecha_inicio": "", "tasa_ea": None,
            "pago": None, "dia_pago": None, **kw}


def _inversion(datos, anterior=None, enviados=None):
    return operaciones.completar_inversion(datos, anterior, set(datos) if enviados is None else enviados, HOY)


def test_inversion_nueva_completa_valores():
    d = _inversion(_inv())
    assert d["valor_actual"] == 500 and d["fecha_inicio"] == "2026-07-01" and d["valor_actualizado_en"] == "2026-07-01"


def test_inversion_update_conserva_fecha_si_mismo_valor_y_usa_hoy_si_cambia():
    anterior = _inv(valor_actual=500, valor_actualizado_en="2026-01-05", fecha_inicio="2026-01-01")
    assert _inversion(_inv(fecha_inicio="2026-01-01"), anterior)["valor_actualizado_en"] == "2026-01-05"
    assert _inversion(_inv(valor_actual=600), anterior)["valor_actualizado_en"] == "2026-07-01"
    d = _inversion(_inv(), anterior, {"monto_invertido"})
    assert (d["valor_actual"], d["fecha_inicio"]) == (500, "2026-01-01")


def _activo(**kw):
    return {"valor_inicial": 100, "valor_actual": None, "fecha_adquisicion": "", **kw}


def test_activo_nuevo_y_update():
    d = operaciones.completar_activo(_activo(), None, set(), HOY)
    assert d["valor_actual"] == 100 and d["valor_actualizado_en"] == "2026-07-01"
    anterior = {"valor_inicial": 100, "valor_actual": 130, "valor_actualizado_en": "2026-02-01", "fecha_adquisicion": "2026-01-01"}
    d = operaciones.completar_activo(_activo(), anterior, {"valor_inicial", "valor_actual"}, HOY)
    assert (d["valor_actual"], d["valor_actualizado_en"], d["fecha_adquisicion"]) == (130, "2026-02-01", "2026-01-01")
    d = operaciones.completar_activo(_activo(valor_actual=150), anterior, {"valor_actual"}, HOY)
    assert d["valor_actualizado_en"] == "2026-07-01" and d["fecha_adquisicion"] == "2026-01-01"


def test_activo_con_valor_cero_explicito_lo_conserva():
    assert operaciones.completar_activo(_activo(valor_actual=0), None, {"valor_actual"}, HOY)["valor_actual"] == 0


def _pasivo(**kw):
    return {"clase_pasivo": "prestamo", "saldo_actual": 100, "monto_inicial": 100, "tasa_ea": 0, "cuota_mensual": 10,
            "fecha_inicio": "", "dia_cuota": 5, "cupo": 0, "franquicia": "", **kw}


def test_la_proxima_cuota_sale_del_dia_de_pago():
    def proxima(dia, hoy=HOY):
        return operaciones.completar_pasivo(_pasivo(dia_cuota=dia), None, set(), hoy)["proxima_cuota"]

    assert proxima(1) == "2026-07-01"
    assert proxima(15) == "2026-07-15"
    assert proxima(31, datetime.date(2026, 2, 10)) == "2026-02-28"
    assert proxima(5, datetime.date(2026, 7, 6)) == "2026-08-05"
    assert proxima(None) == ""


def test_editar_sin_cambiar_el_dia_no_mueve_la_fecha():
    anterior = {**_pasivo(dia_cuota=5), "es_tarjeta": 0, "proxima_cuota": "2026-03-05", "fecha_inicio": "2026-01-01"}
    d = operaciones.completar_pasivo(_pasivo(), anterior, {"dia_cuota"}, HOY)
    assert (d["proxima_cuota"], d["fecha_inicio"]) == ("2026-03-05", "2026-01-01")
    assert operaciones.completar_pasivo(_pasivo(dia_cuota=20), anterior, {"dia_cuota"}, HOY)["proxima_cuota"] == "2026-07-20"
    d = operaciones.completar_pasivo(_pasivo(dia_cuota=None), anterior, {"dia_cuota"}, HOY)
    assert (d["dia_cuota"], d["proxima_cuota"]) == (None, "")


def test_categoria_sugerida():
    cats = {"gasto": [{"nombre": "A", "sistema": False}, {"nombre": "Z", "sistema": False}]}
    assert operaciones.textos.categoria_sugerida({"tipo": "gasto", "nombre": "Z"}, cats) == "Z"
    assert operaciones.textos.categoria_sugerida({"tipo": "gasto", "nombre": "Q"}, cats) == "A"


def test_conservar_omitidos():
    assert operaciones.conservar_omitidos({"a": 1, "b": 2, "c": 3}, {"a": 9, "b": 8}, {"b"}) == {"a": 9, "b": 2, "c": 3}
    assert operaciones.conservar_omitidos({"a": 1}, None, set()) == {"a": 1}
