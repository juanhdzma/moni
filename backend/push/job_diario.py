import asyncio
import datetime
import logging
from typing import Optional

from ..calculos.base.fechas import ahora_bogota, hoy_bogota, texto_dias
from ..calculos.base.formato import cop, signo_de
from ..calculos.base.numeros import pesos
from ..calculos.catalogo.constantes import DIAS_AVISO, HORA_AVISO
from ..calculos.operaciones.proximas import en_ventana
from ..core import db
from ..core.ops_ocultas import candidatas_visibles
from . import envio

logger = logging.getLogger("moni")


def operaciones_del_dia(conn, hoy: datetime.date, dias: int = DIAS_AVISO) -> list[tuple[datetime.date, str, float]]:
    return [(c["fecha"], c["etiqueta"], c["monto"]) for c in en_ventana(candidatas_visibles(conn, hoy), hoy, dias)]


def _monto(m: float) -> str:
    return f" {signo_de(m)}{cop(abs(m))}" if pesos(abs(m)) else ""


def armar_mensaje(ops: list[tuple[datetime.date, str, float]], hoy: datetime.date) -> dict:
    lineas = [f"{texto_dias((f - hoy).days).capitalize()}: {nombre}{_monto(m)}" for f, nombre, m in ops]
    titulo = "Moni" if len(ops) == 1 else f"Moni: {len(ops)} operaciones"
    return {"title": titulo, "body": "\n".join(lineas)}


def avisar(hoy: Optional[datetime.date] = None) -> int:
    hoy = hoy or hoy_bogota()
    with db.conexion() as conn:
        ops = operaciones_del_dia(conn, hoy)
    if not ops:
        return 0
    mensaje = armar_mensaje(ops, hoy)
    enviadas = envio.enviar_a_todos(mensaje["title"], mensaje["body"])["enviadas"]
    logger.info("push diario: %d operaciones, %d enviadas", len(ops), enviadas)
    return enviadas


def segundos_hasta_aviso(ahora: datetime.datetime) -> float:
    prox = ahora.replace(hour=HORA_AVISO, minute=0, second=0, microsecond=0)
    if prox <= ahora:
        prox += datetime.timedelta(days=1)
    return (prox - ahora).total_seconds()


async def loop_diario():
    while True:
        await asyncio.sleep(segundos_hasta_aviso(ahora_bogota()))
        if ahora_bogota().hour < HORA_AVISO:
            continue
        try:
            await asyncio.to_thread(avisar)
        except Exception:
            logger.exception("push diario falló")
