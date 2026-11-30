from fastapi import APIRouter, Response

from ..calculos.base.fechas import hoy_bogota
from ..core.afectadas import afectar
from ..core.db import conexion
from ..core.estado import detalle
from ..core.sql import delete_row
from ..schemas.validadores import Id


def register_lectura(router: APIRouter, path, table, modelo, anotar=None):
    @router.get(f"/api/{path}/{{row_id:int}}", name=f"get_{path}", response_model=modelo)
    def leer(row_id: Id):
        with conexion() as conn:
            fila = detalle(conn, table, row_id, hoy_bogota())
            return anotar(fila) if anotar else fila


def register_borrado(router: APIRouter, path, table, afectadas):
    @router.delete(f"/api/{path}/{{row_id:int}}", status_code=204, name=f"delete_{path}")
    def borrar(row_id: Id, response: Response):
        with conexion() as conn:
            delete_row(conn, table, row_id)
            conn.commit()
        afectar(response, *afectadas)
