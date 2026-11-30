import os

# único lugar con los defaults del entorno; una variable vacía cuenta como no definida
DEFAULTS = {
    "MONI_PASSWORD_HASH": "",
    "MONI_RP_ID": "moni.nufi.com.co",
    "MONI_ORIGIN": "https://moni.nufi.com.co",
    "MONI_TRUSTED_PROXIES": "127.0.0.0/8,::1/128",
    "MONI_BLOCK_HOURS": "24",
    "MONI_PUSH_TOKEN": "",
    "VAPID_SUBJECT": "https://moni.nufi.com.co",
}


def definida(nombre: str) -> bool:
    return bool(os.environ.get(nombre, "").strip())


def env(nombre: str) -> str:
    return os.environ.get(nombre, "").strip() or DEFAULTS[nombre]
