from fastapi import APIRouter, Request, Response
from fastapi.concurrency import run_in_threadpool

from ..calculos.base.fechas import ahora_bogota_iso, hoy_bogota
from ..core.afectadas import TODAS, afectar
from ..core.backup import exportar_filas, insertar_import, vaciar_tablas, validar_import
from ..core.db import conexion
from ..core.sql import iniciar_lectura
from ..schemas.backup import ImportPayload
from ..schemas.respuestas.comun import Ok
from ..schemas.respuestas.sistema import Backup, ResultadoImport
from ..seguridad.step_up import ConClave, exigir_clave

router = APIRouter()


class ImportConClave(ImportPayload, ConClave):
    pass


@router.get("/api/backup", response_model=Backup)
def exportar():
    with conexion() as conn:
        iniciar_lectura(conn)
        return exportar_filas(conn)


def _importar(datos: dict) -> dict:
    validadas = validar_import(datos, hoy_bogota(), ahora_bogota_iso())
    with conexion() as conn:
        return insertar_import(conn, validadas)


def _vaciar() -> None:
    with conexion() as conn:
        vaciar_tablas(conn)
        conn.commit()


@router.post("/api/import", response_model=ResultadoImport)
async def import_data(body: ImportConClave, request: Request, response: Response):
    rechazo = await exigir_clave(request, body.clave)
    if rechazo:
        return rechazo
    resultado = await run_in_threadpool(_importar, body.model_dump(exclude={"clave"}))
    afectar(response, *TODAS)
    return resultado


@router.post("/api/truncate", response_model=Ok)
async def truncate_all(request: Request, response: Response, body: ConClave | None = None):
    rechazo = await exigir_clave(request, body.clave if body else None)
    if rechazo:
        return rechazo
    await run_in_threadpool(_vaciar)
    afectar(response, *TODAS)
    return {"ok": True}
