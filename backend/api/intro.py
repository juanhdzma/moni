import logging

from fastapi import APIRouter, Response

from ..calculos import operaciones
from ..core.reloj import hoy_bogota
from ..core.estado import cargar_estado
from ..core.afectadas import INTRO, afectar
from ..core.db import NOMBRES_CON_DATOS, conexion
from ..core.intro import guardar_intro, mostrar_intro
from ..schemas.intro import IntroIn
from ..schemas.respuestas.intro import EstadoIntro, Intro

router = APIRouter()
logger = logging.getLogger("moni")


@router.get("/api/intro", response_model=Intro)
def leer_intro():
    with conexion() as conn:
        estado = cargar_estado(conn, hoy_bogota(), NOMBRES_CON_DATOS)
        return operaciones.armar_intro(estado)


@router.put("/api/intro", response_model=EstadoIntro)
def actualizar_intro(body: IntroIn, response: Response):
    with conexion() as conn:
        guardar_intro(conn, body.abierta)
        conn.commit()
        afectar(response, INTRO)
        logger.info("intro guardada abierta=%s", body.abierta)
        return {"mostrar": mostrar_intro(conn)}
