from .validadores import Entrada, TipoTx


class CategoriaIn(Entrada):
    tipo: TipoTx
    nombre: str
