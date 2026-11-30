from ..base.cartera import es_gasto_cartera, flujo_cartera, saldo_cartera
from ..catalogo.constantes import CATEGORIAS_SISTEMA
from ..operaciones.derivados import es_vigente

_INGRESO = CATEGORIAS_SISTEMA["ingreso"]
_GASTO = CATEGORIAS_SISTEMA["gasto"]
CATEGORIAS_NEUTRAS_PATRIMONIO = {
    nombre for grupo in CATEGORIAS_SISTEMA.values() for nombre in grupo.values()
} - {_INGRESO["intereses"]}


def flujo_patrimonio(txs) -> float:
    total = 0
    for t in txs:
        if t["categoria"] in CATEGORIAS_NEUTRAS_PATRIMONIO:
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
        elif t["categoria"] == _INGRESO["dividendos"]:
            total -= t["monto"]
    return total


def net_worth(txs, inversiones, activos, pasivos, por_cobrar=(), cartera=()) -> float:
    return (
        saldo_cartera(txs, cartera)
        + sum(i["valor_actual"] for i in inversiones)
        + sum(a["valor_actual"] for a in activos)
        + sum(c["saldo_actual"] for c in por_cobrar)
        - sum(d["saldo_actual"] for d in pasivos if es_vigente(d))
    )
