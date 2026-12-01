import sqlite3

import pytest

from backend.core import db

from .test_db import _base_vieja

# esquema desplegado antes de dia_cuota, costo y el borrado lógico (user_version = 7)
NUEVAS = 7
ESQUEMA_ANTERIOR = (
    db.SCHEMA.replace(",\n  costo REAL NOT NULL DEFAULT 0", "")
    .replace(",\n  dia_cuota INTEGER,\n  eliminado INTEGER NOT NULL DEFAULT 0", "")
)


def _base_anterior(ruta):
    conn = sqlite3.connect(ruta)
    conn.executescript(ESQUEMA_ANTERIOR)
    conn.executescript(
        "INSERT INTO pasivos (nombre, monto_inicial, saldo_actual, proxima_cuota) VALUES"
        " ('A', 10, 10, '2026-02-28'), ('B', 10, 10, ''), ('C', 10, 10, '2026-03-05T10:00');"
        "INSERT INTO transacciones (fecha, tipo, categoria, descripcion, monto) VALUES"
        " ('2026-01-01T10:00', 'ingreso', 'Dividendos', 'Retiro total · CDT', 5),"
        " ('2026-01-02', 'ingreso', 'Dividendos', 'Retiro parcial · CDT', 6),"
        " ('2026-01-03', 'ingreso', 'Dividendos', 'Ecopetrol', 7),"
        " ('2026-01-04', 'gasto', 'Dividendos', 'Retiro total · raro', 8);"
        "INSERT INTO categorias (tipo, nombre) VALUES ('ingreso', 'Sueldo');"
    )
    conn.execute(f"PRAGMA user_version = {NUEVAS}")
    conn.commit()
    conn.close()


def _filas(sql):
    with db.conexion() as conn:
        return [tuple(r) for r in conn.execute(sql)]


def test_migra_una_base_anterior_con_datos_y_no_repite(monkeypatch, tmp_path):
    ruta = tmp_path / "anterior.db"
    _base_anterior(ruta)
    assert "dia_cuota" not in ESQUEMA_ANTERIOR and "costo" not in ESQUEMA_ANTERIOR
    monkeypatch.setattr(db, "DB_PATH", ruta)
    db.init_db()
    assert _filas("SELECT nombre, proxima_cuota, dia_cuota, eliminado FROM pasivos") == [
        ("A", "2026-02-28", 28, 0), ("B", "", None, 0), ("C", "2026-03-05T10:00", 5, 0),
    ]
    assert _filas("SELECT fecha, categoria, costo FROM transacciones ORDER BY id") == [
        ("2026-01-01T10:00", "Retiro inversión", 0), ("2026-01-02", "Retiro inversión", 0),
        ("2026-01-03", "Dividendos", 0), ("2026-01-04", "Dividendos", 0),
    ]
    assert _filas("SELECT tipo, nombre FROM categorias ORDER BY rowid") == [
        ("ingreso", "Sueldo"), ("gasto", "Mercado"), ("gasto", "Transporte"), ("gasto", "Otros"),
    ]
    with db.conexion() as conn:
        conn.execute("DELETE FROM categorias")
        conn.commit()
    db.init_db()
    assert _filas("SELECT * FROM categorias") == []


def test_una_base_nueva_trae_las_categorias_iniciales(entorno):
    assert _filas("SELECT tipo, nombre FROM categorias ORDER BY rowid") == [
        ("gasto", "Mercado"), ("gasto", "Transporte"), ("gasto", "Otros"), ("ingreso", "Salario"), ("ingreso", "Otros"),
    ]


def _esquema():
    objetos = _filas("SELECT type, name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY name")
    columnas = {
        nombre: sorted(_filas(f"SELECT name, type, \"notnull\", dflt_value, pk FROM pragma_table_info('{nombre}')"), key=str)
        for tipo, nombre in objetos if tipo == "table"
    }
    return objetos, columnas


@pytest.mark.parametrize("base_vieja", [_base_anterior, _base_vieja])
def test_el_esquema_migrado_es_igual_a_uno_nuevo(monkeypatch, tmp_path, base_vieja):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "nueva.db")
    db.init_db()
    nuevo = _esquema()
    base_vieja(tmp_path / "vieja.db")
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "vieja.db")
    db.init_db()
    assert _esquema() == nuevo
