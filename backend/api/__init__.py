from fastapi import APIRouter

from . import activos, categorias, bootstrap, calc, dashboard, pasivos, inversiones, ops_ocultas, recurrentes, transacciones, cobrar, intro, cartera, truncate, meta

router = APIRouter()
for modulo in (bootstrap, calc, dashboard, transacciones, pasivos, inversiones, activos, recurrentes, cobrar, ops_ocultas, categorias, truncate, intro, cartera, meta):
    router.include_router(modulo.router)
