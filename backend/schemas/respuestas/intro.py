from pydantic import BaseModel

from .comun import Entidad


class ItemIntro(BaseModel):
    id: int
    nombre: str
    valor: str | None


class PasoIntro(BaseModel):
    id: Entidad
    etiqueta: str
    contador: str
    titulo: str
    texto: str
    boton: str
    hecho: bool
    boton_avance: str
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
