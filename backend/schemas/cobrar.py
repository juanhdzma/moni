from typing import Optional

from pydantic import model_validator

from ..calculos.catalogo.constantes import SALDO_SOBRE_PRESTADO
from .validadores import ConOpClave, Entrada, FechaOpcional, MontoCero, MontoPesos, Movimiento, Nombre, Notas


class CobrarIn(Entrada):
    nombre: Nombre
    monto_prestado: MontoPesos
    saldo_actual: Optional[MontoCero] = None
    fecha: FechaOpcional = ""
    fecha_cobro: FechaOpcional = ""
    notas: Notas = ""

    @model_validator(mode="after")
    def saldo_dentro_de_lo_prestado(self):
        if self.saldo_actual is not None and self.saldo_actual > self.monto_prestado:
            raise ValueError(SALDO_SOBRE_PRESTADO)
        return self


class CobrarCrear(CobrarIn):
    crear_tx: bool = False


class Cobro(ConOpClave, Movimiento):
    monto: MontoPesos


class Prestamo(Movimiento):
    monto: MontoPesos
