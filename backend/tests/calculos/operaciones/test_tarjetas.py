import pytest

from backend.calculos.base.errores import ErrorDeDominio
from backend.calculos.operaciones import asientos, movimientos, tarjetas
from backend.calculos.base.fechas import fecha_o_hoy
from backend.calculos.operaciones.resumenes import con_categoria_sugerida


def _tx(tipo="gasto", tarjeta_id=1, monto=100):
    return {"tipo": tipo, "tarjeta_id": tarjeta_id, "monto": monto}


def test_delta_saldo_tarjeta():
    assert tarjetas.delta_saldo_tarjeta(_tx()) == 100
    assert tarjetas.delta_saldo_tarjeta(_tx(), deshacer=True) == -100
    assert tarjetas.delta_saldo_tarjeta(_tx(tipo="ingreso")) == 0
    assert tarjetas.delta_saldo_tarjeta(_tx(tarjeta_id=None)) == 0


def test_saldo_tras_delta_redondea():
    assert tarjetas.saldo_tras_delta({"id": 1, "es_tarjeta": 1, "saldo_actual": 0.1}, 0.2) == 0


def test_asiento_adelanto_tarjeta():
    tx = asientos.tx_adelanto_tarjeta("Visa", 50, "2026-01-01", "n", 0)
    assert tx["tipo"] == "ingreso" and tx["monto"] == 50 and "Visa" in tx["descripcion"]


def test_alternar_activo():
    assert movimientos.alternar_activo({"activo": 1}) is False
    assert movimientos.alternar_activo({"activo": 0}) is True


def test_fecha_o_hoy():
    assert fecha_o_hoy("2026-01-01") == "2026-01-01"
    assert len(fecha_o_hoy(None)) == 10


def test_con_categoria_sugerida_usa_la_primera_si_no_hay_homonima():
    cats = {"gasto": [{"nombre": "Z", "sistema": False}]}
    assert con_categoria_sugerida({"tipo": "gasto", "nombre": "Q"}, cats)["categoria_sugerida"] == "Z"


def test_validar_tarjeta_exige_una_tarjeta_existente():
    tarjetas.validar_tarjeta({"es_tarjeta": 1})
    for mala in (None, {"es_tarjeta": 0}):
        with pytest.raises(ErrorDeDominio):
            tarjetas.validar_tarjeta(mala)


def test_mensaje_de_error_de_tarjeta():
    for mala in (None, {"es_tarjeta": 0}, {"es_tarjeta": 1, "eliminado": 1}):
        with pytest.raises(ErrorDeDominio) as e:
            tarjetas.validar_tarjeta(mala)
        assert str(e.value) == "La tarjeta indicada no existe" and e.value.status == 400


def test_saldo_tras_delta_suma_el_delta():
    tarjeta = {"id": 1, "es_tarjeta": 1, "saldo_actual": 1000}
    assert tarjetas.saldo_tras_delta(tarjeta, 250) == 1250
    assert tarjetas.saldo_tras_delta(tarjeta, -250) == 750
