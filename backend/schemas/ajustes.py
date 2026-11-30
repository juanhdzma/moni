from .validadores import Entrada, TipoTx, clave_opcional


class CategoriaIn(Entrada):
    tipo: TipoTx
    nombre: str


class OpOcultaIn(Entrada):
    clave: str

    _v_clave = clave_opcional("clave")
