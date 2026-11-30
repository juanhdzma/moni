from pydantic import BaseModel

from .comun import Categorias


class Alertas(BaseModel):
    activos: bool
    inversiones: bool


class Bootstrap(BaseModel):
    hoy: str
    ahora: str
    categorias: Categorias
    alertas: Alertas
    mostrar_intro: bool
