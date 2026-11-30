import datetime

from ..base.fechas import parse_fecha, sumar_meses
from ..base.formato import frase, pct_barra, porcentaje_texto
from ..operaciones.listados import TEXTO_VACIO_TX, orden_por_dia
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
    gastos = [(t, parse_fecha(t["fecha"])) for t in txs if t["tipo"] == "gasto"]
    if periodo == "1W":
        desde = hoy - datetime.timedelta(days=6)
    elif periodo in MESES_POR_PERIODO:
        desde = sumar_meses(hoy, -MESES_POR_PERIODO[periodo], hoy.day)
    else:
        return [t for t, d in gastos if d is None or d <= hoy]
    return [t for t, d in gastos if d is not None and desde <= d <= hoy]


def agrupar_gastos(txs) -> list[dict]:
    grupos: dict[str, list] = {}
    for t in txs:
        grupos.setdefault(t["categoria"] or "Otros", []).append(t)
    filas = []
    for categoria, lista in grupos.items():
        recientes = sorted(lista, key=orden_por_dia, reverse=True)[:MAX_DETALLE]
        restantes = max(0, len(lista) - MAX_DETALLE)
        filas.append(
            {
                "categoria": categoria,
                "valor": sum(t["monto"] for t in lista),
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
    for f in filas:
        f["pct"] = pct_barra(f["valor"], filas[0]["valor"])
    return filas


def _frase_top(top: dict, total: float, nombre_periodo: str) -> dict:
    return frase(
        (top["categoria"], "fuerte"),
        " se lleva el ",
        (f"{porcentaje_texto(top['valor'] / total * 100 if total else 0, 0)}%", "fuerte"),
        f" de lo que gastaste en {nombre_periodo}.",
    )


def gastos_periodo(txs, periodo: str, hoy: datetime.date) -> dict:
    categorias = agrupar_gastos(gastos_en_periodo(txs, periodo, hoy))
    total = sum(c["valor"] for c in categorias)
    return {
        "total": total,
        "texto_vacio": "Sin gastos para este período",
        "texto_total": "Total gastado, con tarjetas",
        "frase": _frase_top(categorias[0], total, NOMBRE_PERIODO_GASTOS[periodo]) if categorias else None,
        "categorias": categorias,
    }


def movimientos_recientes(txs, n: int = 5) -> list[dict]:
    return sorted(txs, key=orden_por_dia, reverse=True)[:n]


def movimientos_dashboard(txs) -> dict:
    return {"items": movimientos_recientes(txs), "texto_vacio": TEXTO_VACIO_TX}
