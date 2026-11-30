import re
from pathlib import Path

import pytest

from backend.core import config

RAIZ = Path(__file__).parents[3]


@pytest.mark.parametrize("nombre", sorted(config.DEFAULTS))
@pytest.mark.parametrize("valor", [None, "", "   "])
def test_variable_ausente_o_vacia_usa_el_default(monkeypatch, nombre, valor):
    if valor is None:
        monkeypatch.delenv(nombre, raising=False)
    else:
        monkeypatch.setenv(nombre, valor)
    assert config.env(nombre) == config.DEFAULTS[nombre] and not config.definida(nombre)


def test_variable_definida_se_recorta(monkeypatch):
    monkeypatch.setenv("MONI_RP_ID", "  ejemplo.com ")
    assert config.env("MONI_RP_ID") == "ejemplo.com" and config.definida("MONI_RP_ID")


def test_defaults_conservan_sus_valores():
    assert config.DEFAULTS == {
        "MONI_PASSWORD_HASH": "", "MONI_RP_ID": "moni.nufi.com.co", "MONI_ORIGIN": "https://moni.nufi.com.co",
        "MONI_TRUSTED_PROXIES": "127.0.0.0/8,::1/128", "MONI_BLOCK_HOURS": "24", "MONI_PUSH_TOKEN": "",
        "VAPID_SUBJECT": "https://moni.nufi.com.co",
    }


def test_compose_y_env_example_no_repiten_defaults():
    compose = (RAIZ / "docker-compose.yml").read_text()
    for nombre in config.DEFAULTS:
        assert f"{nombre}: ${{{nombre}:-}}" in compose
    ejemplo = (RAIZ / ".env.example").read_text()
    assert sorted(re.findall(r"(?m)^(\w+)=$", ejemplo)) == sorted([*config.DEFAULTS, "MONI_BIND"])  # MONI_BIND solo lo lee Compose
