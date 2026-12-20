from ..catalogo.constantes import permite_tarjeta


def es_gasto_cartera(tx) -> bool:
    return permite_tarjeta(tx["tipo"]) and not tx["tarjeta_id"]


def flujo_cartera(txs) -> float:
    total = 0
    for t in txs:
        if t["tipo"] == "ingreso":
            total += t["monto"]
        elif es_gasto_cartera(t) or t["tipo"] == "transfer":
            total -= t["monto"]
    return total


def saldo_cartera(txs, cartera=()) -> float:
    return flujo_cartera(txs) + sum(c["base"] for c in cartera)


def balance_cartera(txs) -> dict:
    return {
        "ingresos": sum(t["monto"] for t in txs if t["tipo"] == "ingreso"),
        "gastos": sum(t["monto"] for t in txs if es_gasto_cartera(t)),
        "quedo": flujo_cartera(txs),
    }
