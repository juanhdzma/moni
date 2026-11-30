from typing import Literal

from pydantic import BaseModel


class ItemIntro(BaseModel):
    id: int
    nombre: str
    valor: str | None


class PasoIntro(BaseModel):
    id: Literal["cartera", "pasivos", "inversiones", "por_cobrar", "activos", "recurrentes"]
    etiqueta: str
    contador: str
    titulo: str
    texto: str
    boton: str
    items: list[ItemIntro]


class Intro(BaseModel):
    titulo: str
    texto: str
    atras: str
    saltar: str
    siguiente: str
    terminar: str
    cerrar: str
    pasos: list[PasoIntro]


class EstadoIntro(BaseModel):
    mostrar: bool
