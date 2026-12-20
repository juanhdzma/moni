
import re
from base64 import urlsafe_b64decode

from pydantic import Field, field_validator

from ..seguridad.servicios_push import endpoint_permitido
from .validadores import Entrada


class PushEnviar(Entrada):
    title: str = Field(min_length=1, max_length=80)
    body: str = Field(default="", max_length=300)
    url: str | None = Field(default=None, max_length=200)
    tag: str | None = Field(default=None, max_length=40)

    @field_validator("url")
    @classmethod
    def _url(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if not v.startswith("/") or v.startswith("//") or "\\" in v or any(ord(c) < 32 for c in v):
            raise ValueError("Debe ser una ruta relativa que empiece con /")
        return v


BASE64URL = re.compile(r"[A-Za-z0-9_-]+")


class PushKeys(Entrada):
    p256dh: str = Field(min_length=1, max_length=200)
    auth: str = Field(min_length=1, max_length=100)

    @field_validator("p256dh", "auth")
    @classmethod
    def _base64url(cls, v: str) -> str:
        if not BASE64URL.fullmatch(v) or len(v) % 4 == 1:
            raise ValueError("La clave de la suscripción no es válida")
        urlsafe_b64decode(v + "=" * (-len(v) % 4))
        return v


class PushSub(Entrada):
    endpoint: str = Field(max_length=1000)
    keys: PushKeys
    expirationTime: float | None = None

    @field_validator("endpoint")
    @classmethod
    def _endpoint(cls, v: str) -> str:
        if not endpoint_permitido(v):
            raise ValueError("El servicio de notificaciones de este navegador no está permitido")
        return v


class PushUnsub(Entrada):
    endpoint: str = Field(max_length=1000)
