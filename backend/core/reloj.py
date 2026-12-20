import datetime

from ..calculos.base.fechas import TZ


def ahora_bogota() -> datetime.datetime:
    return datetime.datetime.now(TZ)


def hoy_bogota() -> datetime.date:
    return ahora_bogota().date()


def fecha_o_hoy(fecha: str | None, hoy: datetime.date) -> str:
    return fecha or hoy.isoformat()
