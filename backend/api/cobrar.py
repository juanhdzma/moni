import logging

from fastapi import APIRouter, Response

from ..calculos.catalogo.constantes import SIMBOLO
from ..calculos import operaciones
from ..calculos.base.fechas import ahora_bogota_iso, fecha_o_ahora, hoy_bogota
from ..calculos.operaciones import asientos, cobrar
from ..core.afectadas import POR_COBRAR, afectar, con_movimiento, con_op_oculta
from ..core.db import conexion
from ..core.estado import cargar_estado, coleccion
from ..core.ops_ocultas import ocultar_op
from ..core.sql import (
    COBRAR_COLS, actualizar_columnas, get_row, guardar_y_leer, iniciar_escritura, insert_row, insert_tx, update_row,
)
from ..schemas.cobrar import CobrarCrear, CobrarIn, Cobro, Prestamo
from ..schemas.respuestas.cobrar import CobrarCrudo, PorCobrar, ResumenMisActivos, ResumenPorCobrar
from .lecturas import register_borrado, register_lectura

logger = logging.getLogger("moni")
router = APIRouter()
register_lectura(router, "cobrar", "por_cobrar", PorCobrar, cobrar.con_textos_cobrar)
register_borrado(router, "cobrar", "por_cobrar", (POR_COBRAR,))


def _datos(body: CobrarIn) -> dict:
    datos = body.model_dump(exclude={"crear_tx"})
    return {**datos, "fecha": datos["fecha"] or hoy_bogota().isoformat()}


@router.post("/api/cobrar", name="create_cobrar", response_model=CobrarCrudo)
def crear_cobrar(body: CobrarCrear, response: Response):
    with conexion() as conn:
        datos = _datos(body)
        row_id = insert_row(conn, "por_cobrar", COBRAR_COLS, datos)
        if body.crear_tx:
            insert_tx(conn, **asientos.tx_prestamo(datos["nombre"], datos["monto_prestado"], datos["fecha"], datos["notas"]))
        afectar(response, *con_movimiento(POR_COBRAR, body.crear_tx))
        return guardar_y_leer(conn, "por_cobrar", row_id)


@router.put("/api/cobrar/{row_id:int}", name="update_cobrar", response_model=CobrarCrudo)
def actualizar_cobrar(row_id: int, body: CobrarIn, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        update_row(conn, "por_cobrar", COBRAR_COLS, row_id, _datos(body))
        afectar(response, POR_COBRAR)
        return guardar_y_leer(conn, "por_cobrar", row_id)


@router.post("/api/cobrar/{row_id:int}/cobro", response_model=CobrarCrudo)
def registrar_cobro(row_id: int, body: Cobro, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        fila = get_row(conn, "por_cobrar", row_id)
        actualizar_columnas(conn, "por_cobrar", row_id, cobrar.aplicar_cobro(fila, body.monto))
        if body.registrar_tx:
            insert_tx(conn, **asientos.tx_cobro(fila["nombre"], body.monto, fecha_o_ahora(body.fecha), body.notas))
        ocultar_op(conn, body.op_clave, ahora_bogota_iso())
        afectar(response, *con_op_oculta(con_movimiento(POR_COBRAR, body.registrar_tx), body.op_clave))
        logger.info("cobro registrado id=%s con_tx=%s", row_id, body.registrar_tx)
        return guardar_y_leer(conn, "por_cobrar", row_id)


@router.post("/api/cobrar/{row_id:int}/prestar", response_model=CobrarCrudo)
def prestar_mas(row_id: int, body: Prestamo, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        fila = get_row(conn, "por_cobrar", row_id)
        actualizar_columnas(conn, "por_cobrar", row_id, cobrar.aplicar_prestamo(fila, body.monto))
        if body.registrar_tx:
            insert_tx(conn, **asientos.tx_prestamo(fila["nombre"], body.monto, fecha_o_ahora(body.fecha), body.notas))
        afectar(response, *con_movimiento(POR_COBRAR, body.registrar_tx))
        logger.info("prestamo ampliado id=%s con_tx=%s", row_id, body.registrar_tx)
        return guardar_y_leer(conn, "por_cobrar", row_id)


@router.get("/api/por-cobrar/resumen", response_model=ResumenPorCobrar)
def por_cobrar_resumen():
    with conexion() as conn:
        return operaciones.resumen_por_cobrar(coleccion(conn, "por_cobrar", hoy_bogota()), SIMBOLO)


@router.get("/api/mis-activos/resumen", response_model=ResumenMisActivos)
def mis_activos_resumen():
    with conexion() as conn:
        estado = cargar_estado(conn, hoy_bogota(), ("inversiones", "activos", "por_cobrar", "transacciones", "cartera"))
        cartera = operaciones.resumen_cartera(estado["transacciones"], estado["cartera"], SIMBOLO)
        efectivo = cartera["saldo"] if cartera["registrada"] else None
        return operaciones.resumen_mis_activos(estado["inversiones"], estado["activos"], estado["por_cobrar"], SIMBOLO, efectivo)
