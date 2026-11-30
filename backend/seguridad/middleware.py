import hmac

from fastapi import Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response

from ..core import config
from ..core.ruta import ruta_de
from .bloqueo import fallo_generico, lock_ip, respuesta_si_bloqueada
from .ip import client_ip, es_https
from .password import configurado
from .sesiones import requiere_sesion

PUBLICAS = {
    ("GET", "/api/auth/estado"),
    ("POST", "/api/auth/login"),
    ("POST", "/api/auth/passkey/login/opciones"),
    ("POST", "/api/auth/passkey/login/verificar"),
}
PUSH_ENVIAR = "/api/push/enviar"
# style-src inline: ChartStyle (components/ui/chart.tsx), Radix y react-remove-scroll insertan <style> en runtime
CSP = (
    "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
    "script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
)


def _push_token_valido(request: Request) -> bool | None:
    cabecera = request.headers.get("authorization", "")
    if not cabecera.lower().startswith("bearer "):
        return None
    esperado = config.env("MONI_PUSH_TOKEN")
    if len(esperado) < 32:
        return False
    return hmac.compare_digest(cabecera[7:].strip().encode(), esperado.encode())


def _no_autenticado() -> JSONResponse:
    return JSONResponse({"detail": "No autenticado"}, status_code=401)


async def middleware_auth(request: Request, call_next):
    ruta = ruta_de(request)
    if not ruta.startswith("/api"):
        return await call_next(request)
    if await run_in_threadpool(requiere_sesion, request) is not None:
        return await call_next(request)
    ip = client_ip(request)
    bloqueada = await run_in_threadpool(respuesta_si_bloqueada, ip)
    if bloqueada:
        return bloqueada
    if (request.method, ruta) in PUBLICAS:
        return await call_next(request)
    if not configurado():
        return _no_autenticado()
    if request.method == "POST" and ruta == PUSH_ENVIAR:
        async with lock_ip(ip):
            bloqueada = await run_in_threadpool(respuesta_si_bloqueada, ip)
            if bloqueada:
                return bloqueada
            valido = _push_token_valido(request)
            if valido is False:
                return await fallo_generico(request, "push_token")
        if valido:
            request.state.push_token = True
            return await call_next(request)
    return _no_autenticado()


def poner_cabeceras(request: Request, response: Response) -> Response:
    h = response.headers
    h["Content-Security-Policy"] = CSP
    h["X-Frame-Options"] = "DENY"
    h["X-Content-Type-Options"] = "nosniff"
    h["Referrer-Policy"] = "no-referrer"
    h["Cross-Origin-Opener-Policy"] = "same-origin"
    h["Cross-Origin-Resource-Policy"] = "same-origin"
    h["Permissions-Policy"] = "camera=(), microphone=(), geolocation=(), payment=(), usb=()"
    if es_https(request):
        h["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    if ruta_de(request).startswith("/api"):
        h["Cache-Control"] = "no-store"
    return response


async def middleware_headers(request: Request, call_next):
    return poner_cabeceras(request, await call_next(request))
