import datetime

from ..base.fechas import parse_fecha, solo_fecha, texto_dias_corto
from ..catalogo.constantes import DIAS_DESACTUALIZADO, TEXTO_DESACTUALIZADO, con_clase, icono_url, tiene_saldo
from ..base.formato import con_variacion, porcentaje_texto
from ..base.numeros import porcentaje
from .finanzas import ea_a_mv, proxima_fecha_del_dia, rendimiento_esperado
from .sugerencias_pago import modos_disponibles, sugerencia_pago
from .frecuencias import proxima_fecha_recurrente, to_mensual


def _nivel(valor: float, alto: float, medio: float) -> str:
    return "alto" if valor >= alto else "medio" if valor >= medio else "bajo"


TONO_PROGRESO = {"alto": "positivo", "medio": "alerta", "bajo": "negativo"}
TONO_USO = {"alto": "negativo", "medio": "alerta", "bajo": "positivo"}


def _proximo_pago(fecha: datetime.date, hoy: datetime.date) -> dict:
    return {"texto": texto_dias_corto((fecha - hoy).days)}


def es_desactualizado(fecha: str | None, hoy: datetime.date, dias: int = DIAS_DESACTUALIZADO) -> bool:
    d = parse_fecha(fecha) if fecha else None
    return d is not None and (hoy - d).days >= dias


def inversion_desactualizada(inv: dict, hoy: datetime.date) -> bool:
    return inv.get("tipo") == "variable" and es_desactualizado(inv.get("valor_actualizado_en"), hoy)


TEXTO_PRECIOS_DESACTUALIZADOS = "(precios sin actualizar)"


def alertas(activos: list, inversiones: list, hoy: datetime.date) -> dict:
    desactualizado = any(es_desactualizado(a.get("valor_actualizado_en"), hoy) for a in activos) or any(
        inversion_desactualizada(i, hoy) for i in inversiones
    )
    return {"activos": desactualizado, "texto_activos": TEXTO_PRECIOS_DESACTUALIZADOS}


def es_vigente(fila: dict) -> bool:
    return bool(fila.get("es_tarjeta")) or tiene_saldo(fila)


def derivar_pasivo(fila: dict) -> dict:
    saldo = fila["saldo_actual"]
    inicial = fila["monto_inicial"]
    cupo = fila.get("cupo") or 0
    uso = min(100, max(0, saldo / cupo * 100)) if cupo > 0 else 0
    progreso = min(100, max(0, (1 - saldo / inicial) * 100)) if inicial > 0 else 0
    return {
        **con_clase(fila),
        "fecha_formulario": solo_fecha(fila.get("fecha_inicio")),
        "activa": tiene_saldo(fila),
        "vigente": es_vigente(fila),
        "progreso_pct": progreso,
        "tono_progreso": TONO_PROGRESO[_nivel(progreso, 75, 40)],
        "tiene_cupo": cupo > 0,
        "uso_pct": uso,
        "tono_uso": TONO_USO[_nivel(uso, 90, 60)],
        "pago": sugerencia_pago(saldo, fila["cuota_mensual"]),
        "modos_disponibles": modos_disponibles(bool(fila.get("es_tarjeta")), tiene_saldo(fila)),
        "icono_url": icono_url(fila.get("franquicia")),
    }


def derivar_inversion(fila: dict, hoy: datetime.date) -> dict:
    ganancia = fila["valor_actual"] - fila["monto_invertido"]
    tasa = fila.get("tasa_ea")
    fija = fila["tipo"] == "fija"
    dia = fila.get("dia_pago")
    tasa_mv = ea_a_mv(tasa) if fija and tasa else None
    return con_variacion({
        **fila,
        "fecha_formulario": solo_fecha(fila.get("fecha_inicio"), hoy.isoformat()),
        "capitaliza_default": fila.get("pago") == "vencimiento",
        "accion_principal": "rendimiento" if fija else "valor",
        "ganancia": ganancia,
        "ganancia_pct": porcentaje(ganancia, fila["monto_invertido"]),
        "texto_tasa": None if tasa_mv is None else f"{porcentaje_texto(tasa, 2)}% EA · {porcentaje_texto(tasa_mv, 2)}% MV",
        "proximo_pago": _proximo_pago(proxima_fecha_del_dia(dia, hoy), hoy) if fila.get("pago") == "mensual" and dia else None,
        "rendimiento_esperado": rendimiento_esperado(fila),
        "desactualizado": TEXTO_DESACTUALIZADO if inversion_desactualizada(fila, hoy) else None,
        "monto_retiro_total": fila["valor_actual"],
    }, "ganancia")


def derivar_activo(fila: dict, hoy: datetime.date) -> dict:
    cambio = fila["valor_actual"] - fila["valor_inicial"]
    return con_variacion({
        **fila,
        "fecha_formulario": solo_fecha(fila.get("fecha_adquisicion"), hoy.isoformat()),
        "cambio": cambio,
        "cambio_pct": porcentaje(cambio, fila["valor_inicial"]),
        "desactualizado": TEXTO_DESACTUALIZADO if es_desactualizado(fila.get("valor_actualizado_en"), hoy) else None,
    }, "cambio")


def derivar_recurrente(fila: dict, hoy: datetime.date) -> dict:
    activo = bool(fila["activo"])
    prox = proxima_fecha_recurrente(fila["fecha_inicio"], fila["frecuencia"], hoy) if activo else None
    return {
        **fila,
        "activo": activo,
        "fecha_formulario": solo_fecha(fila.get("fecha_inicio")),
        "mensual": to_mensual(fila["monto"], fila["frecuencia"]),
        "mensual_tono": "cartera" if fila["tipo"] == "ingreso" else "gasto",
        "proximo_pago": _proximo_pago(prox, hoy) if prox else None,
    }
