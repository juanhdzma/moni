from pydantic import BaseModel

from .comun import Tono


class Cartera(BaseModel):
    registrada: bool
    saldo: float
    texto: str
    tono: Tono
    titulo: str
    detalle: str
    boton: str
    titulo_modal: str
    label: str
    ayuda: str
