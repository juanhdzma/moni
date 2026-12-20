import logging

from fastapi import APIRouter, Response

from ..calculos import operaciones
from ..core.reloj import hoy_bogota
from ..core.estado import cargar_estado, filas
from ..core.afectadas import CARTERA, afectar
from ..core.db import conexion
from ..core.cartera import fijar_base_cartera
from ..core.sql import iniciar_escritura
from ..schemas.cartera import CarteraIn
from ..schemas.respuestas.cartera import Cartera

router = APIRouter()
logger = logging.getLogger("moni")


@router.get("/api/cartera", response_model=Cartera)
def leer_cartera():
    with conexion() as conn:
        estado = cargar_estado(conn, hoy_bogota(), ("transacciones", "cartera"))
        return operaciones.resumen_cartera(estado["transacciones"], estado["cartera"])


@router.put("/api/cartera", status_code=204)
def actualizar_cartera(body: CarteraIn, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        fijar_base_cartera(conn, operaciones.base_para_saldo(body.saldo, filas(conn, "transacciones")))
        conn.commit()
        logger.info("saldo de cartera actualizado")
        afectar(response, CARTERA)
