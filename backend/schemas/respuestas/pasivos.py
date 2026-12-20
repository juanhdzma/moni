from pydantic import BaseModel, create_model

from ...calculos.catalogo.constantes import MODOS_PAGO, valores

from ..pasivo import ClasePasivo, Franquicia, ModoPago
from .comun import Frase, Segmento, TextoVacio, Tono


class PasivoCruda(BaseModel):
    id: int
    nombre: str
    monto_inicial: float
    saldo_actual: float
    tasa_ea: float
    cuota_mensual: float
    fecha_inicio: str
    proxima_cuota: str
    dia_cuota: int | None
    cupo: float
    franquicia: Franquicia
    clase_pasivo: ClasePasivo


class SugerenciaPago(BaseModel):
    monto: float | None
    nuevo_saldo: float | None
    hint: str


PagoSugerido = create_model("PagoSugerido", **{modo: (SugerenciaPago, ...) for modo in valores(MODOS_PAGO)})


class ColumnaPasivo(BaseModel):
    etiqueta: str
    texto: str
    ayuda: str | None
    tono: Tono | None


class FrasesPasivo(BaseModel):
    saldo_texto: str
    saldo_nota: str | None
    saldo_tono: Tono
    detalle: str
    meses_restantes_texto: str | None
    progreso_texto: str
    intereses_texto: str | None
    intereses_ayuda: str
    disponible_texto: str | None
    intereses_saldada_texto: str | None
    saldada_badge: str
    capital_pagado_texto: str
    columnas: list[ColumnaPasivo]
    titulos_pago: dict[ModoPago, str]
    titulo_adelanto: str
    confirmar_eliminar: str


class Pasivo(PasivoCruda):
    fecha_formulario: str
    progreso_pct: float
    tono_progreso: Tono
    tiene_cupo: bool
    uso_pct: float
    tono_uso: Tono
    icono_url: str
    pago: PagoSugerido
    modos_disponibles: list[ModoPago]
    frases: FrasesPasivo


class ResumenPasivos(BaseModel):
    total: float
    segmentos: list[Segmento]
    creditos: list[Pasivo]
    tarjetas: list[Pasivo]
    terminadas: list[Pasivo]
    texto_vacio: TextoVacio | None
    texto_cero: str | None
    dato: Frase | None


class PreviewPago(BaseModel):
    capital: float
    intereses: float


class PreviewAdelanto(BaseModel):
    nuevo_saldo: float
    comision: float
    hay_comision: bool
