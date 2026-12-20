from typing import Literal

from ..calculos.operaciones.frecuencias import FRECUENCIAS
from .validadores import Entrada, FechaOpcional, MontoPesos, Nombre, Notas, TipoRec

Frecuencia = Literal[tuple(FRECUENCIAS)]


class RecIn(Entrada):
    nombre: Nombre
    tipo: TipoRec
    monto: MontoPesos
    frecuencia: Frecuencia
    activo: bool = True
    fecha_inicio: FechaOpcional = ""
    notas: Notas = ""


class RecPausa(Entrada):
    activo: bool
