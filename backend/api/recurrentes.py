from fastapi import APIRouter, Response

from ..calculos import operaciones
from ..calculos.operaciones.defaults import completar_recurrente
from ..calculos.operaciones.textos import con_textos_recurrente
from ..core.reloj import hoy_bogota
from ..core.afectadas import RECURRENTES, afectar
from ..core.db import conexion
from ..core.estado import categorias, coleccion, detalle
from ..core.sql import (
    REC_COLS, actualizar_columnas, get_row, guardar_y_leer, iniciar_escritura, insert_row, update_row,
)
from ..schemas.recurrente import RecIn, RecPausa
from ..schemas.respuestas.recurrentes import Pausa, RecCruda, Recurrente, ResumenRecurrentes
from ..schemas.validadores import Id
from .lecturas import register_borrado

router = APIRouter()
register_borrado(router, "rec", "recurrentes", (RECURRENTES,))


@router.get("/api/rec/{row_id:int}", name="get_rec", response_model=Recurrente)
def leer_rec(row_id: Id):
    with conexion() as conn:
        rec = detalle(conn, "recurrentes", row_id, hoy_bogota())
        return con_textos_recurrente(operaciones.con_categoria_sugerida(rec, categorias(conn)))


@router.post("/api/rec", name="create_rec", response_model=RecCruda)
def crear_rec(body: RecIn, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        data = completar_recurrente(body.model_dump(), None, body.model_fields_set, hoy_bogota())
        new_id = insert_row(conn, "recurrentes", REC_COLS, data)
        afectar(response, RECURRENTES)
        return guardar_y_leer(conn, "recurrentes", new_id)


@router.put("/api/rec/{row_id:int}", name="update_rec", response_model=RecCruda)
def actualizar_rec(row_id: Id, body: RecIn, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        actual = get_row(conn, "recurrentes", row_id)
        data = completar_recurrente(body.model_dump(), actual, body.model_fields_set, hoy_bogota())
        update_row(conn, "recurrentes", REC_COLS, row_id, data)
        afectar(response, RECURRENTES)
        return guardar_y_leer(conn, "recurrentes", row_id)


@router.post("/api/rec/{row_id:int}/pausar", response_model=Pausa)
def pausar_rec(row_id: Id, body: RecPausa, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        get_row(conn, "recurrentes", row_id)
        activo = body.activo
        actualizar_columnas(conn, "recurrentes", row_id, {"activo": int(activo)})
        conn.commit()
        afectar(response, RECURRENTES)
        return {"id": row_id, "activo": activo}


@router.get("/api/rec/resumen", response_model=ResumenRecurrentes)
def rec_resumen():
    with conexion() as conn:
        return operaciones.resumen_recurrentes(coleccion(conn, "recurrentes", hoy_bogota()), categorias(conn))
