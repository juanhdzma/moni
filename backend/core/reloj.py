import datetime

from ..calculos.base.fechas import TZ


def ahora_bogota() -> datetime.datetime:
    return datetime.datetime.now(TZ)


def hoy_bogota() -> datetime.date:
    return ahora_bogota().date()


def fecha_o_hoy(fecha: str | None, hoy: datetime.date) -> str:
    return fecha or hoy.isoformat()


def ahora() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


def iso(dt: datetime.datetime) -> str:
    return dt.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")


def desde_iso(valor: str) -> datetime.datetime:
    return datetime.datetime.strptime(valor, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)


def texto_bogota(valor: str | None) -> str:
    if not valor:
        return "nunca"
    return desde_iso(valor).astimezone(TZ).strftime("%Y-%m-%d %H:%M")
