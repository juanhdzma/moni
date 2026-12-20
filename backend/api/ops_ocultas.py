
from fastapi import APIRouter, Response

from ..calculos import operaciones
from ..core.reloj import hoy_bogota
from ..calculos.base.errores import ErrorDeDominio
from ..core.afectadas import OPS_OCULTAS, afectar
from ..core.db import conexion
from ..calculos.operaciones.proximas import TEXTO_VACIO_OCULTAS
from ..core.ops_ocultas import (
    borrar_oculta, borrar_ocultas, candidatas, candidatas_visibles, ocultar_op, ocultas_con_etiqueta,
)
from ..core.mensajes import OPERACION_NO_DISPONIBLE
from ..core.sql import iniciar_escritura
from ..schemas.ops_ocultas import OpOcultaIn
from ..schemas.respuestas.operaciones import OpOcultaCreada, OpsOcultas, ProximasOperaciones

router = APIRouter()


@router.get("/api/proximas-operaciones", response_model=ProximasOperaciones)
def proximas_operaciones():
    with conexion() as conn:
        hoy = hoy_bogota()
        return operaciones.armar_proximas(candidatas_visibles(conn, hoy), hoy)


@router.get("/api/ops-ocultas", response_model=OpsOcultas)
def listar_ops_ocultas():
    with conexion() as conn:
        return {"items": ocultas_con_etiqueta(conn), "texto_vacio": TEXTO_VACIO_OCULTAS}


@router.post("/api/ops-ocultas", status_code=201, response_model=OpOcultaCreada)
def crear_op_oculta(body: OpOcultaIn, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        if body.clave not in operaciones.claves_vigentes(candidatas(conn, hoy_bogota())):
            raise ErrorDeDominio(OPERACION_NO_DISPONIBLE, 404)
        ocultar_op(conn, body.clave)
        conn.commit()
        afectar(response, OPS_OCULTAS)
        return {"clave": body.clave}


@router.delete("/api/ops-ocultas", status_code=204)
def borrar_ops_ocultas(response: Response, clave: str | None = None):
    with conexion() as conn:
        if clave is None:
            borrar_ocultas(conn)
        else:
            borrar_oculta(conn, clave)
        conn.commit()
        afectar(response, OPS_OCULTAS)
