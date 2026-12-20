from pydantic import BaseModel

from .comun import Signo, Tono


class ActivoCrudo(BaseModel):
    id: int
    nombre: str
    valor_inicial: float
    valor_actual: float
    fecha_adquisicion: str


class TextosFilaActivo(BaseModel):
    compra: str
    desde: str | None
    titulo_valor: str
    titulo_venta: str
    confirmar_eliminar: str


class Activo(ActivoCrudo):
    fecha_formulario: str
    textos: TextosFilaActivo
    cambio: float
    cambio_tono: Tono
    cambio_signo: Signo
    cambio_pct: float
    desactualizado: str | None


class ResumenActivos(BaseModel):
    total_actual: float
    items: list[Activo]


class PreviewVenta(BaseModel):
    vs_inicial: float
    vs_inicial_tono: Tono
    vs_inicial_signo: Signo
    vs_actual: float
    vs_actual_tono: Tono
    vs_actual_signo: Signo
