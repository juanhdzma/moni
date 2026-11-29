from typing import Annotated

from fastapi import APIRouter, Query

from ..calculos.catalogo.constantes import TASA_MAX
from ..calculos.operaciones.tasas import equivalencia_tasa
from ..schemas.respuestas.dashboard import EquivalenciaTasa
from ..schemas.validadores import TasaTipo

router = APIRouter()


@router.get("/api/calc/tasa", response_model=EquivalenciaTasa)
def calc_tasa(valor: Annotated[float, Query(ge=-TASA_MAX, le=TASA_MAX, allow_inf_nan=False)], tipo: TasaTipo = "ea"):
    return equivalencia_tasa(valor, tipo)
