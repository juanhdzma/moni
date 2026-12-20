from .validadores import Entrada, NombreCategoria, TipoTx


class CategoriaIn(Entrada):
    tipo: TipoTx
    nombre: NombreCategoria
