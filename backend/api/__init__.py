from fastapi import APIRouter

from . import activos, ajustes, backup, bootstrap, calc, dashboard, pasivos, inversiones, ops_ocultas, recurrentes, transacciones

router = APIRouter()
for modulo in (bootstrap, calc, dashboard, transacciones, pasivos, inversiones, activos, recurrentes, ops_ocultas, ajustes, backup):
    router.include_router(modulo.router)
