from typing import Optional

from .validadores import ConOpClave, Entrada, FechaOpcional, MontoCero, MontoPesos, Movimiento, Nombre, Notas


class CobrarIn(Entrada):
    nombre: Nombre
    monto_prestado: MontoPesos
    saldo_actual: Optional[MontoCero] = None
    fecha: FechaOpcional = ""
    fecha_cobro: FechaOpcional = ""
    notas: Notas = ""


class CobrarCrear(CobrarIn):
    crear_tx: bool = False


class Cobro(ConOpClave, Movimiento):
    monto: MontoPesos


class Prestamo(Movimiento):
    monto: MontoPesos
