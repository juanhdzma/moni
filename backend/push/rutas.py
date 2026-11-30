import logging

from fastapi import APIRouter, HTTPException, Request

from ..schemas.respuestas.comun import Ok
from ..schemas.respuestas.seguridad import PushEnviado
from ..schemas.push import PushEnviar
from ..seguridad import client_ip
from ..seguridad.limite import limitar, nuevo_registro
from . import envio

logger = logging.getLogger("moni")

router = APIRouter()

MAX_PAYLOAD_BYTES = 1500
MAX_ENVIOS = 20
VENTANA_S = 60
_lock_envios, _envios = nuevo_registro()


def _limitar(request: Request) -> None:
    limitar(_lock_envios, _envios, client_ip(request), MAX_ENVIOS, VENTANA_S, "Demasiados envíos")


@router.post("/api/push/enviar", response_model=PushEnviado)
def push_enviar(body: PushEnviar, request: Request):
    _limitar(request)
    payload = envio.armar_payload(body.title, body.body, body.url, body.tag)
    if envio.tamano_payload(payload) > MAX_PAYLOAD_BYTES:
        raise HTTPException(413, "El aviso es demasiado grande")
    resultado = envio.enviar_a_todos(body.title, body.body, body.url, body.tag)
    logger.info(
        "push enviado ip=%s via=%s enviadas=%d eliminadas=%d",
        client_ip(request),
        "token" if getattr(request.state, "push_token", False) else "sesion",
        resultado["enviadas"],
        resultado["eliminadas"],
    )
    return resultado


@router.post("/api/push/test", response_model=Ok)
def push_test(request: Request):
    _limitar(request)
    envio.enviar_a_todos("Moni", "Las notificaciones funcionan.", tag="test")
    return {"ok": True}
