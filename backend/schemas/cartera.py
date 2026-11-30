from pydantic import BaseModel, ConfigDict, Field

from ..calculos.catalogo.constantes import MONTO_MAX
from .validadores import MontoCero


class CarteraIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    saldo: MontoCero


class CarteraBackupIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    base: float = Field(ge=-MONTO_MAX * 1000, le=MONTO_MAX * 1000, allow_inf_nan=False)
