import pytest

from backend.calculos.operaciones.asientos import PREFIJOS_TX, descripcion_tx

from backend.calculos.operaciones.textos import (
    DESCRIPCION_RENDIMIENTO,
    categoria_sugerida,
    con_textos_activo,
    con_textos_inversion,
    con_textos_recurrente,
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


def test_textos_de_activo_con_y_sin_fecha():
    activo = {"nombre": "Moto", "valor_inicial": 1_500_000, "fecha_adquisicion": "2026-03-05"}
    assert con_textos_activo(activo)["textos"] == {
        "compra": "Compra $1.500.000",
        "desde": "Adquirido 05/03/2026",
        "titulo_valor": "Actualizar valor · Moto",
        "titulo_venta": "Vender · Moto",
        "confirmar_eliminar": '¿Eliminar "Moto"?',
    }
    assert con_textos_activo({**activo, "fecha_adquisicion": ""})["textos"]["desde"] is None


def test_textos_de_inversion():
    inv = {"nombre": "CDT", "monto_invertido": 2_000, "fecha_inicio": "2026-01-09"}
    assert con_textos_inversion(inv)["textos"] == {
        "invertido": "Invertido $2.000",
        "desde": "Desde 09/01/2026",
        "titulo_rendimiento": "Registrar rendimiento · CDT",
        "titulo_valor": "Actualizar valor · CDT",
        "titulo_aporte": "Invertir más · CDT",
        "titulo_retiro": "Retirar · CDT",
        "confirmar_eliminar": '¿Eliminar "CDT"?',
    }
    assert con_textos_inversion({**inv, "fecha_inicio": ""})["textos"]["desde"] is None


def test_textos_de_recurrente_segun_estado():
    fila = {"nombre": "Netflix", "frecuencia": "mensual", "monto": 45_000}
    activo = con_textos_recurrente({**fila, "activo": True})["textos"]
    assert activo["detalle"] == "Mensual · $45.000"
    assert (activo["accion_alternar"], activo["aria_alternar"]) == ("Pausar", "Pausar: Netflix")
    assert activo["titulo_registrar"] == "Registrar · Netflix"
    pausado = con_textos_recurrente({**fila, "activo": False})["textos"]
    assert pausado["aria_alternar"] == "Activar: Netflix"
