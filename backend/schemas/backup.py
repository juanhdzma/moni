from typing import Annotated

from pydantic import BaseModel, Field

FILAS_MAX_POR_COLECCION = 100_000

Filas = Annotated[list[dict], Field(max_length=FILAS_MAX_POR_COLECCION)]


class ImportPayload(BaseModel):
    transacciones: Filas = []
    pasivos: Filas = []
    inversiones: Filas = []
    activos: Filas = []
    recurrentes: Filas = []
    por_cobrar: Filas = []
    cartera: Filas = []
    categorias: Filas = []
    ops_ocultas: Filas = []
    ajustes: Filas = []  # backups viejos traen el símbolo de moneda; se acepta y se ignora
