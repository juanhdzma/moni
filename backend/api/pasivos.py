import logging

from fastapi import APIRouter, Response

from ..calculos.catalogo.constantes import SIMBOLO
from ..calculos import operaciones
from ..calculos.catalogo.constantes import clase_pasivo_de
from ..calculos.base.fechas import ahora_bogota_iso, fecha_o_ahora, hoy_bogota
from ..calculos.operaciones import asientos, frases_pasivo as frases, movimientos
from ..core.afectadas import PASIVOS, TRANSACCIONES, afectar, con_movimiento, con_op_oculta
from ..core.db import conexion
from ..core.estado import coleccion, detalle
from ..core.ops_ocultas import ocultar_op
from ..core.sql import (
    iniciar_escritura,
    aplicar_pago_pasivo, desligar_tx, fijar_saldo, get_row, guardar_y_leer, insert_row, insert_tx, tiene_tx_ligadas, update_row,
)
from ..core.sql import PASIVO_COLS
from ..schemas.pasivo import AdelantoPreview, PasivoAdelanto, PasivoCrear, PasivoIn, PasivoPago
from ..schemas.previews import PagoPreview
from ..schemas.respuestas.pasivos import Pasivo, PasivoCruda, PreviewAdelanto, PreviewPago, ResumenPasivos
from .lecturas import register_borrado

logger = logging.getLogger("moni")
router = APIRouter()

register_borrado(router, "pasivo", "pasivos", (PASIVOS, TRANSACCIONES), desligar_tx)


def _guardar_y_leer_pasivo(conn, pasivo_id: int) -> dict:
    fila = guardar_y_leer(conn, "pasivos", pasivo_id)
    return {**fila, "es_tarjeta": bool(fila["es_tarjeta"]), "clase_pasivo": clase_pasivo_de(fila["es_tarjeta"])}


@router.get("/api/pasivo/{row_id:int}", name="get_pasivo", response_model=Pasivo)
def leer_pasivo(row_id: int):
    with conexion() as conn:
        pasivo = detalle(conn, "pasivos", row_id, hoy_bogota())
        return {**pasivo, "frases": frases.frases_pasivo(pasivo, SIMBOLO)}


@router.post("/api/pasivo", name="create_pasivo", response_model=PasivoCruda)
def crear_pasivo(body: PasivoCrear, response: Response):
    with conexion() as conn:
        data = operaciones.completar_pasivo(operaciones.normalizar_tasa(body.model_dump(exclude={"crear_tx"})), hoy_bogota())
        pasivo_id = insert_row(conn, "pasivos", PASIVO_COLS, data)
        if body.crear_tx:
            insert_tx(conn, **movimientos.tx_credito_recibido(data))
        afectar(response, *con_movimiento(PASIVOS, body.crear_tx))
        return _guardar_y_leer_pasivo(conn, pasivo_id)


@router.put("/api/pasivo/{row_id:int}", name="update_pasivo", response_model=PasivoCruda)
def actualizar_pasivo(row_id: int, body: PasivoIn, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        data = operaciones.normalizar_tasa(body.model_dump())
        actual = get_row(conn, "pasivos", row_id)
        movimientos.validar_cambio_de_tipo(bool(actual["es_tarjeta"]), data["es_tarjeta"], tiene_tx_ligadas(conn, row_id))
        update_row(conn, "pasivos", PASIVO_COLS, row_id, data)
        afectar(response, PASIVOS)
        return _guardar_y_leer_pasivo(conn, row_id)


@router.post("/api/pasivo/{row_id:int}/pago", response_model=PasivoCruda)
def pagar_pasivo(row_id: int, body: PasivoPago, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        pasivo = get_row(conn, "pasivos", row_id)
        pago = movimientos.aplicar_pago(
            pasivo, total_pagado=body.total_pagado, nuevo_saldo=body.nuevo_saldo, intereses=body.intereses,
            avanzar_cuota=body.modo == "cuota", liquidar=body.modo == "liquidar", fecha=fecha_o_ahora(body.fecha), descripcion=body.descripcion,
            notas=body.notas, simbolo=SIMBOLO,
        )
        aplicar_pago_pasivo(conn, row_id, pago.saldo_actual, pago.intereses, pago.proxima_cuota)
        if body.registrar_tx:
            insert_tx(conn, **pago.tx)
        ocultar_op(conn, body.op_clave, ahora_bogota_iso())
        afectar(response, *con_op_oculta(con_movimiento(PASIVOS, body.registrar_tx), body.op_clave))
        return _guardar_y_leer_pasivo(conn, row_id)


@router.post("/api/pasivo/{row_id:int}/adelanto", response_model=PasivoCruda)
def pedir_adelanto(row_id: int, body: PasivoAdelanto, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        tarjeta = get_row(conn, "pasivos", row_id)
        nuevo_saldo = movimientos.saldo_tras_adelanto(tarjeta["cupo"], body.nuevo_saldo, body.disponible_nuevo)
        movimientos.validar_adelanto(bool(tarjeta["es_tarjeta"]), tarjeta["saldo_actual"], nuevo_saldo)
        fijar_saldo(conn, row_id, nuevo_saldo)
        if body.registrar_tx:
            insert_tx(conn, **asientos.tx_adelanto_tarjeta(
                tarjeta["nombre"], body.monto, fecha_o_ahora(body.fecha), body.descripcion, body.notas
            ))
        pasivo = _guardar_y_leer_pasivo(conn, row_id)
        afectar(response, *con_movimiento(PASIVOS, body.registrar_tx))
        logger.info(
            "tarjeta %s: adelanto %.2f, saldo_actual %.2f -> %.2f",
            row_id, body.monto, tarjeta["saldo_actual"], nuevo_saldo,
        )
        return pasivo


@router.post("/api/pasivo/{row_id:int}/pago/preview", response_model=PreviewPago | None)
def pago_preview(row_id: int, body: PagoPreview):
    with conexion() as conn:
        pasivo = get_row(conn, "pasivos", row_id)
        return operaciones.preview_pago(pasivo["saldo_actual"], body.total_pagado, body.nuevo_saldo)


@router.post("/api/pasivo/{row_id:int}/adelanto/preview", response_model=PreviewAdelanto)
def adelanto_preview(row_id: int, body: AdelantoPreview):
    with conexion() as conn:
        pasivo = get_row(conn, "pasivos", row_id)
        nuevo_saldo = movimientos.saldo_tras_adelanto(pasivo["cupo"], body.nuevo_saldo, body.disponible_nuevo)
        return {
            "nuevo_saldo": nuevo_saldo,
            "comision": operaciones.comision_adelanto(pasivo["saldo_actual"], body.monto, nuevo_saldo),
        }


@router.get("/api/pasivos/resumen", response_model=ResumenPasivos)
def pasivos_resumen():
    with conexion() as conn:
        resumen = operaciones.resumen_pasivos(coleccion(conn, "pasivos", hoy_bogota()))
        return frases.con_frases(resumen, SIMBOLO)
