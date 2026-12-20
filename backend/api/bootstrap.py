from fastapi import APIRouter

from ..calculos.operaciones.derivados import alertas
from ..core.reloj import hoy_bogota
from ..core.estado import categorias, columnas
from ..core.db import conexion
from ..core.intro import mostrar_intro
from ..core.sql import iniciar_lectura
from ..schemas.respuestas.sistema import Bootstrap

router = APIRouter()


@router.get("/api/bootstrap", response_model=Bootstrap)
def bootstrap():
    with conexion() as conn:
        iniciar_lectura(conn)
        hoy = hoy_bogota()
        return {
            "hoy": hoy.isoformat(),
            "categorias": categorias(conn),
            "mostrar_intro": mostrar_intro(conn),
            "alertas": alertas(
                columnas(conn, "activos", ("valor_actualizado_en",)),
                columnas(conn, "inversiones", ("tipo", "valor_actualizado_en")),
                hoy,
            ),
        }
