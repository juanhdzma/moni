from typing import Literal

from pydantic import BaseModel

from ..inversion import PagoInversion, TipoInversion
from .comun import ProximoPago, Segmento, Signo, TextoVacio, Tono


class InvCruda(BaseModel):
    id: int
    nombre: str
    tipo: TipoInversion
    monto_invertido: float
    valor_actual: float
    tasa_ea: float | None
    fecha_inicio: str
    pago: PagoInversion | None
    dia_pago: int | None


class TextosFilaInversion(BaseModel):
    invertido: str
    desde: str | None
    titulo_rendimiento: str
    titulo_valor: str
    titulo_aporte: str
    titulo_retiro: str
    confirmar_eliminar: str


class Inversion(InvCruda):
    textos: TextosFilaInversion
    capitaliza_default: bool
    accion_principal: Literal["rendimiento", "valor"]
    ganancia: float
    ganancia_tono: Tono
    ganancia_signo: Signo
    ganancia_pct: float
    monto_retiro_total: float
    texto_tasa: str | None
    proximo_pago: ProximoPago | None
    rendimiento_esperado: float | None
    desactualizado: bool


class ResumenInversiones(BaseModel):
    total_actual: float
    ganancia: float
    ganancia_tono: Tono
    ganancia_signo: Signo
    ganancia_pct: float
    mostrar_ganancia: bool
    texto_ganancia: str
    segmentos: list[Segmento]
    fijas: list[Inversion]
    variables: list[Inversion]
    texto_posiciones: str
    texto_vacio_fijas: TextoVacio
    texto_vacio_variables: TextoVacio


class PreviewAporte(BaseModel):
    nuevo_valor_estimado: float
    texto_estimado: str
