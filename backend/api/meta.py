from fastapi import APIRouter, Request

from ..calculos import dinero
from ..calculos.catalogo.constantes import (
    CLASES_PASIVO,
    DEFAULTS_FORMULARIOS,
    DESTINOS_RENDIMIENTO,
    ETIQUETAS_TIPO_CATEGORIA,
    FRANQUICIAS,
    HORA_AVISO,
    LIMITES,
    MODOS_PAGO,
    MONEDA,
    PAGOS_INVERSION,
    PALABRA_TRUNCATE,
    SERIES_EVOLUCION,
    TIPOS_INVERSION,
    TIPOS_RETIRO,
    TIPOS_TASA,
    TIPOS_TX,
    frase_aviso_diario,
)
from ..calculos.operaciones.listados import EFECTIVO_DEBITO, columnas_transaccion
from ..calculos.operaciones.frecuencias import opciones_frecuencia
from ..core.afectadas import DEL_BOOTSTRAP, TODAS
from ..core.truncate import textos_peligro
from ..schemas.meta import MetaOut
from ..seguridad.textos import CONFIRMAR_AGREGAR_PASSKEY, nombre_dispositivo

router = APIRouter()


@router.get("/api/meta", response_model=MetaOut)
def meta(request: Request):
    return {
        "frecuencias": opciones_frecuencia(),
        "franquicias": FRANQUICIAS,
        "tipos_manuales": [o for o in TIPOS_TX if o["editable"]],
        "tipos_categoria": ETIQUETAS_TIPO_CATEGORIA,
        "tipos_inversion": TIPOS_INVERSION,
        "tipos_tasa": TIPOS_TASA,
        "pagos_inversion": PAGOS_INVERSION,
        "clases_pasivo": CLASES_PASIVO,
        "modos_pago": MODOS_PAGO,
        "tipos_retiro": TIPOS_RETIRO,
        "destinos_rendimiento": DESTINOS_RENDIMIENTO,
        "series_evolucion": SERIES_EVOLUCION,
        "columnas_transaccion": columnas_transaccion(),
        "periodos": {
            "gastos": dinero.opciones_periodo(dinero.PERIODOS_GASTOS),
            "evolucion": dinero.opciones_periodo(dinero.PERIODOS_EVOLUCION_VISIBLES),
        },
        "defaults": {**DEFAULTS_FORMULARIOS, "etiqueta_efectivo": EFECTIVO_DEBITO},
        "push": {"frase": frase_aviso_diario(f"{HORA_AVISO}:00")},
        "limites": LIMITES,
        "truncate": {"palabra": PALABRA_TRUNCATE},
        "moneda": MONEDA,
        "textos": {
            "peligro": textos_peligro(),
            "seguridad": {"confirmar_agregar": CONFIRMAR_AGREGAR_PASSKEY},
        },
        "dispositivo": nombre_dispositivo(request.headers.get("user-agent", "")),
        "entidades": TODAS,
        "entidades_del_bootstrap": DEL_BOOTSTRAP,
    }
