
from .validadores import Entrada, MontoCero, Saldo


class PagoPreview(Entrada):
    total_pagado: MontoCero
    nuevo_saldo: Saldo | None = None


class NuevoValor(Entrada):
    nuevo_valor: MontoCero


class MontoPreview(Entrada):
    monto: MontoCero


class PrecioPreview(Entrada):
    precio: MontoCero
