from ..base.cartera import es_gasto_cartera, flujo_cartera, saldo_cartera
from ..catalogo.constantes import CATEGORIAS_INTERNAS, CATEGORIAS_SISTEMA, tiene_saldo
from ..operaciones.derivados import es_vigente

_INGRESO = CATEGORIAS_SISTEMA["ingreso"]
_GASTO = CATEGORIAS_SISTEMA["gasto"]


def flujo_patrimonio(txs) -> float:
    total = 0
    for t in txs:
        total -= t.get("costo") or 0
        if t["categoria"] in CATEGORIAS_INTERNAS:
            continue
        if t["tipo"] == "ingreso":
            total += t["monto"]
        elif t["tipo"] == "gasto":
            total -= t["monto"]
    return total


def flujo_inversiones(txs) -> float:
    total = 0
    for t in txs:
        if t["categoria"] == _GASTO["inversion"]:
            total += t["monto"]
        elif t["categoria"] == _INGRESO["retiro_inversion"]:
            total -= t["monto"]
    return total


def net_worth(txs, inversiones, activos, pasivos, por_cobrar=(), cartera=()) -> float:
    return (
        saldo_cartera(txs, cartera)
        + sum(i["valor_actual"] for i in inversiones)
        + sum(a["valor_actual"] for a in activos)
        + sum(c["saldo_actual"] for c in por_cobrar if tiene_saldo(c))
        - sum(d["saldo_actual"] for d in pasivos if es_vigente(d))
    )
