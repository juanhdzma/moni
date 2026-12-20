from pydantic import BaseModel

from ..recurrente import Frecuencia
from ..validadores import TipoRec
from .comun import Frase, ProximoPago, Segmento, Signo, TextoVacio, Tono


class RecCruda(BaseModel):
    id: int
    nombre: str
    tipo: TipoRec
    monto: float
    frecuencia: Frecuencia
    activo: bool
    fecha_inicio: str
    notas: str


class TextosFilaRecurrente(BaseModel):
    detalle: str
    accion_alternar: str
    aria_alternar: str
    titulo_registrar: str
    confirmar_eliminar: str


class Recurrente(RecCruda):
    fecha_formulario: str
    textos: TextosFilaRecurrente
    mensual_tono: Tono
    mensual: float
    proximo_pago: ProximoPago | None
    categoria_sugerida: str


class ResumenRecurrentes(BaseModel):
    neto_mensual: float
    neto_mensual_tono: Tono
    neto_mensual_signo: Signo
    dato: Frase | None
    segmentos: list[Segmento]
    ingresos: list[Recurrente]
    gastos: list[Recurrente]
    texto_vacio: TextoVacio | None
    texto_cero: str | None


class Pausa(BaseModel):
    id: int
    activo: bool
