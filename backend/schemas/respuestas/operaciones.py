from typing import Literal

from pydantic import BaseModel

from ...calculos.operaciones.proximas import FUENTES_OPS
from .comun import Frase, Signo, Tono


class OperacionProxima(BaseModel):
    clave: str
    tipo: Literal[tuple(FUENTES_OPS)]
    fuente_id: int
    fecha: str
    dia: int
    mes_corto: str
    etiqueta: str
    aria_omitir: str
    aria_registrar: str
    sub: str
    monto: float
    sin_monto: bool
    monto_tono: Tono
    monto_signo: Signo
    texto_dias: str
    vencida: bool


class ProximasOperaciones(BaseModel):
    items: list[OperacionProxima]
    extra: list[OperacionProxima]
    texto_ver_todas: str | None
    texto_ver_menos: str | None
    frase: Frase | None
    texto_vacio: str


class OpOculta(BaseModel):
    clave: str
    tipo: str
    fuente_id: int
    fecha: str
    etiqueta: str | None
    texto: str


class OpsOcultas(BaseModel):
    items: list[OpOculta]
    texto_vacio: str


class OpOcultaCreada(BaseModel):
    clave: str
