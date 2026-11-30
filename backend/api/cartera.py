import logging

from fastapi import APIRouter, Response

from ..calculos import operaciones
from ..calculos.base.fechas import hoy_bogota
from ..calculos.catalogo.constantes import SIMBOLO
from ..core import estado as store
from ..core.afectadas import CARTERA, afectar
from ..core.db import conexion
from ..core.sql import iniciar_escritura
from ..schemas.cartera import CarteraIn
from ..schemas.respuestas.cartera import Cartera

router = APIRouter()
log = logging.getLogger(__name__)


def _resumen(conn):
    estado = store.cargar_estado(conn, hoy_bogota(), ("transacciones", "cartera"))
    return operaciones.resumen_cartera(estado["transacciones"], estado["cartera"], SIMBOLO)


@router.get("/api/cartera", response_model=Cartera)
def leer_cartera():
    with conexion() as conn:
        return _resumen(conn)


@router.put("/api/cartera", response_model=Cartera)
def actualizar_cartera(body: CarteraIn, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        base = operaciones.base_para_saldo(body.saldo, store.filas(conn, "transacciones"))
        conn.execute("INSERT OR REPLACE INTO cartera (id, base) VALUES (1, ?)", (base,))
        conn.commit()
        log.info("saldo de cartera actualizado")
        afectar(response, CARTERA)
    with conexion() as conn:
        return _resumen(conn)
