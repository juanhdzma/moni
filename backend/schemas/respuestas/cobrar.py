from pydantic import BaseModel

from .comun import Segmento, Signo, TextoVacio, Tono


class CobrarCrudo(BaseModel):
    id: int
    nombre: str
    monto_prestado: float
    saldo_actual: float
    fecha: str
    fecha_cobro: str
    notas: str


class TextosFilaCobrar(BaseModel):
    detalle: str
    cobrado: str
    progreso: str
    fecha_cobro: str | None
    titulo_cobro: str
    titulo_prestar: str
    confirmar_eliminar: str


class PorCobrar(CobrarCrudo):
    fecha_formulario: str
    fecha_cobro_formulario: str
    textos: TextosFilaCobrar


class ResumenPorCobrar(BaseModel):
    total_actual: float
    items: list[PorCobrar]
    terminados: list[PorCobrar]
    titulo_terminados: str | None


class SegmentoTono(Segmento):
    tono: Tono


class ResumenMisActivos(BaseModel):
    total: float
    ganancia_tono: Tono
    ganancia_signo: Signo
    mostrar_ganancia: bool
    texto_ganancia: str
    texto_posiciones: str | None
    texto_cero: str | None
    texto_vacio: TextoVacio | None
    segmentos: list[SegmentoTono]
