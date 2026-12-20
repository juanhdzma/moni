import pytest

from backend.calculos.operaciones import movimientos

from backend.calculos.catalogo.constantes import SALDO_MINIMO
from backend.calculos.operaciones.movimientos import (
    costo_tras_editar,
    validar_adelanto,
    validar_cambio_de_tipo,
    validar_pago,
    validar_retiro,
    invertido_tras_retiro,
    preview_aporte,
    saldo_tras_adelanto,
    tx_credito_recibido,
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


def test_preview_aporte_suma_el_monto_al_valor_actual():
    assert preview_aporte(1000, 250.5)["nuevo_valor_estimado"] == 1250.5
    assert preview_aporte(1000, 0) is None


def test_tx_credito_recibido_usa_el_monto_inicial():
    tx = tx_credito_recibido({"nombre": "X", "fecha_inicio": "2026-01-01", "monto_inicial": 900, "saldo_actual": 700})
    assert tx["monto"] == 900 and tx["descripcion"] == "Crédito · X" and tx["fecha"] == "2026-01-01"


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


def test_mensajes_exactos_de_validaciones():
    assert mensaje_de_error(validar_pago, 100, 101) == ("El saldo después del pago no puede superar el saldo actual", 400)
    assert mensaje_de_error(validar_pago, 100, 5, True) == ("Para liquidar, el saldo después del pago debe ser 0", 400)
    assert mensaje_de_error(validar_adelanto, False, 1, 2, 1) == ("Solo las tarjetas admiten adelantos", 400)
    assert mensaje_de_error(validar_adelanto, True, 100, 99, 1) == ("El saldo después del adelanto no puede ser menor al saldo actual", 400)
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


def test_tx_credito_recibido_completa():
    d = {"nombre": "Banco", "fecha_inicio": "2026-01-02", "monto_inicial": 5000, "saldo_actual": 700}
    assert tx_credito_recibido(d) == {
        "fecha": "2026-01-02", "tipo": "ingreso", "categoria": "Crédito recibido",
        "descripcion": "Crédito · Banco", "monto": 5000, "notas": "",
    }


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


def test_venta_registra_tx_solo_con_el_flag_y_siempre_borra():
    activo = {"nombre": "Moto"}
    con = movimientos.aplicar_venta(activo, 8_000_000, "2026-06-05", "n", True)
    sin = movimientos.aplicar_venta(activo, 8_000_000, "2026-06-05", "n", False)
    assert con.tx["monto"] == 8_000_000 and con.borrar and con.cambios == {}
    assert sin.tx is None and sin.borrar
