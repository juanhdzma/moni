
from pydantic import field_validator, model_validator

from ..calculos.catalogo.constantes import permite_tarjeta
from .validadores import ConOpClave, Descripcion, Entrada, Id, MontoPesos, NombreCategoria, Notas, TipoTx, validar_fecha


class TxIn(Entrada):
    fecha: str | None = None
    tipo: TipoTx
    categoria: NombreCategoria
    descripcion: Descripcion = ""
    monto: MontoPesos
    notas: Notas = ""
    tarjeta_id: Id | None = None

    @field_validator("fecha")
    @classmethod
    def _v_fecha(cls, v):
        return None if v is None else validar_fecha(v, requerida=True)

    @model_validator(mode="after")
    def tarjeta_solo_en_gastos(self):
        if not permite_tarjeta(self.tipo):
            self.tarjeta_id = None
        return self


class TxCrear(ConOpClave, TxIn):
    pass
