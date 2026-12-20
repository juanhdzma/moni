from enum import StrEnum
from typing import Literal

from pydantic import BaseModel

from ...core.afectadas import TODAS


class Tono(StrEnum):
    POSITIVO = "positivo"
    NEGATIVO = "negativo"
    NEUTRO = "neutro"
    ALERTA = "alerta"
    INGRESO = "ingreso"
    GASTO = "gasto"
    TRANSFER = "transfer"
    CARTERA = "cartera"
    INVERSIONES = "inversiones"
    ACTIVOS = "activos"
    PASIVOS = "pasivos"


class Signo(StrEnum):
    NINGUNO = ""
    MAS = "+"
    MENOS = "−"


TonoFrase = Literal["positivo", "negativo", "fuerte"]
Entidad = Literal[*TODAS]


class Ok(BaseModel):
    ok: bool


class ParteFrase(BaseModel):
    texto: str
    tono: TonoFrase | None


class Frase(BaseModel):
    partes: list[ParteFrase]


class Segmento(BaseModel):
    key: str
    label: str
    valor: float
    opacidad: float


class TextoVacio(BaseModel):
    titulo: str
    texto: str


class ProximoPago(BaseModel):
    texto: str


class CategoriaItem(BaseModel):
    nombre: str
    sistema: bool
    aria_eliminar: str | None = None
    confirmar_eliminar: str | None = None


class Categorias(BaseModel):
    ingreso: list[CategoriaItem]
    gasto: list[CategoriaItem]
    transfer: list[CategoriaItem]


class PreviewValor(BaseModel):
    delta: float
    delta_tono: Tono
    delta_signo: Signo
    total: float
    total_tono: Tono
    total_signo: Signo
    total_pct: float

