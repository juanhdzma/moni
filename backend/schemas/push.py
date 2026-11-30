from typing import Optional

from pydantic import Field, field_validator

from .validadores import Entrada


class PushEnviar(Entrada):
    title: str = Field(min_length=1, max_length=80)
    body: str = Field(default="", max_length=300)
    url: Optional[str] = Field(default=None, max_length=200)
    tag: Optional[str] = Field(default=None, max_length=40)

    @field_validator("url")
    @classmethod
    def _url(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if not v.startswith("/") or v.startswith("//") or "\\" in v or any(ord(c) < 32 for c in v):
            raise ValueError("Debe ser una ruta relativa que empiece con /")
        return v


class PushKeys(Entrada):
    p256dh: str = Field(min_length=1, max_length=200)
    auth: str = Field(min_length=1, max_length=100)


class PushSub(Entrada):
    endpoint: str = Field(max_length=1000)
    keys: PushKeys
    expirationTime: float | None = None

    @field_validator("endpoint")
    @classmethod
    def _endpoint(cls, v: str) -> str:
        # import diferido: el paquete push carga sus routers, que a su vez importan este módulo
        from ..push.suscripciones.endpoint import endpoint_permitido

        if not endpoint_permitido(v):
            raise ValueError("El servicio de notificaciones de este navegador no está permitido")
        return v


class PushUnsub(Entrada):
    endpoint: str = Field(max_length=1000)
