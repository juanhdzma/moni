from fastapi import APIRouter

from . import rutas, suscripciones
from .envio import enviar_a_todos
from .job_diario import avisar, loop_diario
from .vapid import public_key

router = APIRouter()
router.include_router(suscripciones.router)
router.include_router(rutas.router)

__all__ = ["avisar", "enviar_a_todos", "loop_diario", "public_key", "router"]
