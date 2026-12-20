import logging

from fastapi import APIRouter, Response

from ..calculos import operaciones
from ..calculos.catalogo.constantes import con_clase
from ..calculos.base.numeros import pesos
from ..core.reloj import fecha_o_hoy, hoy_bogota
from ..calculos.operaciones import frases_pasivo as frases, movimientos
from ..core.afectadas import PASIVOS, afectar, con_movimiento, con_op_oculta
from ..core.db import conexion
from ..core.estado import coleccion
from ..core.ops_ocultas import ocultar_op
from ..core.pasivos import tiene_tx_ligadas
from ..core.persistencia import persistir_cambio
from ..core.sql import (
    PASIVO_COLS, actualizar_columnas, get_row, guardar_y_leer, iniciar_escritura, insert_row, insert_tx, update_row,
)
from ..schemas.pasivo import AdelantoPreview, PasivoAdelanto, PasivoCrear, PasivoIn, PasivoPago
from ..schemas.previews import PagoPreview
from ..schemas.respuestas.pasivos import Pasivo, PasivoCruda, PreviewAdelanto, PreviewPago, ResumenPasivos
from ..schemas.validadores import Id
from .lecturas import register_lectura

logger = logging.getLogger("moni")
router = APIRouter()
register_lectura(router, "pasivo", "pasivos", Pasivo, frases.con_frases_pasivo)


def _guardar_y_leer_pasivo(conn, pasivo_id: int) -> dict:
    return con_clase(guardar_y_leer(conn, "pasivos", pasivo_id))


def _datos_pasivo(body: PasivoIn, anterior: dict | None) -> dict:
    datos = operaciones.normalizar_tasa(body.model_dump(exclude={"crear_tx"}))
    return operaciones.completar_pasivo(datos, anterior, body.model_fields_set, hoy_bogota())


@router.post("/api/pasivo", name="create_pasivo", response_model=PasivoCruda)
def crear_pasivo(body: PasivoCrear, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        data = _datos_pasivo(body, None)
        pasivo_id = insert_row(conn, "pasivos", PASIVO_COLS, data)
        if body.crear_tx:
            insert_tx(conn, **movimientos.tx_credito_recibido(data))
        afectar(response, *con_movimiento(PASIVOS, body.crear_tx))
        return _guardar_y_leer_pasivo(conn, pasivo_id)


@router.put("/api/pasivo/{row_id:int}", name="update_pasivo", response_model=PasivoCruda)
def actualizar_pasivo(row_id: Id, body: PasivoIn, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        actual = get_row(conn, "pasivos", row_id)
        data = _datos_pasivo(body, actual)
        movimientos.validar_cambio_de_tipo(bool(actual["es_tarjeta"]), data["es_tarjeta"], tiene_tx_ligadas(conn, row_id))
        update_row(conn, "pasivos", PASIVO_COLS, row_id, data)
        afectar(response, PASIVOS)
        return _guardar_y_leer_pasivo(conn, row_id)


@router.delete("/api/pasivo/{row_id:int}", status_code=204, name="delete_pasivo")
def borrar_pasivo(row_id: Id, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        get_row(conn, "pasivos", row_id)
        actualizar_columnas(conn, "pasivos", row_id, {"eliminado": 1})
        conn.commit()
        logger.info("pasivo borrado id=%s", row_id)
        afectar(response, PASIVOS)


@router.post("/api/pasivo/{row_id:int}/pago", response_model=PasivoCruda)
def pagar_pasivo(row_id: Id, body: PasivoPago, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        pasivo = get_row(conn, "pasivos", row_id)
        pago = movimientos.aplicar_pago(
            pasivo, modo=body.modo, total_pagado=body.total_pagado, nuevo_saldo=body.nuevo_saldo,
            fecha=fecha_o_hoy(body.fecha, hoy_bogota()), notas=body.notas,
            registrar_tx=body.registrar_tx,
        )
        cambios = {"saldo_actual": pago.saldo_actual, "total_intereses": pasivo["total_intereses"] + pago.intereses}
        if pago.proxima_cuota is not None:
            cambios["proxima_cuota"] = pago.proxima_cuota
        persistir_cambio(conn, "pasivos", row_id, cambios, pago.tx and {**pago.tx, "pasivo_id": row_id})
        ocultar_op(conn, body.op_clave)
        afectar(response, *con_op_oculta(con_movimiento(PASIVOS, body.registrar_tx), body.op_clave))
        fila = _guardar_y_leer_pasivo(conn, row_id)
        logger.info("pago registrado pasivo=%s modo=%s con_tx=%s", row_id, body.modo, body.registrar_tx)
        return fila


@router.post("/api/pasivo/{row_id:int}/adelanto", response_model=PasivoCruda)
def pedir_adelanto(row_id: Id, body: PasivoAdelanto, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        tarjeta = get_row(conn, "pasivos", row_id)
        adelanto = movimientos.aplicar_adelanto(
            tarjeta, monto=body.monto, nuevo_saldo=body.nuevo_saldo, disponible_nuevo=body.disponible_nuevo,
            registrar_tx=body.registrar_tx, fecha=fecha_o_hoy(body.fecha, hoy_bogota()), notas=body.notas,
        )
        persistir_cambio(conn, "pasivos", row_id, {"saldo_actual": pesos(adelanto.saldo_actual)}, adelanto.tx)
        pasivo = _guardar_y_leer_pasivo(conn, row_id)
        afectar(response, *con_movimiento(PASIVOS, body.registrar_tx))
        logger.info("adelanto registrado tarjeta=%s con_tx=%s", row_id, body.registrar_tx)
        return pasivo


@router.post("/api/pasivo/{row_id:int}/pago/preview", response_model=PreviewPago | None)
def pago_preview(row_id: Id, body: PagoPreview):
    with conexion() as conn:
        pasivo = get_row(conn, "pasivos", row_id)
        return operaciones.preview_pago(pasivo["saldo_actual"], body.total_pagado, body.nuevo_saldo)


@router.post("/api/pasivo/{row_id:int}/adelanto/preview", response_model=PreviewAdelanto)
def adelanto_preview(row_id: Id, body: AdelantoPreview):
    with conexion() as conn:
        pasivo = get_row(conn, "pasivos", row_id)
        return movimientos.preview_adelanto(pasivo, body.monto, body.nuevo_saldo, body.disponible_nuevo)


@router.get("/api/pasivos/resumen", response_model=ResumenPasivos)
def pasivos_resumen():
    with conexion() as conn:
        resumen = operaciones.resumen_pasivos(coleccion(conn, "pasivos", hoy_bogota()))
        return frases.con_frases(resumen)
