import contextlib
import os
import sqlite3
from pathlib import Path

from ..calculos.catalogo.constantes import CATEGORIAS_INICIALES

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "moni.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS transacciones (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  fecha TEXT NOT NULL,
  tipo TEXT NOT NULL,
  categoria TEXT NOT NULL,
  descripcion TEXT NOT NULL DEFAULT '',
  monto REAL NOT NULL,
  notas TEXT NOT NULL DEFAULT '',
  tarjeta_id INTEGER,
  costo REAL NOT NULL DEFAULT 0,
  pasivo_id INTEGER
);

CREATE TABLE IF NOT EXISTS pasivos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nombre TEXT NOT NULL,
  monto_inicial REAL NOT NULL,
  saldo_actual REAL NOT NULL,
  tasa_ea REAL NOT NULL DEFAULT 0,
  cuota_mensual REAL NOT NULL DEFAULT 0,
  fecha_inicio TEXT NOT NULL DEFAULT '',
  proxima_cuota TEXT NOT NULL DEFAULT '',
  es_tarjeta INTEGER NOT NULL DEFAULT 0,
  cupo REAL NOT NULL DEFAULT 0,
  franquicia TEXT NOT NULL DEFAULT '',
  total_intereses REAL NOT NULL DEFAULT 0,
  dia_cuota INTEGER,
  eliminado INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS inversiones (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nombre TEXT NOT NULL,
  tipo TEXT NOT NULL,
  monto_invertido REAL NOT NULL,
  valor_actual REAL NOT NULL,
  tasa_ea REAL,
  fecha_inicio TEXT NOT NULL DEFAULT '',
  pago TEXT,
  dia_pago INTEGER,
  valor_actualizado_en TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS activos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nombre TEXT NOT NULL,
  valor_inicial REAL NOT NULL,
  valor_actual REAL NOT NULL,
  fecha_adquisicion TEXT NOT NULL DEFAULT '',
  valor_actualizado_en TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS recurrentes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nombre TEXT NOT NULL,
  tipo TEXT NOT NULL,
  monto REAL NOT NULL,
  frecuencia TEXT NOT NULL,
  activo INTEGER NOT NULL DEFAULT 1,
  fecha_inicio TEXT NOT NULL DEFAULT '',
  notas TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS por_cobrar (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nombre TEXT NOT NULL,
  monto_prestado REAL NOT NULL,
  saldo_actual REAL NOT NULL,
  fecha TEXT NOT NULL DEFAULT '',
  fecha_cobro TEXT NOT NULL DEFAULT '',
  notas TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS push_subs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  endpoint TEXT NOT NULL UNIQUE,
  p256dh TEXT NOT NULL,
  auth TEXT NOT NULL,
  user_agent TEXT NOT NULL DEFAULT '',
  creada TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS categorias (
  tipo TEXT NOT NULL CHECK (tipo IN ('ingreso','gasto','transfer')),
  nombre TEXT NOT NULL,
  PRIMARY KEY (tipo, nombre)
);

CREATE TABLE IF NOT EXISTS ops_ocultas (
  clave TEXT PRIMARY KEY,
  tipo TEXT NOT NULL,
  fuente_id INTEGER NOT NULL,
  fecha TEXT NOT NULL,
  creada_en TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cartera (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  base REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS intro (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  abierta INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS sesiones (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  token_hash TEXT NOT NULL UNIQUE,
  creada TEXT NOT NULL,
  expira TEXT NOT NULL,
  ultimo_uso TEXT NOT NULL,
  ip TEXT NOT NULL DEFAULT '',
  user_agent TEXT NOT NULL DEFAULT '',
  metodo TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS intentos_fallidos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ip TEXT NOT NULL,
  ts TEXT NOT NULL,
  motivo TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_intentos_ip_ts ON intentos_fallidos (ip, ts);

CREATE TABLE IF NOT EXISTS ips_bloqueadas (
  ip TEXT PRIMARY KEY,
  desde TEXT NOT NULL,
  hasta TEXT NOT NULL,
  motivo TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS passkeys (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  credential_id TEXT NOT NULL UNIQUE,
  public_key TEXT NOT NULL,
  sign_count INTEGER NOT NULL DEFAULT 0,
  transportes TEXT NOT NULL DEFAULT '',
  nombre TEXT NOT NULL DEFAULT '',
  creada TEXT NOT NULL,
  ultimo_uso TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS challenges (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  tipo TEXT NOT NULL,
  challenge TEXT NOT NULL,
  ip TEXT NOT NULL DEFAULT '',
  expira TEXT NOT NULL
);
"""


# aparte de SCHEMA: en una base vieja tarjeta_id aún no existe cuando corre SCHEMA, se crea en MIGRATIONS
INDICES = """
CREATE INDEX IF NOT EXISTS idx_tx_tarjeta ON transacciones (tarjeta_id);
CREATE INDEX IF NOT EXISTS idx_challenges_challenge ON challenges (challenge);
"""


def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA synchronous = NORMAL")
    return conn


@contextlib.contextmanager
def conexion():
    conn = get_conn()
    try:
        yield conn
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()


def sembrar_categorias(conn):
    existentes = {r[0] for r in conn.execute("SELECT DISTINCT tipo FROM categorias")}
    conn.executemany(
        "INSERT INTO categorias (tipo, nombre) VALUES (?, ?)",
        [(tipo, nombre) for tipo, nombres in CATEGORIAS_INICIALES.items() if tipo not in existentes for nombre in nombres],
    )


NOMBRES_CON_DATOS = ("pasivos", "inversiones", "activos", "recurrentes", "por_cobrar", "transacciones", "cartera")
TABLAS = (*NOMBRES_CON_DATOS, "categorias", "ops_ocultas")

# sin fila (base nueva o anterior a Inicio) se abre solo si no hay datos; luego solo la cierra el usuario
SEMBRAR_INTRO = "INSERT OR IGNORE INTO intro (id, abierta) SELECT 1, " + " AND ".join(
    f"NOT EXISTS (SELECT 1 FROM {tabla})" for tabla in NOMBRES_CON_DATOS
)

MIGRATIONS = [
    "ALTER TABLE transacciones ADD COLUMN tarjeta_id INTEGER",
    "ALTER TABLE pasivos ADD COLUMN es_tarjeta INTEGER NOT NULL DEFAULT 0",
    "ALTER TABLE pasivos ADD COLUMN cupo REAL NOT NULL DEFAULT 0",
    "ALTER TABLE pasivos ADD COLUMN franquicia TEXT NOT NULL DEFAULT ''",
    "ALTER TABLE pasivos ADD COLUMN total_intereses REAL NOT NULL DEFAULT 0",
    "ALTER TABLE inversiones ADD COLUMN valor_actualizado_en TEXT NOT NULL DEFAULT ''",
    "ALTER TABLE activos ADD COLUMN valor_actualizado_en TEXT NOT NULL DEFAULT ''",
    "DROP INDEX IF EXISTS idx_tx_fecha",
    "ALTER TABLE transacciones ADD COLUMN costo REAL NOT NULL DEFAULT 0",
    "ALTER TABLE pasivos ADD COLUMN dia_cuota INTEGER",
    "UPDATE pasivos SET dia_cuota = CAST(substr(proxima_cuota, 9, 2) AS INTEGER)"
    " WHERE dia_cuota IS NULL AND proxima_cuota LIKE '____-__-__%'",
    "ALTER TABLE pasivos ADD COLUMN eliminado INTEGER NOT NULL DEFAULT 0",
    "UPDATE transacciones SET categoria = 'Retiro inversión' WHERE tipo = 'ingreso' AND categoria = 'Dividendos'"
    " AND (descripcion LIKE 'Retiro total · %' OR descripcion LIKE 'Retiro parcial · %')",
    sembrar_categorias,  # una función para todos los tipos: cambiar CATEGORIAS_INICIALES no mueve las posiciones
    "SELECT 1",  # posición ya usada: quitarla correría las siguientes en bases con este user_version
    "ALTER TABLE push_subs ADD COLUMN user_agent TEXT NOT NULL DEFAULT ''",
    "ALTER TABLE push_subs ADD COLUMN creada TEXT NOT NULL DEFAULT ''",
    "ALTER TABLE transacciones ADD COLUMN pasivo_id INTEGER",
]


def _migrar(conn):
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    if version >= len(MIGRATIONS):
        return
    conn.execute("BEGIN IMMEDIATE")
    try:
        for stmt in MIGRATIONS[version:]:
            try:
                stmt(conn) if callable(stmt) else conn.execute(stmt)
            except sqlite3.OperationalError as e:
                if "duplicate column name" not in str(e):
                    raise
        conn.execute(f"PRAGMA user_version = {len(MIGRATIONS)}")
        conn.commit()
    except BaseException:
        conn.rollback()
        raise


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(DB_PATH.parent, 0o700)
    conn = get_conn()
    try:
        conn.execute("PRAGMA journal_mode = WAL")
        conn.executescript(SCHEMA)
        _migrar(conn)
        conn.executescript(INDICES)
        conn.execute(SEMBRAR_INTRO)
        conn.commit()
    finally:
        conn.close()
    os.chmod(DB_PATH, 0o600)
