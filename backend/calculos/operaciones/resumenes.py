from ..base.cartera import flujo_cartera, saldo_cartera
from ..base.formato import con_variacion, frase_flujo, texto_neto_cero, top_segmentos
from ..base.numeros import pesos
from .finanzas import intereses_pagados
from .textos import categoria_sugerida, con_textos_activo, con_textos_inversion, con_textos_recurrente

TEXTO_VACIO_RECURRENTES = {"titulo": "No registraste recurrentes", "texto": "Con el botón Nuevo agregas ingresos o gastos fijos."}
TITULO_FIJAS = "Fijas"
TITULO_VARIABLES = "Variables"
DETALLE_CARTERA = "Efectivo y cuentas"


def _segmentos(filas: list, campo: str) -> list[dict]:
    return top_segmentos([{"key": str(f["id"]), "label": f["nombre"], "valor": f[campo]} for f in filas])


def resumen_pasivos(filas: list[dict]) -> dict:
    vigentes = [d for d in filas if d["vigente"]]
    intereses = [i for i in map(intereses_pagados, filas) if i is not None]
    return {
        "total": sum(d["saldo_actual"] for d in vigentes),
        "total_cuotas": sum(d["cuota_mensual"] for d in vigentes),
        "total_intereses": sum(i["valor"] for i in intereses),
        "intereses_aproximado": any(not i["exacto"] for i in intereses),
        "segmentos": _segmentos(vigentes, "saldo_actual"),
        "creditos": [d for d in vigentes if not d["es_tarjeta"]],
        "tarjetas": [d for d in vigentes if d["es_tarjeta"]],
        "terminadas": [d for d in filas if not d["es_tarjeta"] and not d["activa"]],
    }


def resumen_inversiones(filas: list[dict]) -> dict:
    filas = [con_textos_inversion(i) for i in filas]
    fijas = [i for i in filas if i["tipo"] == "fija"]
    variables = [i for i in filas if i["tipo"] == "variable"]
    separar = bool(fijas and variables)
    secciones = [
        {"id": "fija", "titulo": TITULO_FIJAS if separar else None, "filas": fijas},
        {"id": "variable", "titulo": TITULO_VARIABLES if separar else None, "filas": variables},
    ]
    return {
        "total_actual": sum(i["valor_actual"] for i in filas),
        "secciones": [s for s in secciones if s["filas"]],
    }


def resumen_activos(filas: list[dict]) -> dict:
    return {
        "total_actual": sum(a["valor_actual"] for a in filas),
        "items": [con_textos_activo(a) for a in filas],
    }


def preview_venta_activo(fila: dict, precio: float) -> dict | None:
    if not precio:
        return None
    return con_variacion(
        {"vs_inicial": precio - fila["valor_inicial"], "vs_actual": precio - fila["valor_actual"]}, "vs_inicial", "vs_actual"
    )


def con_categoria_sugerida(rec: dict, categorias: dict) -> dict:
    return {**rec, "categoria_sugerida": categoria_sugerida(rec, categorias)}


def _ordenadas(filas: list[dict], incluir, categorias: dict) -> list[dict]:
    elegidas = sorted((r for r in filas if incluir(r)), key=lambda r: r["mensual"], reverse=True)
    return [con_textos_recurrente(con_categoria_sugerida(r, categorias)) for r in elegidas]


def resumen_recurrentes(filas: list[dict], categorias: dict) -> dict:
    activas = [r for r in filas if r["activo"]]
    ingresos = sum(r["mensual"] for r in activas if r["tipo"] == "ingreso")
    gastos_activos = [r for r in activas if r["tipo"] != "ingreso"]
    gastos = sum(r["mensual"] for r in gastos_activos)
    return con_variacion({
        "neto_mensual": ingresos - gastos,
        "dato": frase_flujo("entran", "salen", ingresos, gastos, " en fijos") if ingresos or gastos else None,
        "segmentos": _segmentos(gastos_activos, "mensual"),
        "ingresos": _ordenadas(filas, lambda r: r["tipo"] == "ingreso", categorias),
        "gastos": _ordenadas(filas, lambda r: r["tipo"] != "ingreso", categorias),
        "texto_vacio": None if filas else TEXTO_VACIO_RECURRENTES,
        "texto_cero": texto_neto_cero(ingresos - gastos),
    }, "neto_mensual")


def base_para_saldo(saldo: float, txs) -> float:
    return pesos(saldo - flujo_cartera(txs))


def tono_cartera(saldo: float) -> str:
    return "pasivos" if saldo < 0 else "cartera"


LABEL_SALDO_CARTERA = "Lo que tienes hoy"


def efectivo_registrado(txs, cartera) -> float | None:
    return saldo_cartera(txs, cartera) if txs or cartera else None


def resumen_cartera(txs, cartera) -> dict:
    efectivo = efectivo_registrado(txs, cartera)
    saldo = 0 if efectivo is None else efectivo
    return {
        "registrada": efectivo is not None,
        "saldo": saldo,
        "tono": tono_cartera(saldo),
        "titulo": "Cartera",
        "detalle": DETALLE_CARTERA,
        "boton": "Actualizar saldo",
        "titulo_modal": "Saldo en cartera",
        "label": LABEL_SALDO_CARTERA,
        "ayuda": "Efectivo, cuenta de ahorros y billeteras, sumado. No cuenta como ingreso.",
    }
