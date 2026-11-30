import logging

from fastapi import APIRouter, Request, Response
from fastapi.concurrency import run_in_threadpool

from ..core.afectadas import TODAS, afectar
from ..core.db import conexion
from ..core.truncate import vaciar_tablas
from ..schemas.respuestas.comun import Ok
from ..seguridad.step_up import ConClave, exigir_clave

logger = logging.getLogger("moni")
router = APIRouter()


def _vaciar() -> None:
    with conexion() as conn:
        vaciar_tablas(conn)
        conn.commit()


@router.post("/api/truncate", response_model=Ok)
async def truncate_all(request: Request, response: Response, body: ConClave | None = None):
    rechazo = await exigir_clave(request, body.clave if body else None)
    if rechazo:
        return rechazo
    await run_in_threadpool(_vaciar)
    logger.info("datos borrados por completo")
    afectar(response, *TODAS)
    return {"ok": True}
