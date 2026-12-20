import pytest

from backend.calculos.base.errores import ErrorDeDominio
from backend.calculos.operaciones.movimientos import (
    aplicar_adelanto,
    saldo_tras_adelanto,
    validar_adelanto,
)

from ..helpers_calculos import prestamo


def test_validar_adelanto():
    validar_adelanto(True, 100, 150, 50)
    validar_adelanto(True, -100, 0, 80)
    with pytest.raises(ErrorDeDominio, match="Solo las tarjetas"):
        validar_adelanto(False, 100, 150, 50)
    with pytest.raises(ErrorDeDominio, match="no puede ser menor"):
        validar_adelanto(True, 100, 99, 1)
    with pytest.raises(ErrorDeDominio, match="al menos lo que recibes"):
        validar_adelanto(True, 100, 149, 50)


def test_saldo_tras_adelanto():
    assert saldo_tras_adelanto(1_000_000, None, 890_000) == 110_000
    assert saldo_tras_adelanto(None, 5, None) == 5
    with pytest.raises(ErrorDeDominio):
        saldo_tras_adelanto(0, None, 1)


def _tarjeta(saldo):
    return {"nombre": "T", "es_tarjeta": 1, "saldo_actual": saldo, "cupo": 1_000_000}


def test_aplicar_adelanto_calcula_saldo_comision_y_tx():
    a = aplicar_adelanto(
        _tarjeta(100000.4), monto=50000, nuevo_saldo=152000, disponible_nuevo=None,
        registrar_tx=True, fecha="2026-02-01", notas="n",
    )
    assert a.saldo_actual == 152000
    assert a.tx["monto"] == 50000 and a.tx["costo"] == 2000 and a.tx["fecha"] == "2026-02-01" and a.tx["notas"] == "n"


def test_aplicar_adelanto_deriva_el_saldo_del_disponible_y_omite_tx():
    a = aplicar_adelanto(
        _tarjeta(0), monto=100000, nuevo_saldo=None, disponible_nuevo=890000,
        registrar_tx=False, fecha="2026-02-01", notas="",
    )
    assert a.saldo_actual == 110000 and a.tx is None


def test_aplicar_adelanto_rechaza_prestamos_y_saldos_que_no_suben():
    with pytest.raises(ErrorDeDominio, match="Solo las tarjetas"):
        aplicar_adelanto(
            prestamo(100), monto=10, nuevo_saldo=200, disponible_nuevo=None, registrar_tx=True, fecha="f", notas="",
        )
    with pytest.raises(ErrorDeDominio, match="al menos lo que recibes"):
        aplicar_adelanto(
            _tarjeta(100), monto=50, nuevo_saldo=149, disponible_nuevo=None, registrar_tx=True, fecha="f", notas="",
        )
