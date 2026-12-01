import pytest

from backend.calculos.operaciones.cartera import resumen_cartera
from backend.calculos.operaciones.intro import armar_intro

from ..helpers_calculos import tx


@pytest.mark.parametrize("base,tono", [(10, "cartera"), (0, "cartera"), (-0.5, "pasivos")])
def test_tono_del_saldo_en_cartera(base, tono):
    r = resumen_cartera([], [{"base": base}])
    assert (r["saldo"], r["tono"], r["registrada"]) == (base, tono, True)


def _estado(**kw):
    vacio = {t: [] for t in ("transacciones", "pasivos", "inversiones", "activos", "recurrentes", "por_cobrar", "cartera")}
    return {**vacio, **kw}


def _cartera(estado):
    return armar_intro(estado)["pasos"][0]["items"]


def test_la_intro_muestra_el_saldo_de_cartera_con_movimientos_y_base():
    estado = _estado(transacciones=[tx("ingreso", "Salario", 1_000)], cartera=[{"base": 500}])
    assert _cartera(estado) == [{"id": 1, "nombre": "Efectivo y cuentas", "valor": "$1.500"}]
    assert _cartera(_estado(transacciones=[tx("ingreso", "Salario", 1_000)])) == []


def test_la_intro_numera_los_pasos_desde_uno():
    assert [p["contador"] for p in armar_intro(_estado())["pasos"]] == [f"Paso {n} de 6" for n in range(1, 7)]
