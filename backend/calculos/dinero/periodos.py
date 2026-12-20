PERIODOS_GASTOS = ("1W", "1M", "3M", "6M", "1Y", "ALL")
PERIODOS_EVOLUCION_VISIBLES = ("3M", "6M", "1Y", "ALL")
MESES_POR_PERIODO = {"1M": 1, "3M": 3, "6M": 6, "1Y": 12}
LABEL_PERIODO = {"1W": "1S", "1M": "1M", "3M": "3M", "6M": "6M", "1Y": "1A", "ALL": "Todo"}

NOMBRE_PERIODO_GASTOS = {
    "1W": "la última semana",
    "1M": "el último mes",
    "3M": "los últimos 3 meses",
    "6M": "los últimos 6 meses",
    "1Y": "el último año",
    "ALL": "todo el historial",
}


def opciones_periodo(periodos) -> list[dict]:
    return [{"value": p, "label": LABEL_PERIODO[p]} for p in periodos]
