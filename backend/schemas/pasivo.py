from typing import Literal

from pydantic import model_validator

from ..calculos.catalogo.constantes import (
    CLASES_PASIVO, FRANQUICIAS, MODOS_PAGO, es_clase_tarjeta, valores,
)
from .validadores import (
    ConOpClave, DiaDelMes, Entrada, FechaOpcional, MontoCero, MontoPesos, Movimiento, Nombre, Saldo, Tasa, TasaTipo, vacio_a_nulo,
)

Franquicia = Literal[valores(FRANQUICIAS)]
ClasePasivo = Literal[valores(CLASES_PASIVO)]


class PasivoIn(Entrada):
    nombre: Nombre
    monto_inicial: MontoCero = 0
    saldo_actual: Saldo = 0
    tasa_ea: Tasa = 0
    tasa_tipo: TasaTipo = "ea"
    cuota_mensual: MontoCero = 0
    fecha_inicio: FechaOpcional = ""
    dia_cuota: DiaDelMes | None = None
    clase_pasivo: ClasePasivo = "prestamo"
    cupo: MontoCero = 0
    franquicia: Franquicia = ""

    _vacio_es_nulo = vacio_a_nulo("dia_cuota")


class PasivoCrear(PasivoIn):
    crear_tx: bool = False

    @model_validator(mode="after")
    def tarjeta_no_registra_credito(self):
        if es_clase_tarjeta(self.clase_pasivo):
            self.crear_tx = False
        return self

    @model_validator(mode="after")
    def exigir_saldo_en_creditos(self):
        if not es_clase_tarjeta(self.clase_pasivo) and not self.saldo_actual:
            raise ValueError("Saldo requerido")
        return self


class _SaldoTrasAdelanto(Entrada):
    nuevo_saldo: Saldo | None = None
    disponible_nuevo: MontoCero | None = None

    @model_validator(mode="after")
    def pide_saldo_o_disponible(self):
        if self.nuevo_saldo is None and self.disponible_nuevo is None:
            raise ValueError("Ingresa el cupo disponible o el saldo después del adelanto")
        return self


class PasivoAdelanto(_SaldoTrasAdelanto, Movimiento):
    monto: MontoPesos


class AdelantoPreview(_SaldoTrasAdelanto):
    monto: MontoCero


ModoPago = Literal[valores(MODOS_PAGO)]


class PasivoPago(ConOpClave, Movimiento):
    modo: ModoPago
    nuevo_saldo: Saldo | None = None
    total_pagado: MontoPesos

    @model_validator(mode="after")
    def exigir_saldo_tras_el_pago(self):
        if self.nuevo_saldo is None:
            raise ValueError("Ingresa el saldo capital que queda después del pago")
        return self
