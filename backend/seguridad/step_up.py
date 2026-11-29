from fastapi import Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from . import password
from .bloqueo import fallo_generico, lock_ip, respuesta_si_bloqueada
from .ip import client_ip
from ..calculos.catalogo.constantes import CLAVE_LARGO_MAX


class ConClave(BaseModel):
    clave: str | None = Field(default=None, max_length=CLAVE_LARGO_MAX)


PEDIR_CLAVE = "Ingresá tu clave para confirmar esta acción"


async def exigir_clave(request: Request, clave: str | None) -> JSONResponse | None:
    if not clave:
        return JSONResponse({"detail": PEDIR_CLAVE}, status_code=403)
    ip = client_ip(request)
    async with lock_ip(ip):
        bloqueada = respuesta_si_bloqueada(ip)
        if bloqueada:
            return bloqueada
        if await run_in_threadpool(password.verificar_clave, clave):
            return None
        return await fallo_generico(request, "step_up", 403, PEDIR_CLAVE)
