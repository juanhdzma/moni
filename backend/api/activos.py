import logging

from fastapi import APIRouter, Response

from ..calculos import operaciones
from ..calculos.operaciones import asientos, movimientos
from ..calculos.operaciones.textos import con_textos_activo
from ..core.reloj import fecha_o_hoy, hoy_bogota
from ..core.afectadas import ACTIVOS, afectar, con_movimiento
from ..core.db import conexion
from ..core.estado import coleccion
from ..core.persistencia import persistir_cambio
from ..core.sql import (
    ACTIVO_COLS, actualizar_columnas, get_row, guardar_y_leer, iniciar_escritura, insert_row, insert_tx, update_row,
)
from ..schemas.activo import ActivoCrear, ActivoIn, ActivoValor, ActivoVenta
from ..schemas.previews import NuevoValor, PrecioPreview
from ..schemas.respuestas.activos import Activo, ActivoCrudo, PreviewVenta, ResumenActivos
from ..schemas.respuestas.comun import Ok, PreviewValor
from ..schemas.validadores import Id
from .lecturas import register_borrado, register_lectura

logger = logging.getLogger("moni")
router = APIRouter()
register_lectura(router, "activo", "activos", Activo, con_textos_activo)
register_borrado(router, "activo", "activos", (ACTIVOS,))


def _datos_activo(body: ActivoIn, anterior: dict | None) -> dict:
    datos = body.model_dump(exclude={"crear_tx"})
    return operaciones.completar_activo(datos, anterior, body.model_fields_set, hoy_bogota())


@router.post("/api/activo", name="create_activo", response_model=ActivoCrudo)
def crear_activo(body: ActivoCrear, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        datos = _datos_activo(body, None)
        activo_id = insert_row(conn, "activos", ACTIVO_COLS, datos)
        if body.crear_tx:
            insert_tx(conn, **asientos.tx_compra_activo(datos))
        afectar(response, *con_movimiento(ACTIVOS, body.crear_tx))
        return guardar_y_leer(conn, "activos", activo_id)


@router.put("/api/activo/{row_id:int}", name="update_activo", response_model=ActivoCrudo)
def actualizar_activo(row_id: Id, body: ActivoIn, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        datos = _datos_activo(body, get_row(conn, "activos", row_id))
        update_row(conn, "activos", ACTIVO_COLS, row_id, datos)
        afectar(response, ACTIVOS)
        return guardar_y_leer(conn, "activos", row_id)


@router.post("/api/activo/{row_id:int}/valor", response_model=ActivoCrudo)
def actualizar_valor(row_id: Id, body: ActivoValor, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        get_row(conn, "activos", row_id)
        actualizar_columnas(conn, "activos", row_id, movimientos.aplicar_valor(body.nuevo_valor, fecha_o_hoy(body.fecha, hoy_bogota())))
        afectar(response, ACTIVOS)
        fila = guardar_y_leer(conn, "activos", row_id)
        logger.info("valor actualizado bien=%s", row_id)
        return fila


@router.post("/api/activo/{row_id:int}/venta", response_model=Ok)
def vender_activo(row_id: Id, body: ActivoVenta, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        activo = get_row(conn, "activos", row_id)
        cambio = movimientos.aplicar_venta(
            activo, body.precio, fecha_o_hoy(body.fecha, hoy_bogota()), body.notas, body.registrar_tx
        )
        persistir_cambio(conn, "activos", row_id, cambio.cambios, cambio.tx, borrar=cambio.borrar)
        conn.commit()
        logger.info("venta registrada bien=%s con_tx=%s", row_id, body.registrar_tx)
        afectar(response, *con_movimiento(ACTIVOS, body.registrar_tx))
        return {"ok": True}


@router.post("/api/activo/{row_id:int}/valor/preview", response_model=PreviewValor | None)
def activo_valor_preview(row_id: Id, body: NuevoValor):
    with conexion() as conn:
        activo = get_row(conn, "activos", row_id)
        return operaciones.preview_cambio_valor(body.nuevo_valor, activo["valor_actual"], activo["valor_inicial"])


@router.post("/api/activo/{row_id:int}/venta/preview", response_model=PreviewVenta | None)
def activo_venta_preview(row_id: Id, body: PrecioPreview):
    with conexion() as conn:
        activo = get_row(conn, "activos", row_id)
        return operaciones.preview_venta_activo(activo, body.precio)


@router.get("/api/activos/resumen", response_model=ResumenActivos)
def activos_resumen():
    with conexion() as conn:
        return operaciones.resumen_activos(coleccion(conn, "activos", hoy_bogota()))
