import logging

from fastapi import APIRouter, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse

from ..core import reloj
from . import password, sesiones
from .textos import textos_sesion
from .bloqueo import fallo_generico, lock_ip, respuesta_si_bloqueada
from .step_up import ConClave, exigir_clave
from ..calculos.base.errores import ErrorDeDominio
from ..calculos.catalogo.constantes import CLAVE_LARGO_MAX
from ..core.db import conexion
from ..core.mensajes import SESION_ACTUAL_NO_SE_REVOCA, SESION_NO_ENCONTRADA
from .ip import client_ip
from ..schemas.respuestas.comun import Ok
from ..schemas.respuestas.seguridad import EstadoAuth, Sesion
from ..schemas.auth import LoginIn
from ..schemas.validadores import Id
from .passkeys import servicio as passkeys

logger = logging.getLogger("moni.auth")

router = APIRouter(prefix="/api/auth")


@router.get("/estado", response_model=EstadoAuth)
def estado(request: Request):
    return {
        "configurado": password.configurado(),
        "autenticado": sesiones.requiere_sesion(request) is not None,
        "tiene_passkeys": passkeys.contar() > 0,
        # el login pinta este tope antes de tener sesion (meta.limites.clave la exige); misma constante
        "clave_largo_max": CLAVE_LARGO_MAX,
    }


@router.post("/login", response_model=Ok)
async def login(body: LoginIn, request: Request):
    if not password.configurado():
        return JSONResponse({"detail": "Autenticación sin configurar"}, status_code=503)
    ip = client_ip(request)
    async with lock_ip(ip):
        bloqueada = await run_in_threadpool(respuesta_si_bloqueada, ip)
        if bloqueada:
            return bloqueada
        if not await run_in_threadpool(password.verificar_clave, body.clave):
            return await fallo_generico(request, "clave")
        response = JSONResponse({"ok": True})
        await run_in_threadpool(sesiones.crear_sesion, request, response, "clave")
        return response


@router.post("/logout", response_model=Ok)
def logout(request: Request):
    sesion = sesiones.sesion_obligatoria(request)
    sesiones.borrar_sesion(sesion["id"])
    response = JSONResponse({"ok": True})
    sesiones.quitar_cookie(request, response)
    return response


@router.get("/sesiones", response_model=list[Sesion])
def listar_sesiones(request: Request):
    actual = sesiones.sesion_obligatoria(request)
    with conexion() as conn:
        filas = conn.execute(
            f"SELECT id, ultimo_uso, ip, user_agent, metodo FROM sesiones WHERE {sesiones.VIGENTE_SQL} ORDER BY ultimo_uso DESC",
            sesiones.limites_vigencia(reloj.ahora()),
        ).fetchall()
    sesiones_con_hora = [
        {
            **dict(f),
            "ultimo_uso_texto": reloj.texto_bogota(f["ultimo_uso"]),
            "actual": f["id"] == actual["id"],
        }
        for f in filas
    ]
    return [{**s, **textos_sesion(s)} for s in sesiones_con_hora]


@router.delete("/sesiones/{sesion_id}", status_code=204)
async def revocar_sesion(sesion_id: Id, request: Request, body: ConClave | None = None):
    actual = sesiones.sesion_obligatoria(request)
    rechazo = await exigir_clave(request, body.clave if body else None)
    if rechazo:
        return rechazo
    if sesion_id == actual["id"]:
        raise ErrorDeDominio(SESION_ACTUAL_NO_SE_REVOCA, 409)
    if not await run_in_threadpool(sesiones.borrar_sesion, sesion_id):
        raise ErrorDeDominio(SESION_NO_ENCONTRADA, 404)
    logger.info("sesion revocada id=%d", sesion_id)
