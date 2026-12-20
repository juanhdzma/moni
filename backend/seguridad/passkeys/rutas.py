import logging
import sqlite3

from fastapi import APIRouter, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response

from ...core import reloj
from .. import sesiones
from ..bloqueo import fallo_generico, lock_ip, respuesta_si_bloqueada
from ...calculos.base.errores import ErrorDeDominio
from ...core.db import conexion
from ...core.mensajes import (
    PASSKEY_NO_ENCONTRADA, PASSKEY_YA_REGISTRADA, PASSKEYS_LIMITE, REGISTRO_PASSKEY_INVALIDO,
)
from ..ip import client_ip
from ..limite import limitar, nuevo_registro
from ...schemas.respuestas.comun import Ok
from ...schemas.respuestas.seguridad import OpcionesLoginPasskey, OpcionesRegistroPasskey, PasskeyCreado, PasskeyFila
from ...schemas.auth import Credencial, CredencialNueva
from ...schemas.validadores import Id
from ..step_up import ConClave, exigir_clave
from ..textos import textos_passkey
from . import servicio
from .challenges import ChallengeVencido, consumir_challenge

logger = logging.getLogger("moni.auth")

router = APIRouter(prefix="/api/auth")

MAX_OPCIONES = 10
VENTANA_OPCIONES_S = 60
_lock_opciones, _opciones = nuevo_registro()


def _json(texto: str) -> Response:
    return Response(content=texto, media_type="application/json")


@router.post("/passkey/login/opciones", response_model=OpcionesLoginPasskey)
def login_opciones(request: Request):
    ip = client_ip(request)
    limitar(_lock_opciones, _opciones, ip, MAX_OPCIONES, VENTANA_OPCIONES_S, "Demasiados intentos")
    texto = servicio.opciones_login(ip)
    if texto is None:
        return JSONResponse({"detail": "Sin passkeys"}, status_code=404)
    return _json(texto)


@router.post("/passkey/login/verificar", response_model=Ok)
async def login_verificar(request: Request, body: Credencial):
    ip = client_ip(request)
    credencial = body.model_dump(exclude_unset=True)
    async with lock_ip(ip):
        bloqueada = await run_in_threadpool(respuesta_si_bloqueada, ip)
        if bloqueada:
            return bloqueada
        try:
            challenge = await run_in_threadpool(consumir_challenge, credencial, "login", ip)
        except ChallengeVencido:
            return JSONResponse({"detail": "El intento venció, intenta de nuevo"}, status_code=401)
        if challenge is None:
            return await fallo_generico(request, "passkey")
        try:
            ok = await run_in_threadpool(servicio.verificar_login, credencial, challenge)
        except Exception:
            ok = False
        if not ok:
            return await fallo_generico(request, "passkey")
        response = JSONResponse({"ok": True})
        await run_in_threadpool(sesiones.crear_sesion, request, response, "passkey")
        return response


@router.post("/passkey/registro/opciones", response_model=OpcionesRegistroPasskey)
async def registro_opciones(request: Request, body: ConClave | None = None):
    sesiones.sesion_obligatoria(request)
    rechazo = await exigir_clave(request, body.clave if body else None)
    if rechazo:
        return rechazo
    if await run_in_threadpool(servicio.contar) >= servicio.MAX_PASSKEYS:
        raise ErrorDeDominio(PASSKEYS_LIMITE, 409)
    return _json(await run_in_threadpool(servicio.opciones_registro, client_ip(request)))


@router.post("/passkey/registro/verificar", response_model=PasskeyCreado)
def registro_verificar(request: Request, body: CredencialNueva):
    sesiones.sesion_obligatoria(request)
    credencial = body.model_dump(exclude_unset=True, exclude={"nombre"})
    try:
        challenge = consumir_challenge(credencial, "registro", client_ip(request))
    except ChallengeVencido:
        challenge = None
    if challenge is None:
        raise ErrorDeDominio(REGISTRO_PASSKEY_INVALIDO)
    try:
        nuevo = servicio.registrar(credencial, challenge, body.nombre)
    except sqlite3.IntegrityError:
        raise ErrorDeDominio(PASSKEY_YA_REGISTRADA, 409) from None
    except Exception as e:
        logger.warning("registro de passkey rechazado ip=%s", client_ip(request))
        raise ErrorDeDominio(REGISTRO_PASSKEY_INVALIDO) from e
    if nuevo is None:
        raise ErrorDeDominio(PASSKEYS_LIMITE, 409)
    logger.info("passkey registrado id=%d", nuevo)
    return {"ok": True, "id": nuevo}


@router.get("/passkeys", response_model=list[PasskeyFila])
def listar(request: Request):
    sesiones.sesion_obligatoria(request)
    with conexion() as conn:
        filas = conn.execute("SELECT id, nombre, ultimo_uso FROM passkeys ORDER BY id").fetchall()
    passkeys = [{**dict(f), "ultimo_uso_texto": reloj.texto_bogota(f["ultimo_uso"])} for f in filas]
    return [{**p, **textos_passkey(p)} for p in passkeys]


@router.delete("/passkeys/{passkey_id}", status_code=204)
async def borrar(passkey_id: Id, request: Request, body: ConClave | None = None):
    sesiones.sesion_obligatoria(request)
    rechazo = await exigir_clave(request, body.clave if body else None)
    if rechazo:
        return rechazo
    if not await run_in_threadpool(servicio.borrar, passkey_id):
        raise ErrorDeDominio(PASSKEY_NO_ENCONTRADA, 404)
    logger.info("passkey eliminado id=%d", passkey_id)
