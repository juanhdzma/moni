import logging
from urllib.parse import urlsplit

from fastapi import APIRouter, HTTPException, Header, Request
from urllib3.util import parse_url

from . import vapid
from ..core import db
from ..schemas.push import PushSub, PushUnsub
from ..schemas.respuestas.comun import Ok
from ..schemas.respuestas.seguridad import ClavePush, SuscripcionPush
from ..schemas.validadores import Id
from ..seguridad import tiempo
from ..seguridad.textos import nombre_dispositivo

logger = logging.getLogger("moni")

router = APIRouter()

# Un endpoint arbitrario haría que el server le hiciera POST a cualquier URL (SSRF):
# solo se aceptan los servicios de push de los navegadores.
SERVICIOS = {
    "fcm.googleapis.com": "Google",
    "push.apple.com": "Apple",
    "push.services.mozilla.com": "Mozilla",
    "notify.windows.com": "Windows",
}
PUSH_HOSTS = tuple(SERVICIOS)


def _es_del_host(host: str, permitido: str) -> bool:
    return host == permitido or host.endswith("." + permitido)


def nombre_servicio(endpoint: str) -> str:
    host = urlsplit(endpoint).hostname or ""
    return next((nombre for h, nombre in SERVICIOS.items() if _es_del_host(host, h)), "desconocido")


def endpoint_permitido(endpoint: str) -> bool:
    if "\\" in endpoint:
        return False
    try:
        u = urlsplit(endpoint)
        host_urllib3 = parse_url(endpoint).host or ""
        if u.username or u.password or u.port not in (None, 443):
            return False
    except ValueError:
        return False
    host = u.hostname or ""
    if host != host_urllib3.lower():
        return False
    return u.scheme == "https" and any(_es_del_host(host, h) for h in PUSH_HOSTS)


def fila_suscripcion(fila, endpoint_actual: str | None) -> dict:
    titulo = nombre_dispositivo(fila["user_agent"], "Dispositivo sin identificar")
    activado = f"Activado: {tiempo.texto_bogota(fila['creada'])}" if fila["creada"] else "Sin fecha de activación"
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
