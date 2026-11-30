from typing import Annotated, Literal, Optional

from pydantic import Field, field_validator

from ..calculos.catalogo.constantes import DIA_PAGO_MAX, PAGOS_INVERSION, TIPOS_INVERSION, TIPOS_RETIRO, valores
from .validadores import ConOpClave, Entrada, FechaOpcional, MontoCero, MontoPesos, Movimiento, Nombre, Tasa, TasaTipo


TipoInversion = Literal[valores(TIPOS_INVERSION)]
PagoInversion = Literal[valores(PAGOS_INVERSION)]
TipoRetiro = Literal[valores(TIPOS_RETIRO)]


class InvIn(Entrada):
    nombre: Nombre
    tipo: TipoInversion
    monto_invertido: MontoPesos
    valor_actual: Optional[MontoPesos] = None
    tasa_ea: Optional[Tasa] = None
    tasa_tipo: TasaTipo = "ea"
    fecha_inicio: FechaOpcional = ""
    pago: Optional[PagoInversion] = None
    dia_pago: Optional[Annotated[int, Field(ge=1, le=DIA_PAGO_MAX)]] = None

    @field_validator("valor_actual", "tasa_ea", "pago", "dia_pago", mode="before")
    @classmethod
    def _vacio_es_nulo(cls, v):
        return None if v == "" else v


class InvCrear(InvIn):
    crear_tx: bool = False


class InvRendimiento(ConOpClave, Movimiento):
    monto: MontoPesos
    capitaliza: bool = False


class InvAporte(Movimiento):
    monto: MontoPesos
    nuevo_valor: Optional[MontoCero] = None


class InvRetiro(Movimiento):
    tipo: TipoRetiro
    monto: MontoPesos
    saldo_queda: Optional[MontoCero] = None


class InvValor(Entrada):
    nuevo_valor: MontoPesos
    fecha: FechaOpcional = ""
