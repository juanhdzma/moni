import pytest

from backend.calculos.operaciones.textos import (
    DESCRIPCION_RENDIMIENTO,
    PREFIJOS_TX,
    categoria_sugerida,
    descripcion_tx,
    texto_estimado_aporte,
)


def test_descripcion_rendimiento_es_el_contrato_de_un_solo_lado():
    assert DESCRIPCION_RENDIMIENTO == (
        "Un rendimiento cuenta de un solo lado: si capitaliza sube valor_actual sin transacción; "
        "si se paga, es un ingreso y el valor no cambia."
    )


@pytest.mark.parametrize("prefijo,texto", [
    ("inversion_nueva", "Nueva inversión"), ("aporte", "Aporte"), ("rendimiento", "Rendimiento"),
    ("retiro_total", "Retiro total"), ("retiro_parcial", "Retiro parcial"), ("compra", "Compra"), ("venta", "Venta"),
])
def test_descripcion_tx_une_prefijo_y_nombre(prefijo, texto):
    assert PREFIJOS_TX[prefijo] == texto
    assert descripcion_tx(prefijo, "CDT") == f"{texto} · CDT"


def test_texto_estimado_aporte():
    assert texto_estimado_aporte(1_234_567) == "Estimado: $1.234.567. Ajusta si el mercado se movió."
    assert texto_estimado_aporte(0) == "Estimado: $0. Ajusta si el mercado se movió."


CATEGORIAS = {
    "gasto": [{"nombre": "Otros", "sistema": False}, {"nombre": "Comida", "sistema": False}],
    "ingreso": [{"nombre": "Extra", "sistema": False}, {"nombre": "Salario", "sistema": False}],
}


def test_categoria_sugerida_usa_el_nombre_si_existe_y_si_no_la_primera():
    assert categoria_sugerida({"tipo": "gasto", "nombre": "Comida"}, CATEGORIAS) == "Comida"
    assert categoria_sugerida({"tipo": "gasto", "nombre": "Netflix"}, CATEGORIAS) == "Otros"
    assert categoria_sugerida({"tipo": "ingreso", "nombre": "Comida"}, CATEGORIAS) == "Extra"
    assert categoria_sugerida({"tipo": "gasto", "nombre": "Q"}, {"gasto": [{"nombre": "Inversión", "sistema": True}]}) == ""
