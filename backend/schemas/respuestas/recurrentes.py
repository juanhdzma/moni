from typing import Literal

from pydantic import BaseModel

from .comun import Frase, ProximoPago, Segmento, Signo, TextoVacio, Tono


class RecCruda(BaseModel):
    id: int
    nombre: str
    tipo: Literal["ingreso", "gasto"]
    monto: float
    frecuencia: str
    activo: int
    fecha_inicio: str
    notas: str


class TextosFilaRecurrente(BaseModel):
    accion_alternar: str
    aria_alternar: str
    titulo_registrar: str
    confirmar_eliminar: str


class Recurrente(RecCruda):
    textos: TextosFilaRecurrente
    mensual_tono: Tono
    activo: bool
    frecuencia_label: str
    mensual: float
    proximo_pago: ProximoPago | None
    categoria_sugerida: str


class ResumenRecurrentes(BaseModel):
    neto_mensual: float
    neto_mensual_tono: Tono
    neto_mensual_signo: Signo
    dato: Frase
    segmentos: list[Segmento]
    ingresos: list[Recurrente]
    gastos: list[Recurrente]
    texto_vacio_ingresos: TextoVacio
    texto_vacio_gastos: TextoVacio


class Pausa(BaseModel):
    id: int
    activo: bool
