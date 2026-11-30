from ..base.numeros import pesos
from ..catalogo.constantes import MODOS_PAGO, MODOS_SOLO_PRESTAMO, valores

HINT_CUOTA = "Pre-llenado con la cuota mensual — ajusta si aplica."
HINT_CUOTA_SIN_MONTO = "Ingresa el monto de la cuota."
HINT_ABONO = "Abono extraordinario: no mueve la fecha de la próxima cuota."
HINT_LIQUIDAR = "Ajusta si el banco cobra intereses adicionales al cancelar."


def modos_disponibles(es_tarjeta: bool, con_saldo: bool) -> list[str]:
    ocultos = set(MODOS_SOLO_PRESTAMO if es_tarjeta else ())
    if not con_saldo:
        ocultos.add("liquidar")
    return [m for m in valores(MODOS_PAGO) if m not in ocultos]


def monto_cuota(saldo_actual: float, cuota_mensual: float) -> float:
    return pesos(max(0, min(cuota_mensual, saldo_actual)))


def sugerencia_pago(saldo_actual: float, cuota_mensual: float) -> dict:
    cuota = monto_cuota(saldo_actual, cuota_mensual)
    return {
        "cuota": {"monto": cuota or None, "nuevo_saldo": None, "hint": HINT_CUOTA if cuota else HINT_CUOTA_SIN_MONTO},
        "abono": {"monto": None, "nuevo_saldo": None, "hint": HINT_ABONO},
        "liquidar": {"monto": pesos(max(0, saldo_actual)), "nuevo_saldo": 0, "hint": HINT_LIQUIDAR},
    }
