from typing import Literal

from pydantic import Field, field_validator, model_validator

from ..calculos.operaciones.defaults import DIA_PAGO_REQUERIDO, TASA_REQUERIDA
from ..calculos.catalogo.constantes import PAGOS_INVERSION, TIPOS_INVERSION, TIPOS_RETIRO, valores
from .validadores import ConOpClave, Entrada, FechaOpcional, DiaDelMes, MontoCero, MontoPesos, Movimiento, Nombre, Tasa, TasaTipo, vacio_a_nulo


TipoInversion = Literal[valores(TIPOS_INVERSION)]
PagoInversion = Literal[valores(PAGOS_INVERSION)]
TipoRetiro = Literal[valores(TIPOS_RETIRO)]


class InvIn(Entrada):
    nombre: Nombre
    tipo: TipoInversion
    monto_invertido: MontoPesos
    valor_actual: MontoCero | None = None
    tasa_ea: Tasa | None = None
    tasa_tipo: TasaTipo = "ea"
    fecha_inicio: FechaOpcional = ""
    pago: PagoInversion | None = None
    dia_pago: DiaDelMes | None = None

    _vacio_es_nulo = vacio_a_nulo("valor_actual", "tasa_ea", "pago", "dia_pago")

    @field_validator("tasa_ea")
    @classmethod
    def _fija_exige_tasa(cls, v, info):
        if info.data.get("tipo") == "fija" and not v:
            raise ValueError(TASA_REQUERIDA)
        return v

    @field_validator("dia_pago")
    @classmethod
    def _pago_mensual_exige_dia(cls, v, info):
        if info.data.get("tipo") == "fija" and info.data.get("pago") == "mensual" and v is None:
            raise ValueError(DIA_PAGO_REQUERIDO)
        return v


class InvCrear(InvIn):
    tasa_ea: Tasa | None = Field(None, validate_default=True)
    dia_pago: DiaDelMes | None = Field(None, validate_default=True)
    crear_tx: bool = False


class InvRendimiento(ConOpClave, Movimiento):
    monto: MontoPesos
    capitaliza: bool = False

    @model_validator(mode="after")
    def capitalizar_no_registra_tx(self):
        if not self.capitaliza:
            return self
        if "registrar_tx" in self.model_fields_set and self.registrar_tx:
            raise ValueError("Al capitalizar el rendimiento no se registra un movimiento")
        self.registrar_tx = False
        return self


class InvAporte(Movimiento):
    monto: MontoPesos
    nuevo_valor: MontoCero | None = None


class InvRetiro(Movimiento):
    tipo: TipoRetiro
    monto: MontoPesos
    saldo_queda: MontoCero | None = None


class InvValor(Entrada):
    nuevo_valor: MontoPesos
    fecha: FechaOpcional = ""
