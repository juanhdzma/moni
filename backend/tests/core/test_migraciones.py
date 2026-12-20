import importlib.util
import sqlite3

import pytest

from backend.calculos.catalogo import constantes
from backend.core import db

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


def _base_vieja(path):
    conn = sqlite3.connect(path)
    conn.executescript(
        "CREATE TABLE transacciones (id INTEGER PRIMARY KEY, fecha TEXT NOT NULL, tipo TEXT NOT NULL,"
        " categoria TEXT NOT NULL, descripcion TEXT NOT NULL DEFAULT '', monto REAL NOT NULL, notas TEXT NOT NULL DEFAULT '');"
        "CREATE TABLE pasivos (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, monto_inicial REAL NOT NULL, saldo_actual REAL NOT NULL,"
        " tasa_ea REAL NOT NULL DEFAULT 0, cuota_mensual REAL NOT NULL DEFAULT 0, fecha_inicio TEXT NOT NULL DEFAULT '',"
        " proxima_cuota TEXT NOT NULL DEFAULT '');"
        "CREATE TABLE inversiones (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, tipo TEXT NOT NULL, monto_invertido REAL NOT NULL,"
        " valor_actual REAL NOT NULL, tasa_ea REAL, fecha_inicio TEXT NOT NULL DEFAULT '', pago TEXT, dia_pago INTEGER);"
        "CREATE TABLE activos (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, valor_inicial REAL NOT NULL, valor_actual REAL NOT NULL,"
        " fecha_adquisicion TEXT NOT NULL DEFAULT '');"
        "CREATE TABLE push_subs (id INTEGER PRIMARY KEY, endpoint TEXT NOT NULL UNIQUE, p256dh TEXT NOT NULL, auth TEXT NOT NULL);"
        "INSERT INTO pasivos (nombre, monto_inicial, saldo_actual) VALUES ('Vieja', 10, 10);"
        "INSERT INTO transacciones (fecha, tipo, categoria, monto) VALUES ('2026-01-01', 'transfer', 'Pago pasivo', 5);"
        "CREATE INDEX idx_tx_fecha ON transacciones (fecha);"
    )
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
    assert ("index", "idx_tx_fecha") not in _esquema()[0]
    with db.conexion() as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == len(db.MIGRATIONS)


def _db_con(monkeypatch, tipos):
    monkeypatch.setattr(constantes, "CATEGORIAS_INICIALES", tipos)
    spec = importlib.util.spec_from_file_location("backend.core._db_copia", db.__file__)
    copia = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(copia)
    return copia


@pytest.mark.parametrize("tipos", [
    {"gasto": ("Mercado",)},
    {**constantes.CATEGORIAS_INICIALES, "transfer": ("Ahorro",)},
], ids=["un_tipo_menos", "un_tipo_mas"])
def test_cambiar_los_tipos_sembrados_no_mueve_user_version(monkeypatch, tmp_path, tipos):
    copia = _db_con(monkeypatch, tipos)
    assert len(copia.MIGRATIONS) == len(db.MIGRATIONS)
    copia.DB_PATH = tmp_path / "copia.db"
    copia.init_db()
    with copia.conexion() as conn:
        assert [tuple(r) for r in conn.execute("SELECT tipo, nombre FROM categorias ORDER BY rowid")] == [
            (tipo, nombre) for tipo, nombres in tipos.items() for nombre in nombres
        ]


def test_las_posiciones_ya_usadas_no_se_corren():
    assert db.MIGRATIONS[13] is db.sembrar_categorias
    assert db.MIGRATIONS[15].startswith("ALTER TABLE push_subs ADD COLUMN user_agent")
    assert db.MIGRATIONS[16].startswith("ALTER TABLE push_subs ADD COLUMN creada")


def test_una_base_en_la_version_17_no_repite_migraciones(entorno):
    with db.conexion() as conn:
        conn.execute("DELETE FROM categorias")
        conn.execute("PRAGMA user_version = 17")
        conn.commit()
    db.init_db()
    assert _filas("SELECT * FROM categorias") == []
    assert _filas("PRAGMA user_version") == [(len(db.MIGRATIONS),)]


def test_una_migracion_que_falla_deshace_las_anteriores_y_no_mueve_user_version(entorno, monkeypatch):
    antes = len(db.MIGRATIONS)

    def falla(conn):
        raise sqlite3.OperationalError("no such table: nada")

    monkeypatch.setattr(db, "MIGRATIONS", [*db.MIGRATIONS, "CREATE TABLE nueva_a (x INTEGER)", falla])
    with pytest.raises(sqlite3.OperationalError, match="no such table"):
        db.init_db()
    assert _filas("PRAGMA user_version") == [(antes,)]
    assert _filas("SELECT name FROM sqlite_master WHERE name = 'nueva_a'") == []


def test_una_migracion_ya_aplicada_con_columna_duplicada_no_rompe_y_avanza_user_version(entorno, monkeypatch):
    antes = len(db.MIGRATIONS)
    monkeypatch.setattr(db, "MIGRATIONS", [*db.MIGRATIONS, "ALTER TABLE pasivos ADD COLUMN cupo REAL", "CREATE TABLE nueva_b (x INTEGER)"])
    db.init_db()
    assert _filas("PRAGMA user_version") == [(antes + 2,)]
    assert _filas("SELECT name FROM sqlite_master WHERE name = 'nueva_b'") == [("nueva_b",)]
