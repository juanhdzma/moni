from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field, StringConstraints, field_validator

from ..calculos.catalogo.constantes import (
    CATEGORIA_LARGO_MAX,
    DESCRIPCION_LARGO_MAX,
    DIA_PAGO_MAX,
    ID_MAX,
    MONTO_MAX,
    NOMBRE_LARGO_MAX,
    NOTAS_LARGO_MAX,
    SERIES_EVOLUCION,
    TASA_MAX,
    TIPOS_TASA,
    TIPOS_TX,
    TIPOS_TX_EDITABLES,
    valores,
)
from ..calculos.dinero import PERIODOS_EVOLUCION_VISIBLES, PERIODOS_GASTOS
from ..calculos.base.fechas import es_fecha_iso, normalizar_fecha
from ..calculos.operaciones.listados import COLUMNAS_ORDEN
from ..calculos.base.numeros import pesos
from ..calculos.operaciones.proximas import parse_clave

TipoTx = Literal[valores(TIPOS_TX)]
TipoRec = Literal[TIPOS_TX_EDITABLES]
ColumnaTx = Literal[COLUMNAS_ORDEN]


def _entero_si_se_puede(v):
    try:
        return int(v)
    except ValueError:
        return v


MesFiltro = Annotated[str, StringConstraints(pattern=r"^(\d{4}-(0[1-9]|1[0-2]))?$")]
CategoriaFiltro = Annotated[str, StringConstraints(max_length=CATEGORIA_LARGO_MAX)]
DireccionOrden = Annotated[Literal[1, -1], BeforeValidator(_entero_si_se_puede)]
TasaTipo = Literal[valores(TIPOS_TASA)]
SerieEvolucion = Literal[valores(SERIES_EVOLUCION)]
PeriodoGastos = Literal[PERIODOS_GASTOS]
PeriodoEvolucion = Literal[PERIODOS_EVOLUCION_VISIBLES]


class Entrada(BaseModel):
    model_config = ConfigDict(extra="forbid")


def _a_pesos(v: float) -> float:
    redondeado = pesos(v)
    if redondeado <= 0:
        raise ValueError("Debe ser mayor que 0")
    return redondeado


Id = Annotated[int, Field(ge=1, le=ID_MAX)]
MontoPesos = Annotated[float, Field(gt=0, le=MONTO_MAX, allow_inf_nan=False), AfterValidator(_a_pesos)]
MontoCero = Annotated[float, Field(ge=0, le=MONTO_MAX, allow_inf_nan=False), AfterValidator(pesos)]
Saldo = Annotated[float, Field(ge=-MONTO_MAX, le=MONTO_MAX, allow_inf_nan=False), AfterValidator(pesos)]
Tasa = Annotated[float, Field(ge=0, le=TASA_MAX, allow_inf_nan=False)]
Nombre = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=NOMBRE_LARGO_MAX)]
NombreCategoria = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=CATEGORIA_LARGO_MAX)]
DiaDelMes = Annotated[int, Field(ge=1, le=DIA_PAGO_MAX)]
Descripcion = Annotated[str, Field(max_length=DESCRIPCION_LARGO_MAX)]
Notas = Annotated[str, Field(max_length=NOTAS_LARGO_MAX)]


def _check_clave(v: str | None) -> str | None:
    if v is not None:
        parse_clave(v)
    return v


def validar_fecha(v: str, *, requerida: bool) -> str:
    v = (v or "").strip()
    if not v:
        if requerida:
            raise ValueError("Este valor es requerido")
        return ""
    if not es_fecha_iso(v):
        raise ValueError("Usa una fecha válida en formato año-mes-día, por ejemplo 2026-01-31")
    return normalizar_fecha(v)[:10]


FechaOpcional = Annotated[str, AfterValidator(lambda v: validar_fecha(v, requerida=False))]


def _vacio_a_nulo(v):
    return None if v == "" else v


def vacio_a_nulo(*fields: str):
    return field_validator(*fields, mode="before")(_vacio_a_nulo)


def clave_opcional(*fields: str):
    return field_validator(*fields)(_check_clave)


class ConOpClave(Entrada):
    op_clave: str | None = None

    _v_clave = clave_opcional("op_clave")


class Movimiento(Entrada):
    fecha: FechaOpcional = ""
    notas: Notas = ""
    registrar_tx: bool = True
