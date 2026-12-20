import sqlite3

import pytest

from backend import respaldo
from backend.core import db


@pytest.fixture
def datos(tmp_path, monkeypatch):
    carpeta = tmp_path / "data"
    carpeta.mkdir()
    ruta = carpeta / "moni.db"
    conn = sqlite3.connect(ruta)
    conn.execute("CREATE TABLE t (x INTEGER)")
    conn.executemany("INSERT INTO t VALUES (?)", [(1,), (2,), (3,)])
    conn.commit()
    conn.close()
    (carpeta / "vapid_private.pem").write_text("clave")
    monkeypatch.setattr(db, "DB_PATH", ruta)
    return carpeta


def test_copia_filas_y_vapid(datos, tmp_path):
    out = tmp_path / "out"
    assert respaldo.main(["--out", str(out)]) == 0
    assert sqlite3.connect(out / "moni.db").execute("SELECT COUNT(*) FROM t").fetchone() == (3,)
    assert (out / "vapid_private.pem").read_text() == "clave"
    assert sqlite3.connect(datos / "moni.db").execute("SELECT COUNT(*) FROM t").fetchone() == (3,)


def test_sin_vapid_solo_copia_la_base(datos, tmp_path):
    (datos / "vapid_private.pem").unlink()
    out = tmp_path / "out"
    assert respaldo.main(["--out", str(out)]) == 0
    assert sorted(p.name for p in out.iterdir()) == ["moni.db"]


def test_no_pisa_un_respaldo_existente(datos, tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "moni.db").write_text("previo")
    assert respaldo.main(["--out", str(out)]) == 1
    assert (out / "moni.db").read_text() == "previo"
