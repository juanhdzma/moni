from typing import Optional

from pydantic import model_validator

from .validadores import ConOpClave, Entrada, MontoCero, MontoPesos, Nombre, Notas, fecha_opcional


class CobrarIn(Entrada):
    nombre: Nombre
    monto_prestado: MontoPesos
    saldo_actual: Optional[MontoCero] = None
    fecha: str = ""
    fecha_cobro: str = ""
    notas: Notas = ""

    _v_fecha = fecha_opcional("fecha", "fecha_cobro")

    @model_validator(mode="after")
    def saldo_dentro_de_lo_prestado(self):
        if self.saldo_actual is None:
            self.saldo_actual = self.monto_prestado
        if self.saldo_actual > self.monto_prestado:
            raise ValueError("El saldo no puede superar lo prestado")
        return self


class CobrarCrear(CobrarIn):
    crear_tx: bool = False


class Cobro(ConOpClave):
    monto: MontoPesos
    fecha: str = ""
    notas: Notas = ""
    registrar_tx: bool = True

    _v_fecha = fecha_opcional("fecha")


class Prestamo(Entrada):
    monto: MontoPesos
    fecha: str = ""
    notas: Notas = ""
    registrar_tx: bool = True

    _v_fecha = fecha_opcional("fecha")
