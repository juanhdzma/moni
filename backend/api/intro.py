import logging

from fastapi import APIRouter

from ..calculos import operaciones
from ..calculos.base.fechas import hoy_bogota
from ..calculos.catalogo.constantes import SIMBOLO
from ..core import estado as store
from ..core.db import conexion
from ..core.intro import TABLAS_CON_DATOS, guardar_intro, mostrar_intro
from ..schemas.intro import IntroIn
from ..schemas.respuestas.intro import EstadoIntro, Intro

router = APIRouter()
log = logging.getLogger(__name__)


@router.get("/api/intro", response_model=Intro)
def leer_intro():
    with conexion() as conn:
        estado = store.cargar_estado(conn, hoy_bogota(), TABLAS_CON_DATOS)
        return operaciones.armar_intro(estado, SIMBOLO)


@router.put("/api/intro", response_model=EstadoIntro)
def actualizar_intro(body: IntroIn):
    with conexion() as conn:
        guardar_intro(conn, body.abierta)
        conn.commit()
        log.info("intro guardada abierta=%s", body.abierta)
        return {"mostrar": mostrar_intro(conn)}
