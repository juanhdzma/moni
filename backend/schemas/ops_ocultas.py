from .validadores import Entrada, clave_opcional


class OpOcultaIn(Entrada):
    clave: str

    _v_clave = clave_opcional("clave")
