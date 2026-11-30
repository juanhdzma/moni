import logging

from fastapi import APIRouter, Response

from ..calculos import operaciones
from ..calculos.base.fechas import hoy_bogota
from ..core import estado as store
from ..core.afectadas import CARTERA, afectar
from ..core.db import conexion
from ..core.sql import fijar_base_cartera, iniciar_escritura
from ..schemas.cartera import CarteraIn
from ..schemas.respuestas.cartera import Cartera

router = APIRouter()
log = logging.getLogger(__name__)


@router.get("/api/cartera", response_model=Cartera)
def leer_cartera():
    with conexion() as conn:
        estado = store.cargar_estado(conn, hoy_bogota(), ("transacciones", "cartera"))
        return operaciones.resumen_cartera(estado["transacciones"], estado["cartera"])


@router.put("/api/cartera", status_code=204)
def actualizar_cartera(body: CarteraIn, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        fijar_base_cartera(conn, operaciones.base_para_saldo(body.saldo, store.filas(conn, "transacciones")))
        conn.commit()
        log.info("saldo de cartera actualizado")
        afectar(response, CARTERA)
