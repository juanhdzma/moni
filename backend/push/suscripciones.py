import logging

from fastapi import APIRouter, Header, Request

from . import vapid
from ..seguridad.servicios_push import nombre_servicio
from ..calculos.base.errores import ErrorDeDominio
from ..core import db
from ..core.mensajes import SUSCRIPCION_NO_ENCONTRADA, SUSCRIPCIONES_LLENAS
from ..core.sql import iniciar_escritura
from ..schemas.push import PushSub, PushUnsub
from ..schemas.respuestas.comun import Ok
from ..schemas.respuestas.seguridad import ClavePush, SuscripcionPush
from ..schemas.validadores import Id
from ..core import reloj
from ..seguridad.textos import nombre_dispositivo

logger = logging.getLogger("moni")

router = APIRouter()

MAX_SUSCRIPCIONES = 20

def fila_suscripcion(fila, endpoint_actual: str | None) -> dict:
    titulo = nombre_dispositivo(fila["user_agent"], "Dispositivo sin identificar")
    activado = f"Activado: {reloj.texto_bogota(fila['creada'])}" if fila["creada"] else "Sin fecha de activación"
    return {
        "id": fila["id"],
        "titulo": titulo,
        "detalle": f"Servicio de {nombre_servicio(fila['endpoint'])} · {activado}",
        "actual": fila["endpoint"] == endpoint_actual,
        "aria_quitar": f"Quitar {titulo}",
        "confirmar_eliminar": f"¿Dejar de enviar avisos a «{titulo}»?",
    }


def _ejecutar(sql: str, params: tuple) -> dict:
    with db.conexion() as conn:
        conn.execute(sql, params)
        conn.commit()
    return {"ok": True}


@router.get("/api/push/key", response_model=ClavePush)
def push_key():
    return {"key": vapid.public_key()}


@router.post("/api/push/subscribe", response_model=Ok)
def push_subscribe(body: PushSub, request: Request):
    with db.conexion() as conn:
        iniciar_escritura(conn)
        conocida = conn.execute("SELECT 1 FROM push_subs WHERE endpoint = ?", (body.endpoint,)).fetchone()
        if not conocida and conn.execute("SELECT COUNT(*) FROM push_subs").fetchone()[0] >= MAX_SUSCRIPCIONES:
            raise ErrorDeDominio(SUSCRIPCIONES_LLENAS.format(tope=MAX_SUSCRIPCIONES), 409)
        conn.execute(
            "INSERT INTO push_subs (endpoint, p256dh, auth, user_agent, creada) VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(endpoint) DO UPDATE SET p256dh = excluded.p256dh, auth = excluded.auth, "
            "user_agent = excluded.user_agent",
            (
                body.endpoint,
                body.keys.p256dh,
                body.keys.auth,
                request.headers.get("user-agent", "")[:200],
                reloj.iso(reloj.ahora()),
            ),
        )
        conn.commit()
    return {"ok": True}


@router.get("/api/push/suscripciones", response_model=list[SuscripcionPush])
def listar_suscripciones(x_moni_push_endpoint: str | None = Header(default=None, max_length=1000)):
    with db.conexion() as conn:
        filas = conn.execute("SELECT id, endpoint, user_agent, creada FROM push_subs ORDER BY id DESC").fetchall()
    return [fila_suscripcion(f, x_moni_push_endpoint) for f in filas]


@router.delete("/api/push/suscripciones/{sub_id}", status_code=204)
def borrar_suscripcion(sub_id: Id):
    with db.conexion() as conn:
        n = conn.execute("DELETE FROM push_subs WHERE id = ?", (sub_id,)).rowcount
        conn.commit()
    if not n:
        raise ErrorDeDominio(SUSCRIPCION_NO_ENCONTRADA, 404)
    logger.info("suscripcion push eliminada id=%d", sub_id)


@router.post("/api/push/unsubscribe", response_model=Ok)
def push_unsubscribe(body: PushUnsub):
    return _ejecutar("DELETE FROM push_subs WHERE endpoint = ?", (body.endpoint,))
