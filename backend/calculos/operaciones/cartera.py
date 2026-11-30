from ..base.cartera import flujo_cartera, saldo_cartera
from ..base.numeros import pesos

DETALLE_CARTERA = "Efectivo y cuentas"


def base_para_saldo(saldo: float, txs) -> float:
    return pesos(saldo - flujo_cartera(txs))


def tono_cartera(saldo: float) -> str:
    return "pasivos" if saldo < 0 else "cartera"


def efectivo_registrado(txs, cartera) -> float | None:
    return saldo_cartera(txs, cartera) if txs or cartera else None


def resumen_cartera(txs, cartera) -> dict:
    efectivo = efectivo_registrado(txs, cartera)
    saldo = saldo_cartera(txs, cartera)
    return {
        "registrada": efectivo is not None,
        "saldo": saldo,
        "tono": tono_cartera(saldo),
        "titulo": "Cartera",
        "detalle": DETALLE_CARTERA,
        "boton": "Actualizar saldo",
        "titulo_modal": "Saldo en cartera",
        "label": "Lo que tienes hoy",
        "ayuda": "Efectivo, cuenta de ahorros y billeteras, sumado. No cuenta como ingreso.",
    }
