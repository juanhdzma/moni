from ..base.cartera import flujo_cartera, saldo_cartera
from ..base.formato import cop
from ..base.numeros import pesos

DETALLE_CARTERA = "Efectivo y cuentas"


def base_para_saldo(saldo: float, txs) -> float:
    return pesos(saldo - flujo_cartera(txs))


def resumen_cartera(txs, cartera, simbolo: str = "$") -> dict:
    saldo = saldo_cartera(txs, cartera)
    return {
        "registrada": bool(txs or cartera),
        "saldo": saldo,
        "texto": cop(saldo, simbolo),
        "tono": "pasivos" if saldo < 0 else "cartera",
        "titulo": "Cartera",
        "detalle": DETALLE_CARTERA,
        "boton": "Actualizar saldo",
        "titulo_modal": "Saldo en cartera",
        "label": "Lo que tienes hoy",
        "ayuda": "Efectivo, cuenta de ahorros y billeteras, sumado. No cuenta como ingreso.",
    }
