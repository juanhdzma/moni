import logging

from fastapi import APIRouter, Response

from ..calculos import operaciones
from ..calculos.base.fechas import hoy_bogota
from ..core import estado as store
from ..core.afectadas import INTRO, afectar
from ..core.db import NOMBRES_CON_DATOS, conexion
from ..core.intro import guardar_intro, mostrar_intro
from ..schemas.intro import IntroIn
from ..schemas.respuestas.intro import EstadoIntro, Intro

router = APIRouter()
log = logging.getLogger(__name__)


@router.get("/api/intro", response_model=Intro)
def leer_intro():
    with conexion() as conn:
        estado = store.cargar_estado(conn, hoy_bogota(), NOMBRES_CON_DATOS)
        return operaciones.armar_intro(estado)


@router.put("/api/intro", response_model=EstadoIntro)
def actualizar_intro(body: IntroIn, response: Response):
    with conexion() as conn:
        guardar_intro(conn, body.abierta)
        conn.commit()
        afectar(response, INTRO)
        log.info("intro guardada abierta=%s", body.abierta)
        return {"mostrar": mostrar_intro(conn)}
