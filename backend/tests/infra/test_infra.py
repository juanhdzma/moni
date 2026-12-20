import json
import re
from pathlib import Path

RAIZ = Path(__file__).parents[3]


def leer(ruta: str) -> str:
    return (RAIZ / ruta).read_text()


def test_contenedor_endurecido():
    compose = leer("docker-compose.yml")
    for fragmento in (
        "no-new-privileges:true", "cap_drop:\n      - ALL", 'ip_unprivileged_port_start: "0"',
        'max-size: "10m"', 'max-file: "3"',
    ):
        assert fragmento in compose
    dockerfile = leer("Dockerfile")
    assert "--chown" not in dockerfile and "\nUSER moni\n" in dockerfile
    assert "ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1\n" in dockerfile
    assert "--start-period=15s" in dockerfile


def test_dockerignore_excluye_caches_y_bases_anidadas():
    lineas = leer(".dockerignore").splitlines()
    for patron in ("__pycache__/", ".pytest_cache/", ".ruff_cache/", ".mypy_cache/", ".venv/", "*.db", "*.db-wal", "*.db-shm"):
        assert f"**/{patron}" in lineas


def test_puerto_publicado_configurable():
    assert '"${MONI_BIND:-0.0.0.0}:8080:80"' in leer("docker-compose.yml")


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
    assert "cache-dependency-path: backend/*.txt" in leer(".github/workflows/build-push.yml")


def test_sin_dependabot_y_ghcr_conserva_diez():
    assert not (RAIZ / ".github/dependabot.yml").exists()
    limpieza = leer(".github/workflows/build-push.yml").split("\n  cleanup:\n")[1]
    assert "needs: build" in limpieza
    assert "exclude-tags: latest" in limpieza and "keep-n-tagged: 9" in limpieza


def test_backup_del_volumen_no_queda_legible():
    docs = leer("docs/DEPLOYMENT.md")
    assert docs.count("umask 077 && tar czf") == 2
    assert "alpine \\" not in docs and "/api/backup" not in docs
