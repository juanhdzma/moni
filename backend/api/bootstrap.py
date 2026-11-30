from fastapi import APIRouter

from ..calculos.operaciones.derivados import alertas
from ..calculos.base.fechas import ahora_bogota_iso, hoy_bogota
from ..core import estado as store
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
            "ahora": ahora_bogota_iso(),
            "categorias": store.categorias(conn),
            "mostrar_intro": mostrar_intro(conn),
            "alertas": alertas(store.filas(conn, "activos"), store.filas(conn, "inversiones"), hoy),
        }
