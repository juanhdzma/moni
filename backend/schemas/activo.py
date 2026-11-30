from typing import Optional

from .validadores import Entrada, FechaOpcional, MontoCero, MontoPesos, Movimiento, Nombre


class ActivoIn(Entrada):
    nombre: Nombre
    valor_inicial: MontoPesos
    valor_actual: Optional[MontoCero] = None
    fecha_adquisicion: FechaOpcional = ""


class ActivoCrear(ActivoIn):
    crear_tx: bool = False


class ActivoVenta(Movimiento):
    precio: MontoPesos


class ActivoValor(Entrada):
    nuevo_valor: MontoPesos
    fecha: FechaOpcional = ""
