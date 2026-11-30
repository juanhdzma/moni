from typing import Annotated, Optional

from pydantic import StringConstraints, field_validator, model_validator

from ..calculos.catalogo.constantes import CATEGORIA_LARGO_MAX
from .validadores import ConOpClave, Descripcion, Entrada, Id, MontoPesos, Notas, TipoTx, validar_fecha

Categoria = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=CATEGORIA_LARGO_MAX)]


class TxIn(Entrada):
    fecha: Optional[str] = None
    tipo: TipoTx
    categoria: Categoria
    descripcion: Descripcion = ""
    monto: MontoPesos
    notas: Notas = ""
    tarjeta_id: Optional[Id] = None

    @field_validator("fecha")
    @classmethod
    def _v_fecha(cls, v):
        return None if v is None else validar_fecha(v, requerida=True)

    @model_validator(mode="after")
    def tarjeta_solo_en_gastos(self):
        if self.tipo != "gasto":
            self.tarjeta_id = None
        return self


class TxCrear(ConOpClave, TxIn):
    pass
