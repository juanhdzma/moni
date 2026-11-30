from typing import Literal

from pydantic import BaseModel

Nivel = Literal["alto", "medio", "bajo"]
Tono = Literal[
    "positivo", "negativo", "neutro", "alerta", "ingreso", "gasto", "transfer",
    "cartera", "inversiones", "activos", "pasivos",
]
TonoFrase = Literal["positivo", "negativo", "fuerte"]
Signo = Literal["", "+", "−"]


class Ok(BaseModel):
    ok: bool


class ParteFrase(BaseModel):
    texto: str
    tono: TonoFrase | None


class Frase(BaseModel):
    texto: str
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
    fecha: str
    texto: str


class CategoriaItem(BaseModel):
    nombre: str
    sistema: bool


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

