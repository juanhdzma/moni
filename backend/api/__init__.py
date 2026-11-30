from fastapi import APIRouter

from . import activos, ajustes, backup, bootstrap, calc, dashboard, pasivos, inversiones, ops_ocultas, recurrentes, transacciones, cobrar, intro

router = APIRouter()
for modulo in (bootstrap, calc, dashboard, transacciones, pasivos, inversiones, activos, recurrentes, cobrar, ops_ocultas, ajustes, backup, intro):
    router.include_router(modulo.router)
