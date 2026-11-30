from typing import Literal

from pydantic import BaseModel

from ..core.afectadas import TODAS
from .pasivo import ClasePasivo, Franquicia, ModoPago
from .inversion import PagoInversion, TipoInversion, TipoRetiro
from .recurrente import Frecuencia
from .validadores import ColumnaTx, PeriodoEvolucion, PeriodoGastos, SerieEvolucion, TasaTipo, TipoRec
from .respuestas.comun import Tono

Entidad = Literal[*TODAS]


class Opcion(BaseModel):
    value: str
    label: str


class OpcionConTono(Opcion):
    tono: Tono | None = None


class OpcionFrecuencia(Opcion):
    value: Frecuencia


class OpcionFranquicia(Opcion):
    value: Franquicia


class OpcionTipoTasa(Opcion):
    value: TasaTipo


class OpcionPeriodoGastos(Opcion):
    value: PeriodoGastos


class OpcionPeriodoEvolucion(Opcion):
    value: PeriodoEvolucion


class OpcionSerie(OpcionConTono):
    value: SerieEvolucion


class OpcionTipoInversion(OpcionConTono):
    value: TipoInversion
    campos: list[str]


class OpcionPagoInversion(OpcionConTono):
    value: PagoInversion
    requiere_dia: bool


class OpcionTipoTx(Opcion):
    value: TipoRec
    editable: bool
    permite_tarjeta: bool


class OpcionRetiro(OpcionConTono):
    value: TipoRetiro
    pide_saldo_queda: bool
    prellena_monto: bool


class OpcionClasePasivo(Opcion):
    value: ClasePasivo
    es_tarjeta: bool


class OpcionModoPago(Opcion):
    value: ModoPago
    placeholder_notas: str


class OpcionConAyuda(OpcionConTono):
    hint: str
    capitaliza: bool


class PeriodosMeta(BaseModel):
    gastos: list[OpcionPeriodoGastos]
    evolucion: list[OpcionPeriodoEvolucion]


class ColumnaBase(BaseModel):
    label: str
    dir_defecto: Literal[1, -1]
    oculta_en_movil: bool


class ColumnaOrdenable(ColumnaBase):
    col: ColumnaTx
    ordenable: Literal[True]


class ColumnaFija(ColumnaBase):
    col: Literal["metodo_pago"]
    ordenable: Literal[False]


class OrdenTx(BaseModel):
    col: ColumnaTx
    dir: Literal[1, -1]


class DefaultsMeta(BaseModel):
    frecuencia_recurrente: Frecuencia
    tipo_inversion: TipoInversion
    pago_inversion: PagoInversion
    tipo_tasa: TasaTipo
    clase_pasivo: ClasePasivo
    franquicia: Franquicia
    tipo_retiro: TipoRetiro
    tipo_tx: TipoRec
    periodo_gastos: PeriodoGastos
    periodo_evolucion: PeriodoEvolucion
    serie_evolucion: SerieEvolucion
    orden_tx: OrdenTx
    etiqueta_efectivo: str


class LimitesMeta(BaseModel):
    nombre: int
    descripcion: int
    notas: int
    dia_pago_max: int
    clave: int
    categoria: int


class TruncateMeta(BaseModel):
    palabra: str


class PushMeta(BaseModel):
    frase: str


class MonedaMeta(BaseModel):
    codigo: str
    simbolo: str


class TextosPeligro(BaseModel):
    nota: str
    descripcion_confirmar: str
    label_palabra: str
    error_palabra: str


class TextosSeguridad(BaseModel):
    confirmar_agregar: str


class TextosMeta(BaseModel):
    peligro: TextosPeligro
    seguridad: TextosSeguridad


class MetaOut(BaseModel):
    frecuencias: list[OpcionFrecuencia]
    franquicias: list[OpcionFranquicia]
    tipos_manuales: list[OpcionTipoTx]
    tipos_categoria: list[OpcionConTono]
    tipos_inversion: list[OpcionTipoInversion]
    tipos_tasa: list[OpcionTipoTasa]
    pagos_inversion: list[OpcionPagoInversion]
    clases_pasivo: list[OpcionClasePasivo]
    modos_pago: list[OpcionModoPago]
    tipos_retiro: list[OpcionRetiro]
    destinos_rendimiento: list[OpcionConAyuda]
    series_evolucion: list[OpcionSerie]
    columnas_transaccion: list[ColumnaOrdenable | ColumnaFija]
    periodos: PeriodosMeta
    defaults: DefaultsMeta
    push: PushMeta
    limites: LimitesMeta
    truncate: TruncateMeta
    moneda: MonedaMeta
    textos: TextosMeta
    dispositivo: str
    entidades: list[Entidad]
    entidades_del_bootstrap: list[Entidad]
