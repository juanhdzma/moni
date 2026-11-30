import logging

from fastapi import APIRouter, Header, HTTPException, Request

from ...core import db
from ...schemas.respuestas.comun import Ok
from ...schemas.respuestas.seguridad import ClavePush, SuscripcionPush
from ...schemas.push import PushSub, PushUnsub
from ...schemas.validadores import Id
from ...seguridad import tiempo
from .. import vapid
from .textos import fila_suscripcion

logger = logging.getLogger("moni")

router = APIRouter()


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
    return _ejecutar(
        "INSERT INTO push_subs (endpoint, p256dh, auth, user_agent, creada) VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT(endpoint) DO UPDATE SET p256dh = excluded.p256dh, auth = excluded.auth, "
        "user_agent = excluded.user_agent",
        (
            body.endpoint,
            body.keys.p256dh,
            body.keys.auth,
            request.headers.get("user-agent", "")[:200],
            tiempo.iso(tiempo.ahora()),
        ),
    )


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
        raise HTTPException(status_code=404, detail="Suscripción no encontrada")
    logger.info("suscripcion push eliminada id=%d", sub_id)


@router.post("/api/push/unsubscribe", response_model=Ok)
def push_unsubscribe(body: PushUnsub):
    return _ejecutar("DELETE FROM push_subs WHERE endpoint = ?", (body.endpoint,))
