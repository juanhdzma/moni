from typing import Literal

from pydantic import BaseModel

from ..meta import Opcion
from ..validadores import TipoRec, TipoTx
from .comun import Frase, Segmento, Signo, TextoVacio, Tono


class TxBase(BaseModel):
    id: int
    fecha: str
    tipo: TipoTx
    categoria: str
    descripcion: str


class TxCruda(TxBase):
    monto: float
    notas: str
    tarjeta_id: int | None


class TxDerivados(BaseModel):
    monto_firmado: float
    monto_signo: Signo
    tarjeta_nombre: str | None
    metodo_pago: str
    editable: bool
    tono: Tono
    icono_url: str


class Tx(TxDerivados, TxCruda):
    pass


class FilaTx(TxDerivados, TxBase):
    tipo_label: str
    aria_editar: str
    grupo: str | None


class FiltrosTx(BaseModel):
    mes: str
    cat: str


class OpcionesListadoTx(BaseModel):
    meses: list[Opcion]
    categorias: list[str]
    tipos: list[Opcion]


class PillTx(BaseModel):
    campo: Literal["mes", "tipo", "cat"]
    label: str


class ResumenTx(BaseModel):
    neto: float
    neto_tono: Tono
    neto_signo: Signo
    dato: Frase | None
    texto_cero: str | None
    segmentos: list[Segmento]
    titulo: str


class ListadoTx(BaseModel):
    items: list[FilaTx]
    siguiente_limite: int | None
    texto_ver_mas: str | None
    hay_movimientos: bool
    filtros: FiltrosTx
    opciones: OpcionesListadoTx
    pills: list[PillTx]
    resumen: ResumenTx
    texto_vacio: TextoVacio


class TarjetaOpcion(BaseModel):
    id: int
    nombre: str


class CategoriasPorTipo(BaseModel):
    ingreso: list[str]
    gasto: list[str]


class CategoriaPorDefecto(BaseModel):
    ingreso: str
    gasto: str


class InicialTx(BaseModel):
    tipo: TipoRec
    categoria: str
    tarjeta_id: int | None
    fecha: str


class OpcionesTx(BaseModel):
    tarjetas: list[TarjetaOpcion]
    categorias: CategoriasPorTipo
    categoria_default: CategoriaPorDefecto
    inicial: InicialTx
