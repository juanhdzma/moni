import calendar
import datetime
import re
from typing import Optional
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Bogota")

MESES_CORTOS = ("ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sept.", "oct.", "nov.", "dic.")
MESES = (
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
)

_ISO_HORA = re.compile(r"^\d{4}-\d{2}-\d{2}[T ]")
_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_HORA = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def ahora_bogota() -> datetime.datetime:
    return datetime.datetime.now(TZ)


def hoy_bogota() -> datetime.date:
    return ahora_bogota().date()


def ahora_bogota_iso() -> str:
    return ahora_bogota().strftime("%Y-%m-%dT%H:%M")


def fecha_o_hoy(fecha: Optional[str]) -> str:
    return fecha or hoy_bogota().isoformat()


def normalizar_fecha(s: Optional[str]) -> str:
    if not s:
        return ""
    s = str(s).strip()
    if _ISO_HORA.match(s):
        return s[:10] + "T" + s[11:16]
    return s


def parse_fecha(s: Optional[str]) -> Optional[datetime.date]:
    try:
        return datetime.date.fromisoformat(normalizar_fecha(s)[:10])
    except ValueError:
        return None


def parse_fecha_hora(s: Optional[str]) -> Optional[datetime.datetime]:
    norm = normalizar_fecha(s)
    d = parse_fecha(norm)
    if d is None:
        return None
    hora = datetime.time(0, 0)
    if len(norm) >= 16 and norm[10] == "T":
        if not _HORA.match(norm[11:16]):
            return None
        hora = datetime.time.fromisoformat(norm[11:16])
    return datetime.datetime.combine(d, hora)


def es_fecha_iso(s: str) -> bool:
    forma_iso = bool(_ISO.match(s) or _ISO_HORA.match(s)) and len(s) in (10, 16, 19)
    return forma_iso and parse_fecha_hora(s) is not None


def mes_de(s: Optional[str]) -> str:
    return normalizar_fecha(s)[:7]


def sumar_meses(base: datetime.date, n: int, dia: int) -> datetime.date:
    idx = base.year * 12 + base.month - 1 + n
    y, m = idx // 12, idx % 12 + 1
    return datetime.date(y, m, min(dia, calendar.monthrange(y, m)[1]))


def fecha_dma(s: Optional[str]) -> str:
    d = parse_fecha(s)
    return d.strftime("%d/%m/%Y") if d else s or ""


def mes_corto(m: int) -> str:
    return MESES_CORTOS[m - 1]


def nombre_mes(m: int) -> str:
    return MESES[m - 1]


def texto_dias(dias: int) -> str:
    if dias == 0:
        return "hoy"
    if dias == 1:
        return "mañana"
    if dias < 0:
        return f"vencido {abs(dias)}d"
    return f"en {dias}d"


def texto_dias_corto(dias: int) -> str:
    return "en 1d" if dias == 1 else texto_dias(dias)
