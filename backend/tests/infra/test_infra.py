import json
import re
from pathlib import Path

RAIZ = Path(__file__).parents[3]


def leer(ruta: str) -> str:
    return (RAIZ / ruta).read_text()


def test_versiones_de_runtime_coherentes():
    python = leer(".python-version").strip()
    node = leer("web/.nvmrc").strip()
    dockerfile = leer("Dockerfile")
    assert f"FROM python:{python}-slim\n" in dockerfile
    assert f"FROM node:{node}-slim AS build\n" in dockerfile
    paquete = json.loads(leer("web/package.json"))
    mayor = node.split(".")[0]
    assert paquete["engines"]["node"] == f">={mayor}"
    assert paquete["devDependencies"]["@types/node"].split(".")[0] == mayor
    ci = leer(".github/workflows/build-push.yml")
    assert "python-version-file: .python-version" in ci and "node-version-file: web/.nvmrc" in ci


def test_dependencias_directas_declaradas_y_pineadas():
    def pines(ruta):
        return dict(re.findall(r"(?m)^([\w.-]+)==(\S+)$", leer(ruta)))

    runtime = pines("backend/requirements.txt")
    assert {"cryptography", "py-vapid"} <= runtime.keys() and "urllib3" not in runtime
    assert runtime.items() <= pines("backend/constraints.txt").items()
    dev = pines("backend/requirements-dev.txt")
    assert "httpx2" in dev and "httpx" not in dev


def test_sin_dependabot():
    assert not (RAIZ / ".github/dependabot.yml").exists()
