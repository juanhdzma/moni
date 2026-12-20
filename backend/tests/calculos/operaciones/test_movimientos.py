import pytest

from backend.calculos.base.errores import ErrorDeDominio
from backend.calculos.catalogo.constantes import SALDO_MINIMO
from backend.calculos.operaciones.movimientos import (
    aplicar_pago,
    saldo_tras_adelanto,
    tx_credito_recibido,
    proxima_cuota_tras_pago,
    sumar_un_mes,
    costo_tras_editar,
    validar_adelanto,
    validar_cambio_de_tipo,
    validar_pago,
    validar_retiro,
    invertido_tras_retiro,
    valor_estimado_tras_aporte,
)

from ..helpers_calculos import mensaje_de_error


def test_retiro_parcial_prorratea_invertido():
    assert invertido_tras_retiro(1000, 800, 250) == 600.0


def test_retiro_parcial_redondeo_en_borde_medio_peso():
    assert invertido_tras_retiro(1000, 5, 500) == 3.0
    assert invertido_tras_retiro(1000, 7, 500) == 4.0


@pytest.mark.parametrize("tipo,valor,monto,saldo,mensaje", [
    ("total", 1000, 1001, None, "El monto retirado no puede superar el valor actual"),
    ("parcial", 1000, 1001, 0, "El monto retirado no puede superar el valor actual"),
    ("parcial", 0, 10, 0, "El monto retirado no puede superar el valor actual"),
    ("parcial", 1000, 250, None, "Ingresa el saldo que queda en el fondo"),
    ("parcial", 1000, 999, SALDO_MINIMO - 0.01, "Para retirar todo el valor usa el retiro total"),
    ("parcial", 1000, 500, 501, "El monto retirado más el saldo que queda no puede superar el valor actual"),
])
def test_cada_retiro_invalido_responde_422(tipo, valor, monto, saldo, mensaje):
    assert mensaje_de_error(validar_retiro, valor, tipo, monto, saldo) == (mensaje, 422)


def test_retiro_parcial_admite_dejar_exactamente_el_saldo_minimo():
    validar_retiro(1000, "parcial", 999, SALDO_MINIMO)


def test_valor_estimado_tras_aporte():
    assert valor_estimado_tras_aporte(1000, 250.5) == 1250.5


def test_validar_pago():
    validar_pago(100, 100)
    validar_pago(100, 0)
    with pytest.raises(ErrorDeDominio, match="no puede superar el saldo actual"):
        validar_pago(100, 101)


def test_validar_adelanto():
    validar_adelanto(True, 100, 150, 50)
    validar_adelanto(True, -100, 0, 80)
    with pytest.raises(ErrorDeDominio, match="Solo las tarjetas"):
        validar_adelanto(False, 100, 150, 50)
    with pytest.raises(ErrorDeDominio, match="no puede ser menor"):
        validar_adelanto(True, 100, 99, 1)
    with pytest.raises(ErrorDeDominio, match="al menos lo que recibes"):
        validar_adelanto(True, 100, 149, 50)


def test_sumar_un_mes_recorta_fin_de_mes():
    assert sumar_un_mes("2025-01-31") == "2025-02-28"
    assert sumar_un_mes("2024-01-31") == "2024-02-29"
    assert sumar_un_mes("2025-12-15") == "2026-01-15"
    assert sumar_un_mes("2025-03-10T08:30") == "2025-04-10"


def test_proxima_cuota_tras_pago():
    assert proxima_cuota_tras_pago(True, "2025-01-31", 50, True) is None
    assert proxima_cuota_tras_pago(False, None, 50, True) is None
    assert proxima_cuota_tras_pago(False, "", 50, True) is None
    assert proxima_cuota_tras_pago(False, "2025-01-31", 0, True) == ""
    assert proxima_cuota_tras_pago(False, "2025-01-31", 0, False) == ""
    assert proxima_cuota_tras_pago(False, "2025-01-31", 50, True) == "2025-02-28"
    assert proxima_cuota_tras_pago(False, "2025-01-31", 50, False) is None


def _pasivo(**kw):
    return {"nombre": "Credito", "saldo_actual": 1_000_000, "es_tarjeta": 0, "proxima_cuota": "2026-01-31", **kw}


def _pago(pasivo, **kw):
    base = dict(
        total_pagado=100_000, nuevo_saldo=920_000, modo="cuota",
        fecha="2026-02-01", notas="",
    )
    return aplicar_pago(pasivo, **{**base, **kw})


def test_aplicar_pago_deriva_intereses_cuota_y_tx():
    p = _pago(_pasivo())
    assert (p.saldo_actual, p.intereses, p.proxima_cuota) == (920_000, 20_000, "2026-02-28")
    assert p.tx["descripcion"] == "Cuota · Credito (capital $80.000, intereses $20.000)"
    assert p.tx["monto"] == 100_000 and p.tx["tipo"] == "transfer"


def test_aplicar_pago_sin_avanzar_no_mueve_la_fecha_y_los_intereses_nunca_son_negativos():
    p = _pago(_pasivo(), total_pagado=50_000, modo="abono")
    assert (p.intereses, p.proxima_cuota) == (0, None)


def test_solo_la_tarjeta_puede_quedar_a_favor():
    assert _pago(_pasivo(es_tarjeta=1), total_pagado=1_000_005, nuevo_saldo=-5, modo="abono").saldo_actual == -5
    with pytest.raises(ErrorDeDominio):
        _pago(_pasivo(), total_pagado=1_000_005, nuevo_saldo=-5)


def test_aplicar_pago_rechaza_subir_el_saldo():
    with pytest.raises(ErrorDeDominio):
        _pago(_pasivo(), nuevo_saldo=1_100_000)


def test_saldo_tras_adelanto():
    assert saldo_tras_adelanto(1_000_000, None, 890_000) == 110_000
    assert saldo_tras_adelanto(None, 5, None) == 5
    with pytest.raises(ErrorDeDominio):
        saldo_tras_adelanto(0, None, 1)


def test_tx_credito_recibido_cae_al_saldo_sin_monto_inicial():
    tx = tx_credito_recibido({"nombre": "X", "fecha_inicio": "2026-01-01", "monto_inicial": 0, "saldo_actual": 700})
    assert tx["monto"] == 700 and tx["descripcion"] == "Crédito · X" and tx["fecha"] == "2026-01-01"


def test_sumar_un_mes_con_fecha_invalida_es_error_de_dominio():
    for mala in ["", "nope", "2026-13-45"]:
        with pytest.raises(ErrorDeDominio):
            sumar_un_mes(mala)


def test_validar_pago_liquidar_exige_saldo_cero():
    validar_pago(1000, 0, liquidar=True)
    with pytest.raises(ErrorDeDominio):
        validar_pago(1000, 1, liquidar=True)
    validar_pago(1000, 1)


def test_el_rendimiento_capitalizado_redondea_el_residuo_de_la_base_legacy():
    from backend.calculos.operaciones.movimientos import aplicar_rendimiento

    inv = {"nombre": "X", "valor_actual": 1000.0000000001}
    cambio = aplicar_rendimiento(inv, 10, "2026-01-01", "", True, False)
    assert cambio.cambios["valor_actual"] == 1010.0


def test_el_aporte_sin_nuevo_valor_redondea_el_estimado():
    from backend.calculos.operaciones.movimientos import aplicar_aporte

    inv = {"nombre": "X", "valor_actual": 999.9999999999, "monto_invertido": 500.0000000001}
    cambio = aplicar_aporte(inv, 10, None, "2026-01-01", "", False)
    assert cambio.cambios["valor_actual"] == 1010.0 and cambio.cambios["monto_invertido"] == 510.0


def test_parse_clave_invalida_es_error_de_dominio():
    from backend.calculos.operaciones.proximas import parse_clave

    with pytest.raises(ErrorDeDominio):
        parse_clave("mal")


def test_mensajes_exactos_de_validaciones():
    assert mensaje_de_error(validar_pago, 100, 101) == ("El saldo después del pago no puede superar el saldo actual", 400)
    assert mensaje_de_error(validar_pago, 100, 5, True) == ("Para liquidar, el saldo después del pago debe ser 0", 400)
    assert mensaje_de_error(validar_adelanto, False, 1, 2, 1) == ("Solo las tarjetas admiten adelantos", 400)
    assert mensaje_de_error(validar_adelanto, True, 100, 99, 1) == ("El saldo después del adelanto no puede ser menor al saldo actual", 400)
    assert mensaje_de_error(sumar_un_mes, "nope") == ("Fecha inválida: nope", 400)
    assert mensaje_de_error(saldo_tras_adelanto, None, None, 5) == ("La tarjeta no tiene cupo definido", 400)
    assert mensaje_de_error(validar_cambio_de_tipo, True, False, True) == (
        "No se puede cambiar el tipo de un pasivo que tiene movimientos ligados", 400,
    )


def test_validar_cambio_de_tipo_solo_falla_si_cambia_y_hay_tx():
    validar_cambio_de_tipo(True, True, True)
    validar_cambio_de_tipo(False, False, True)
    validar_cambio_de_tipo(True, False, False)
    validar_cambio_de_tipo(False, True, False)
    assert mensaje_de_error(validar_cambio_de_tipo, False, True, True)[1] == 400


def test_el_capital_nunca_baja_del_saldo_minimo():
    assert invertido_tras_retiro(1, 100, 1) == SALDO_MINIMO
    assert invertido_tras_retiro(1, 100, 0.5) == 50.0


def test_aplicar_pago_con_saldo_residual_de_un_peso_no_liquida_la_cuota():
    p = _pago(_pasivo(), total_pagado=999_999, nuevo_saldo=1)
    assert p.saldo_actual == 1 and p.proxima_cuota == "2026-02-28"
    assert _pago(_pasivo(), total_pagado=1_000_000, nuevo_saldo=0).proxima_cuota == ""


def test_aplicar_pago_de_tarjeta_no_toca_la_fecha_y_deja_la_tx_exacta():
    p = _pago(_pasivo(es_tarjeta=1), notas="n", modo="abono")
    assert p.proxima_cuota is None
    assert p.tx == {
        "fecha": "2026-02-01", "tipo": "transfer", "categoria": "Pago pasivo",
        "descripcion": "Abono · Credito (capital $80.000, intereses $20.000)", "monto": 100_000, "notas": "n", "costo": 20_000,
    }


def test_aplicar_pago_redondea_saldo_e_intereses():
    p = _pago(_pasivo(), nuevo_saldo=920_000.4, total_pagado=80_010.1)
    assert (p.saldo_actual, p.intereses) == (920_000.0, 11.0)


def test_tx_credito_recibido_completa():
    d = {"nombre": "Banco", "fecha_inicio": "2026-01-02", "monto_inicial": 5000, "saldo_actual": 700}
    assert tx_credito_recibido(d) == {
        "fecha": "2026-01-02", "tipo": "ingreso", "categoria": "Crédito recibido",
        "descripcion": "Crédito · Banco", "monto": 5000, "notas": "",
    }


def test_aplicar_pago_propaga_la_bandera_liquidar():
    assert _pago(_pasivo(), total_pagado=1_000_000, nuevo_saldo=0, modo="liquidar").saldo_actual == 0
    assert mensaje_de_error(_pago, _pasivo(), nuevo_saldo=5, modo="liquidar")[0] == "Para liquidar, el saldo después del pago debe ser 0"
    assert _pago(_pasivo(), nuevo_saldo=5).saldo_actual == 5


def test_la_cuota_avanza_anclada_en_el_dia_de_pago():
    fecha = "2026-01-31"
    for esperada in ("2026-02-28", "2026-03-31", "2026-04-30", "2026-05-31"):
        fecha = proxima_cuota_tras_pago(False, fecha, 50, True, 31)
        assert fecha == esperada


def test_el_pago_guarda_como_costo_lo_que_baja_el_patrimonio():
    assert _pago(_pasivo()).tx["costo"] == 20_000
    assert _pago(_pasivo(), total_pagado=50_000).tx["costo"] == -30_000
    assert _pago(_pasivo(), total_pagado=80_000).tx["costo"] == 0
    with pytest.raises(ErrorDeDominio, match="no tienen cuota"):
        _pago(_pasivo(es_tarjeta=1))


def test_editar_un_movimiento_conserva_el_costo_solo_si_no_cambia_de_naturaleza():
    anterior = {"tipo": "transfer", "categoria": "Pago pasivo", "monto": 100, "costo": 20}
    assert costo_tras_editar(anterior, dict(anterior)) == 20
    assert costo_tras_editar(anterior, {"tipo": "gasto", "categoria": "Otros"}) == 0


@pytest.mark.parametrize(
    "tipo, categoria, esperado",
    [("transfer", "Pago pasivo", -70), ("ingreso", "Avance de tarjeta", 110), ("gasto", "Otros", 20)],
)
def test_editar_el_monto_ajusta_el_costo_de_pagos_y_adelantos(tipo, categoria, esperado):
    anterior = {"tipo": tipo, "categoria": categoria, "monto": 100, "costo": 20}
    assert costo_tras_editar(anterior, {**anterior, "monto": 10}) == esperado


def test_aplicar_pago_ancla_la_cuota_en_el_dia_de_pago_del_pasivo():
    pasivo = _pasivo(proxima_cuota="2026-02-28", dia_cuota=31)
    assert _pago(pasivo).proxima_cuota == "2026-03-31"
