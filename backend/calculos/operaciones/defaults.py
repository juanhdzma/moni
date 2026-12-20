from ..base.errores import ErrorDeDominio
from ..catalogo.categorias import categorias_manuales
from ..catalogo.constantes import SALDO_SOBRE_PRESTADO, TIPOS_TX_EDITABLES, con_clase, es_clase_tarjeta, tiene_saldo
from .finanzas import proxima_fecha_del_dia
from .movimientos import validar_saldo_negativo


TASA_REQUERIDA = "Ingresa la tasa de rendimiento"
DIA_PAGO_REQUERIDO = "Ingresa el día del mes en que paga"
TIPO_TX_NO_PERMITIDO = "Solo puedes registrar ingresos y gastos"
CATEGORIA_TX_NO_PERMITIDA = "Elige una de las categorías disponibles"


def conservar_omitidos(datos: dict, anterior: dict | None, enviados: set) -> dict:
    if anterior is None:
        return datos
    return {k: v if k in enviados or k not in anterior else anterior[k] for k, v in datos.items()}


def _valor_actualizado_en(datos: dict, anterior: dict | None, fecha_base: str, hoy: str) -> str:
    if anterior is None:
        return fecha_base
    if anterior["valor_actual"] == datos["valor_actual"]:
        return anterior["valor_actualizado_en"]
    return hoy


def completar_inversion(datos: dict, anterior: dict | None, enviados: set, hoy) -> dict:
    datos = conservar_omitidos(datos, anterior, enviados)
    if datos["valor_actual"] is None:
        datos["valor_actual"] = anterior["valor_actual"] if anterior else datos["monto_invertido"]
    datos["fecha_inicio"] = datos["fecha_inicio"] or (anterior or {}).get("fecha_inicio") or hoy.isoformat()
    datos["tasa_ea"] = datos["tasa_ea"] or None
    if datos["tipo"] != "fija":
        datos["tasa_ea"] = datos["pago"] = None
    elif datos["tasa_ea"] is None:
        raise ErrorDeDominio(TASA_REQUERIDA, 422)
    if datos["pago"] != "mensual":
        datos["dia_pago"] = None
    elif not datos["dia_pago"]:
        raise ErrorDeDominio(DIA_PAGO_REQUERIDO, 422)
    datos["valor_actualizado_en"] = _valor_actualizado_en(datos, anterior, datos["fecha_inicio"], hoy.isoformat())
    return datos


def completar_activo(datos: dict, anterior: dict | None, enviados: set, hoy) -> dict:
    datos = conservar_omitidos(datos, anterior, enviados)
    if datos["valor_actual"] is None:
        datos["valor_actual"] = anterior["valor_actual"] if anterior else datos["valor_inicial"]
    datos["fecha_adquisicion"] = datos["fecha_adquisicion"] or (anterior or {}).get("fecha_adquisicion") or hoy.isoformat()
    datos["valor_actualizado_en"] = _valor_actualizado_en(datos, anterior, datos["fecha_adquisicion"], hoy.isoformat())
    return datos


def _proxima_cuota(datos: dict, anterior: dict | None, hoy) -> str:
    dia = datos["dia_cuota"]
    if not dia or not tiene_saldo(datos):
        return ""
    if anterior and anterior["dia_cuota"] == dia and anterior["proxima_cuota"]:
        return anterior["proxima_cuota"]
    return proxima_fecha_del_dia(dia, hoy).isoformat()


def completar_pasivo(datos: dict, anterior: dict | None, enviados: set, hoy) -> dict:
    if anterior is not None:
        anterior = con_clase(anterior)
    datos = conservar_omitidos(datos, anterior, enviados)
    datos["es_tarjeta"] = es_clase_tarjeta(datos["clase_pasivo"])
    if datos["es_tarjeta"]:
        datos.update(monto_inicial=0, tasa_ea=0, cuota_mensual=0, fecha_inicio="", proxima_cuota="", dia_cuota=None)
        return datos
    validar_saldo_negativo(False, datos["saldo_actual"])
    datos.update(cupo=0, franquicia="")
    datos["monto_inicial"] = datos["monto_inicial"] or (anterior or {}).get("monto_inicial") or datos["saldo_actual"]
    datos["fecha_inicio"] = datos["fecha_inicio"] or (anterior or {}).get("fecha_inicio") or hoy.isoformat()
    datos["proxima_cuota"] = _proxima_cuota(datos, anterior, hoy)
    return datos


def completar_cobrar(datos: dict, anterior: dict | None, enviados: set, hoy) -> dict:
    datos = conservar_omitidos(datos, anterior, enviados)
    if datos["saldo_actual"] is None:
        datos["saldo_actual"] = anterior["saldo_actual"] if anterior else datos["monto_prestado"]
    if datos["saldo_actual"] > datos["monto_prestado"]:
        raise ErrorDeDominio(SALDO_SOBRE_PRESTADO, 422)
    datos["fecha"] = datos["fecha"] or (anterior or {}).get("fecha") or hoy.isoformat()
    return datos


def completar_recurrente(datos: dict, anterior: dict | None, enviados: set, hoy) -> dict:
    datos = conservar_omitidos(datos, anterior, enviados)
    datos["fecha_inicio"] = datos["fecha_inicio"] or (anterior or {}).get("fecha_inicio") or hoy.isoformat()
    return datos


def completar_tx(datos: dict, anterior: dict, enviados: set) -> dict:
    datos = conservar_omitidos(datos, anterior, enviados)
    datos["fecha"] = datos["fecha"] or anterior["fecha"]
    return datos


def validar_tx_manual(tipo: str, categoria: str, categorias: dict, anterior: dict | None = None) -> None:
    if anterior and (anterior["tipo"], anterior["categoria"]) == (tipo, categoria):
        return
    if tipo not in TIPOS_TX_EDITABLES:
        raise ErrorDeDominio(TIPO_TX_NO_PERMITIDO, 422)
    if categoria not in categorias_manuales(categorias, tipo):
        raise ErrorDeDominio(CATEGORIA_TX_NO_PERMITIDA, 422)
