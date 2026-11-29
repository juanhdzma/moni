PERIODOS_GASTOS = ("1W", "1M", "3M", "6M", "1Y", "ALL")
PERIODOS_EVOLUCION_VISIBLES = ("3M", "6M", "1Y", "ALL")
MESES_POR_PERIODO = {"1M": 1, "3M": 3, "6M": 6, "1Y": 12}
LABEL_PERIODO = {"1W": "1S", "1M": "1M", "3M": "3M", "6M": "6M", "1Y": "1A", "ALL": "Todo"}


def opciones_periodo(periodos) -> list[dict]:
    return [{"value": p, "label": LABEL_PERIODO[p]} for p in periodos]
