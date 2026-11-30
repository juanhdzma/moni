from pydantic import ConfigDict

from .validadores import Entrada, TipoTx, clave_opcional


class CategoriaIn(Entrada):
    tipo: TipoTx
    nombre: str


class OpOculta(Entrada):
    clave: str

    _v_clave = clave_opcional("clave")


class OpOcultaBackup(OpOculta):
    model_config = ConfigDict(extra="ignore")
    creada_en: str = ""
