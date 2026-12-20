import logging

from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from ..calculos.base.errores import ErrorDeDominio
from ..core.mensajes import mensaje_con_campo
from ..core.ruta import ruta_de
from ..seguridad.middleware import poner_cabeceras

logger = logging.getLogger("moni")

# textos en inglés que ponen Starlette y FastAPI cuando el código no manda el suyo
DETALLES_HTTP = {
    "Not Found": "No encontrado",
    "Method Not Allowed": "Método no permitido",
    "There was an error parsing the body": "No se pudo leer el cuerpo de la solicitud",
}


def _lista_422(detalle: list[dict]) -> JSONResponse:
    return JSONResponse({"detail": jsonable_encoder(detalle)}, status_code=422)


async def errores_inesperados(request: Request, exc: Exception):
    logger.error("error no manejado method=%s path=%r", request.method, request.url.path, exc_info=exc)
    # este handler corre por fuera de middleware_headers
    return poner_cabeceras(request, JSONResponse({"detail": "Error interno del servidor"}, status_code=500))


async def errores_http(request: Request, exc: HTTPException):
    if isinstance(exc.detail, str):
        exc.detail = DETALLES_HTTP.get(exc.detail, exc.detail)
    return await http_exception_handler(request, exc)


async def errores_de_dominio(request: Request, exc: ErrorDeDominio):
    if exc.status == 422:
        return _lista_422([{"loc": ["body"], "msg": exc.mensaje, "type": "domain_error"}])
    return JSONResponse({"detail": exc.mensaje}, status_code=exc.status)


async def errores_de_validacion(request: Request, exc: RequestValidationError):
    formulario = request.method, ruta_de(request), exc.body
    return _lista_422(
        [{"loc": e["loc"], "msg": mensaje_con_campo(e, *formulario), "type": e["type"]} for e in exc.errors()]
    )
