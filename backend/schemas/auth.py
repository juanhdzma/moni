from typing import Any

from pydantic import Field

from ..calculos.catalogo.constantes import CLAVE_LARGO_MAX
from .validadores import Entrada, Nombre


class LoginIn(Entrada):
    clave: str = Field(min_length=1, max_length=CLAVE_LARGO_MAX)


class Credencial(Entrada):
    # forma de PublicKeyCredential.toJSON(); la valida webauthn, aquí solo se rechazan campos ajenos
    id: Any = None
    rawId: Any = None
    response: Any = None
    type: Any = None
    clientExtensionResults: Any = None
    authenticatorAttachment: Any = None


class CredencialNueva(Credencial):
    nombre: Nombre
