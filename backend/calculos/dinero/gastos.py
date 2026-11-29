import datetime

from ..base.fechas import parse_fecha_hora, sumar_meses
from ..base.formato import frase, pct_barra, porcentaje_texto, signo_de
from ..operaciones.listados import atributos_visuales_tx, texto_vacio_movimientos
from ..base.numeros import monto_firmado
from .periodos import MESES_POR_PERIODO

NOMBRE_PERIODO_GASTOS = {
    "1W": "la última semana",
    "1M": "el último mes",
    "3M": "los últimos 3 meses",
    "6M": "los últimos 6 meses",
    "1Y": "el último año",
    "ALL": "todo el historial",
}
MAX_DETALLE = 6


def gastos_en_periodo(txs, periodo: str, hoy: datetime.date) -> list[dict]:
    gastos = [t for t in txs if t["tipo"] == "gasto"]
    if periodo == "1W":
        dia_desde = hoy - datetime.timedelta(days=7)
    elif periodo in MESES_POR_PERIODO:
        dia_desde = sumar_meses(hoy, -MESES_POR_PERIODO[periodo], hoy.day)
    else:
        return gastos
    desde = datetime.datetime.combine(dia_desde, datetime.time.min)
    resultado = []
    for t in gastos:
        d = parse_fecha_hora(t["fecha"])
        if d is not None and d >= desde:
            resultado.append(t)
    return resultado


def agrupar_gastos(txs) -> list[dict]:
    grupos: dict[str, list] = {}
    for t in txs:
        grupos.setdefault(t["categoria"] or "Otros", []).append(t)
    filas = []
    for categoria, lista in grupos.items():
        recientes = sorted(lista, key=lambda t: t["fecha"], reverse=True)[:MAX_DETALLE]
        restantes = max(0, len(lista) - MAX_DETALLE)
        filas.append(
            {
                "categoria": categoria,
                "valor": sum(t["monto"] for t in lista),
                "n": len(lista),
                "detalle": [
                    {
                        "id": t["id"],
                        "fecha": t["fecha"],
                        "descripcion": t["descripcion"],
                        "categoria": categoria,
                        "monto": t["monto"],
                    }
                    for t in recientes
                ],
                "restantes_texto": f"y {restantes} más en Transacciones" if restantes else None,
            }
        )
    filas.sort(key=lambda f: f["valor"], reverse=True)
    maximo = max((f["valor"] for f in filas), default=0)
    for f in filas:
        f["pct"] = pct_barra(f["valor"], maximo)
    return filas


def _frase_top(top: dict, nombre_periodo: str) -> dict:
    return frase(
        (top["categoria"], "fuerte"),
        " se lleva el ",
        (f"{porcentaje_texto(top['pct'], 0)}%", "fuerte"),
        f" de lo que gastaste en {nombre_periodo}.",
    )


def gastos_periodo(txs, periodo: str, hoy: datetime.date) -> dict:
    categorias = agrupar_gastos(gastos_en_periodo(txs, periodo, hoy))
    total = sum(c["valor"] for c in categorias)
    top = None
    if categorias:
        c = categorias[0]
        top = {"categoria": c["categoria"], "valor": c["valor"], "pct": c["valor"] / total * 100 if total else 0}
    return {
        "periodo": periodo,
        "total": total,
        "max": max((c["valor"] for c in categorias), default=0),
        "top": top,
        "texto_vacio": "Sin gastos para este período",
        "texto_total": "Total gastado, con tarjetas",
        "frase": top and _frase_top(top, NOMBRE_PERIODO_GASTOS[periodo]),
        "categorias": categorias,
    }


def movimientos_recientes(txs, n: int = 5) -> list[dict]:
    orden = sorted(txs, key=lambda t: t["fecha"], reverse=True)[:n]
    return [
        {
            **{k: t[k] for k in ("id", "fecha", "tipo", "categoria", "descripcion", "monto")},
            "monto_firmado": monto_firmado(t["tipo"], t["monto"]),
            "monto_signo": signo_de(monto_firmado(t["tipo"], t["monto"])),
            **atributos_visuales_tx(t),
        }
        for t in orden
    ]


def movimientos_dashboard(txs, n: int = 5) -> dict:
    return {"items": movimientos_recientes(txs, n), "texto_vacio": texto_vacio_movimientos()}
