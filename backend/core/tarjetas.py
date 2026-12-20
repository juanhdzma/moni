import logging

from ..calculos.operaciones import tarjetas
from .sql import buscar_row, fijar_saldo, iniciar_escritura

logger = logging.getLogger("moni")


def ajustar_saldo_tarjeta(conn, tarjeta_id, delta):
    if tarjeta_id is None or delta == 0:
        return
    iniciar_escritura(conn)
    tarjeta = buscar_row(conn, "pasivos", tarjeta_id)
    if tarjeta is None or not tarjeta["es_tarjeta"]:
        logger.warning("tx apunta a tarjeta %s inexistente; se ignora el ajuste de saldo", tarjeta_id)
        return
    nuevo_saldo = tarjetas.saldo_tras_delta(tarjeta, delta)
    fijar_saldo(conn, tarjeta_id, nuevo_saldo)
    logger.info(
        "tarjeta %s: saldo_actual %.2f -> %.2f (delta %.2f)",
        tarjeta_id, tarjeta["saldo_actual"], nuevo_saldo, delta,
    )


def exigir_tarjeta(conn, tarjeta_id, ya_ligada=None):
    # una tx que ya apunta a la tarjeta se puede seguir editando aunque esté borrada
    if tarjeta_id is not None and tarjeta_id != ya_ligada:
        tarjetas.validar_tarjeta(buscar_row(conn, "pasivos", tarjeta_id))


def deshacer_efecto_en_tarjeta(conn, tx):
    ajustar_saldo_tarjeta(conn, tx["tarjeta_id"], tarjetas.delta_saldo_tarjeta(tx, deshacer=True))


def aplicar_efecto_en_tarjeta(conn, tx):
    ajustar_saldo_tarjeta(conn, tx["tarjeta_id"], tarjetas.delta_saldo_tarjeta(tx))
