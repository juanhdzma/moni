from ..catalogo.constantes import permite_tarjeta
from ..base.errores import ErrorDeDominio
from ..base.numeros import pesos


def delta_saldo_tarjeta(tx: dict, deshacer: bool = False) -> float:
    if not permite_tarjeta(tx["tipo"]) or tx["tarjeta_id"] is None:
        return 0
    return -tx["monto"] if deshacer else tx["monto"]


def saldo_tras_delta(tarjeta: dict, delta: float) -> float:
    return pesos(tarjeta["saldo_actual"] + delta)


def validar_tarjeta(tarjeta: dict | None) -> None:
    if tarjeta is None or not tarjeta["es_tarjeta"] or tarjeta.get("eliminado"):
        raise ErrorDeDominio("La tarjeta indicada no existe")
