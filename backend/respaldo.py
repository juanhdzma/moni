import argparse
import os
import shutil
import sqlite3
import sys
from pathlib import Path

from .core import db


def respaldar(destino: Path) -> list[Path]:
    origen_db = db.DB_PATH
    vapid = origen_db.parent / "vapid_private.pem"
    if not origen_db.exists():
        raise FileNotFoundError(f"No existe la base de datos: {origen_db}")
    salidas = [destino / origen_db.name] + ([destino / vapid.name] if vapid.exists() else [])
    existentes = [s.name for s in salidas if s.exists()]
    if existentes:
        raise FileExistsError(f"No piso archivos existentes en {destino}: {', '.join(existentes)}")
    destino.mkdir(parents=True, exist_ok=True)
    os.chmod(destino, 0o700)
    origen = sqlite3.connect(f"file:{origen_db}?mode=ro", uri=True)
    copia = sqlite3.connect(salidas[0])
    try:
        origen.backup(copia)
    finally:
        copia.close()
        origen.close()
    if vapid.exists():
        shutil.copy2(vapid, salidas[1])
    for s in salidas:
        os.chmod(s, 0o600)
    return salidas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m backend.respaldo", description="Respaldo en caliente de la base y la clave VAPID")
    parser.add_argument("--out", type=Path, required=True, help="carpeta de destino")
    args = parser.parse_args(argv)
    try:
        for archivo in respaldar(args.out):
            print(archivo)
    except (FileNotFoundError, FileExistsError) as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
