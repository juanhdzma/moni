import pytest

from backend.calculos.base.errores import ErrorDeDominio
from backend.calculos.operaciones.movimientos import (
    aplicar_pago,
    proxima_cuota_tras_pago,
    validar_pago,
)

from ..helpers_calculos import mensaje_de_error, prestamo


def test_validar_pago():
    validar_pago(100, 100)
    validar_pago(100, 0)
    with pytest.raises(ErrorDeDominio, match="no puede superar el saldo actual"):
        validar_pago(100, 101)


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
        fecha="2026-02-01", notas="", registrar_tx=True,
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


def test_validar_pago_liquidar_exige_saldo_cero():
    validar_pago(1000, 0, liquidar=True)
    with pytest.raises(ErrorDeDominio):
        validar_pago(1000, 1, liquidar=True)
    validar_pago(1000, 1)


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


def test_aplicar_pago_ancla_la_cuota_en_el_dia_de_pago_del_pasivo():
    pasivo = _pasivo(proxima_cuota="2026-02-28", dia_cuota=31)
    assert _pago(pasivo).proxima_cuota == "2026-03-31"


def test_pago_con_residuo_flotante_trata_el_saldo_como_pesos_enteros():
    pago = aplicar_pago(
        prestamo(100000.0000001), modo="abono", total_pagado=5000, nuevo_saldo=100000, fecha="2026-01-01", notas="", registrar_tx=True,
    )
    assert pago.saldo_actual == 100000 and pago.intereses == 5000


def test_pagar_el_saldo_con_residuo_flotante_en_abono_deja_cero():
    pago = aplicar_pago(
        prestamo(100000.0000001), modo="abono", total_pagado=100000, nuevo_saldo=0, fecha="2026-01-01", notas="", registrar_tx=True,
    )
    assert pago.saldo_actual == 0 and pago.intereses == 0 and pago.tx["costo"] == 0


def test_pagar_menos_que_el_saldo_en_abono_dejandolo_en_cero_sigue_rechazado():
    with pytest.raises(ErrorDeDominio, match="solo se admite al liquidar"):
        aplicar_pago(prestamo(100000), modo="abono", total_pagado=99000, nuevo_saldo=0, fecha="2026-01-01", notas="", registrar_tx=True)


def test_pago_sin_registrar_tx_no_devuelve_tx():
    assert _pago(_pasivo(), registrar_tx=False).tx is None
    assert _pago(_pasivo(), registrar_tx=True).tx is not None


@pytest.mark.parametrize("saldo,total,modo,ok", [
    (1_000_000, 1_000_000, "abono", True),
    (1_000_000, 999_999, "abono", False),
    (1_000_000, 999_999, "liquidar", True),
    (100.4, 100, "abono", True),
    (100.6, 100, "abono", False),
])
def test_dejar_el_saldo_en_cero_pagando_menos_solo_se_admite_al_liquidar(saldo, total, modo, ok):
    pasivo = _pasivo(saldo_actual=saldo)
    if ok:
        assert _pago(pasivo, total_pagado=total, nuevo_saldo=0, modo=modo).saldo_actual == 0
    else:
        with pytest.raises(ErrorDeDominio, match="solo se admite al liquidar"):
            _pago(pasivo, total_pagado=total, nuevo_saldo=0, modo=modo)


def test_liquidar_pagando_menos_registra_el_perdon_como_costo():
    p = _pago(_pasivo(), total_pagado=999_999, nuevo_saldo=0, modo="liquidar")
    assert p.tx["costo"] == -1
