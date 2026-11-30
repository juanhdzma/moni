from pydantic import BaseModel

from .comun import Categorias


class Alertas(BaseModel):
    activos: bool
    inversiones: bool


class Bootstrap(BaseModel):
    hoy: str
    ahora: str
    categorias: Categorias
    alertas: Alertas
    mostrar_intro: bool


class PasivoBackup(BaseModel):
    id: int
    nombre: str
    monto_inicial: float
    saldo_actual: float
    tasa_ea: float
    cuota_mensual: float
    fecha_inicio: str
    proxima_cuota: str
    es_tarjeta: int
    cupo: float
    franquicia: str
    total_intereses: float


class InversionBackup(BaseModel):
    id: int
    nombre: str
    tipo: str
    monto_invertido: float
    valor_actual: float
    tasa_ea: float | None
    fecha_inicio: str
    pago: str | None
    dia_pago: int | None
    valor_actualizado_en: str


class ActivoBackup(BaseModel):
    id: int
    nombre: str
    valor_inicial: float
    valor_actual: float
    fecha_adquisicion: str
    valor_actualizado_en: str


class RecurrenteBackup(BaseModel):
    id: int
    nombre: str
    tipo: str
    monto: float
    frecuencia: str
    activo: int
    fecha_inicio: str
    notas: str


class CobrarBackup(BaseModel):
    id: int
    nombre: str
    monto_prestado: float
    saldo_actual: float
    fecha: str
    fecha_cobro: str
    notas: str


class CarteraBackup(BaseModel):
    id: int
    base: float


class TransaccionBackup(BaseModel):
    id: int
    fecha: str
    tipo: str
    categoria: str
    descripcion: str
    monto: float
    notas: str
    tarjeta_id: int | None


class CategoriaBackup(BaseModel):
    tipo: str
    nombre: str


class OpOcultaBackup(BaseModel):
    clave: str
    tipo: str
    fuente_id: int
    fecha: str
    creada_en: str


class Backup(BaseModel):
    pasivos: list[PasivoBackup]
    inversiones: list[InversionBackup]
    activos: list[ActivoBackup]
    recurrentes: list[RecurrenteBackup]
    por_cobrar: list[CobrarBackup]
    transacciones: list[TransaccionBackup]
    cartera: list[CarteraBackup]
    categorias: list[CategoriaBackup]
    ops_ocultas: list[OpOcultaBackup]


class ConteosImport(BaseModel):
    pasivos: int
    inversiones: int
    activos: int
    recurrentes: int
    por_cobrar: int
    transacciones: int
    cartera: int
    categorias: int
    ops_ocultas: int


class ResultadoImport(BaseModel):
    counts: ConteosImport
    texto: str
