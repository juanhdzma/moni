from pydantic import BaseModel

from .comun import Categorias


class Alertas(BaseModel):
    activos: bool
    texto_activos: str


class Bootstrap(BaseModel):
    hoy: str
    categorias: Categorias
    alertas: Alertas
    mostrar_intro: bool
