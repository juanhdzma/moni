from backend.calculos.operaciones.textos_filas import (
    con_textos_activo,
    con_textos_inversion,
    con_textos_recurrente,
)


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
    fila = {"nombre": "Netflix", "frecuencia_label": "Mensual", "monto": 45_000}
    activo = con_textos_recurrente({**fila, "activo": True})["textos"]
    assert activo["detalle"] == "Mensual · $45.000"
    assert (activo["accion_alternar"], activo["aria_alternar"]) == ("Pausar", "Pausar: Netflix")
    assert activo["titulo_registrar"] == "Registrar · Netflix"
    pausado = con_textos_recurrente({**fila, "activo": False})["textos"]
    assert pausado["aria_alternar"] == "Activar: Netflix"
