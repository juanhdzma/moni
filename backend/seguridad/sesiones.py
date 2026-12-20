import datetime
import hashlib
import logging
import secrets
import sqlite3

from fastapi import HTTPException, Request

from . import tiempo
from ..core.db import conexion
from .ip import client_ip, es_https
from .password import configurado, hash_actual

logger = logging.getLogger("moni.auth")

COOKIE = "moni_session"
SESION_DIAS = 30
INACTIVIDAD_DIAS = 7
REFRESCO_USO_S = 60


VIGENTE_SQL = "expira > ? AND ultimo_uso > ? AND token_hash LIKE ?"


def _huella_clave() -> str:
    return hashlib.sha256(hash_actual().encode()).hexdigest()[:16]


def limites_vigencia(t: datetime.datetime) -> tuple[str, str, str]:
    return tiempo.iso(t), tiempo.iso(t - datetime.timedelta(days=INACTIVIDAD_DIAS)), f"{_huella_clave()}:%"


def hash_token(token: str) -> str:
    # con la clave dentro del digest, cambiar MONI_PASSWORD_HASH invalida las sesiones abiertas;
    # el prefijo permite descartarlas sin tener el token
    return f"{_huella_clave()}:{hashlib.sha256((token + hash_actual()).encode()).hexdigest()}"


def _escribir_si_se_puede(conn, consulta: str, params: tuple) -> bool:
    try:
        conn.execute(consulta, params)
        conn.commit()
    except sqlite3.OperationalError as e:
        conn.rollback()
        logger.warning("mantenimiento de sesion aplazado error=%s", e)
        return False
    return True


def requiere_sesion(request: Request):
    cached = getattr(request.state, "sesion", False)
    if cached is not False:
        return cached
    request.state.sesion = None
    token = request.cookies.get(COOKIE)
    if not token or len(token) > 128 or not configurado():
        return None
    t = tiempo.ahora()
    with conexion() as conn:
        fila = conn.execute(
            f"SELECT *, ({VIGENTE_SQL}) AS vigente FROM sesiones WHERE token_hash = ?",
            (*limites_vigencia(t), hash_token(token)),
        ).fetchone()
        if fila is None:
            return None
        if not fila["vigente"]:
            _escribir_si_se_puede(conn, "DELETE FROM sesiones WHERE id = ?", (fila["id"],))
            return None
        sesion = {k: v for k, v in dict(fila).items() if k != "vigente"}
        if fila["ultimo_uso"] <= tiempo.iso(t - datetime.timedelta(seconds=REFRESCO_USO_S)):
            if _escribir_si_se_puede(conn, "UPDATE sesiones SET ultimo_uso = ? WHERE id = ?", (tiempo.iso(t), fila["id"])):
                sesion["ultimo_uso"] = tiempo.iso(t)
    request.state.sesion = sesion
    return sesion


def sesion_obligatoria(request: Request) -> dict:
    sesion = requiere_sesion(request)
    if sesion is None:
        raise HTTPException(status_code=401, detail="No autenticado")
    return sesion


def crear_sesion(request: Request, response, metodo: str) -> int:
    token = secrets.token_urlsafe(32)
    t = tiempo.ahora()
    expira = t + datetime.timedelta(days=SESION_DIAS)
    ip = client_ip(request)
    with conexion() as conn:
        conn.execute(f"DELETE FROM sesiones WHERE NOT ({VIGENTE_SQL})", limites_vigencia(t))
        cur = conn.execute(
            "INSERT INTO sesiones (token_hash, creada, expira, ultimo_uso, ip, user_agent, metodo) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (hash_token(token), tiempo.iso(t), tiempo.iso(expira), tiempo.iso(t), ip, request.headers.get("user-agent", "")[:200], metodo),
        )
        conn.commit()
        sesion_id = cur.lastrowid
    response.set_cookie(
        COOKIE,
        token,
        max_age=SESION_DIAS * 86400,
        httponly=True,
        samesite="strict",
        secure=es_https(request),
    )
    logger.info("login ok ip=%s metodo=%s", ip, metodo)
    return sesion_id


def quitar_cookie(request: Request, response) -> None:
    response.delete_cookie(COOKIE, httponly=True, samesite="strict", secure=es_https(request))


def borrar_sesion(sesion_id: int) -> int:
    with conexion() as conn:
        n = conn.execute("DELETE FROM sesiones WHERE id = ?", (sesion_id,)).rowcount
        conn.commit()
    return n
