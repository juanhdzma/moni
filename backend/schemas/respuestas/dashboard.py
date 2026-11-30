from typing import Literal

from pydantic import BaseModel

from ..validadores import TipoTx
from .comun import Frase, Signo, TextoVacio, Tono


class ParteResumen(BaseModel):
    id: Literal["activos", "inversiones", "porCobrar", "cartera", "pasivos"]
    nombre: str
    valor_firmado: float
    valor_signo: Signo
    proporcion: float
    detalle: str
    tono: Tono


class ResumenDashboard(BaseModel):
    patrimonio: float
    patrimonio_tono: Tono
    patrimonio_signo: Signo
    proy_delta: float
    proy_delta_tono: Tono
    proy_delta_signo: Signo
    texto_proyeccion: str
    partes: list[ParteResumen]
    texto_vacio: TextoVacio | None


class PuntoEvolucion(BaseModel):
    mes: str
    valor: float


class Evolucion(BaseModel):
    puntos: list[PuntoEvolucion]
    nombre_serie: str
    tono: Tono
    descripcion_grafico: str
    frase: Frase


class MesEntroSalio(BaseModel):
    mes: str
    entro: float
    salio: float


class EsteMes(BaseModel):
    ingresos: float
    gastos: float
    gastos_firmado: float
    quedo: float
    tono_ingresos: Tono
    tono_gastos: Tono
    tono_quedo: Tono
    signo_ingresos: Signo
    signo_gastos: Signo
    signo_quedo: Signo
    titulo: str
    etiqueta_ingresos: str
    etiqueta_gastos: str
    titulo_quedo: str
    texto_tarjeta: str
    frase: Frase
    descripcion_grafico: str
    meses: list[MesEntroSalio]


class DetalleGasto(BaseModel):
    id: int
    fecha: str
    descripcion: str
    categoria: str
    monto: float


class CategoriaGasto(BaseModel):
    categoria: str
    valor: float
    detalle: list[DetalleGasto]
    restantes_texto: str | None
    pct: float


class GastosPeriodo(BaseModel):
    total: float
    texto_vacio: str
    texto_total: str
    frase: Frase | None
    categorias: list[CategoriaGasto]


class Movimiento(BaseModel):
    id: int
    fecha: str
    tipo: TipoTx
    categoria: str
    descripcion: str
    monto_firmado: float
    monto_signo: Signo
    tono: Tono


class Movimientos(BaseModel):
    items: list[Movimiento]
    texto_vacio: TextoVacio


class EquivalenciaTasa(BaseModel):
    texto: str | None
