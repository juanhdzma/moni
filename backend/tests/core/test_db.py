import sqlite3
import threading

from backend.core import db
from backend.core.pasivos import tiene_tx_ligadas
from backend.core.tarjetas import ajustar_saldo_tarjeta


def test_el_indice_de_tarjeta_se_usa(client):
    with db.conexion() as conn:
        plan_tarjeta = " ".join(r["detail"] for r in conn.execute(
            "EXPLAIN QUERY PLAN SELECT 1 FROM transacciones WHERE tarjeta_id = 1 LIMIT 1"))
        assert "idx_tx_tarjeta" in plan_tarjeta
        assert tiene_tx_ligadas(conn, 1) is False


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


def test_user_version_migra_una_base_vieja_y_no_repite(monkeypatch, tmp_path):
    ruta = tmp_path / "vieja.db"
    _base_vieja(ruta)
    monkeypatch.setattr(db, "DB_PATH", ruta)
    db.init_db()
    conn = db.get_conn()
    try:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == len(db.MIGRATIONS)
        assert conn.execute("SELECT es_tarjeta, total_intereses FROM pasivos").fetchone()[:] == (0, 0)
        assert conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'idx_tx_fecha'").fetchone() is None
        assert conn.execute("SELECT COUNT(*) FROM pragma_table_info('transacciones') WHERE name='tarjeta_id'").fetchone()[0] == 1
    finally:
        conn.close()
    db.init_db()


def test_dos_hilos_sobre_la_misma_tarjeta_no_pierden_ajustes(client, tarjeta):
    barrera = threading.Barrier(2)
    errores = []

    def ajustar():
        try:
            barrera.wait()
            for _ in range(25):
                with db.conexion() as conn:
                    ajustar_saldo_tarjeta(conn, tarjeta["id"], 1000)
                    conn.commit()
        except Exception as e:
            errores.append(e)

    hilos = [threading.Thread(target=ajustar) for _ in range(2)]
    [h.start() for h in hilos]
    [h.join() for h in hilos]
    assert errores == []
    with db.conexion() as conn:
        assert conn.execute("SELECT saldo_actual FROM pasivos WHERE id = ?", (tarjeta["id"],)).fetchone()[0] == 50_000


def test_init_db_deja_data_en_0700_y_la_base_en_0600(entorno):
    import stat

    assert stat.S_IMODE(db.DB_PATH.parent.stat().st_mode) == 0o700
    assert stat.S_IMODE(db.DB_PATH.stat().st_mode) == 0o600


def test_conexion_usa_wal_con_synchronous_normal(client):
    with db.conexion() as conn:
        assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert conn.execute("PRAGMA synchronous").fetchone()[0] == 1


def test_sembrar_categorias_solo_siembra_los_tipos_sin_categorias(client):
    with db.conexion() as conn:
        conn.execute("DELETE FROM categorias WHERE tipo = 'ingreso'")
        conn.execute("INSERT INTO categorias (tipo, nombre) VALUES ('gasto', 'Propia')")
        db.sembrar_categorias(conn)
        por_tipo = {}
        for r in conn.execute("SELECT tipo, nombre FROM categorias ORDER BY rowid"):
            por_tipo.setdefault(r["tipo"], []).append(r["nombre"])
    assert "Propia" in por_tipo["gasto"] and por_tipo["gasto"].count("Propia") == 1
    assert por_tipo["ingreso"][0] == "Salario" and len(por_tipo["ingreso"]) > 1


def test_los_nombres_con_apostrofe_se_siembran_con_parametros(client, monkeypatch):
    monkeypatch.setattr(db, "CATEGORIAS_INICIALES", {"gasto": ("Ropa d'Ana", "Otros")})
    with db.conexion() as conn:
        conn.execute("DELETE FROM categorias")
        db.sembrar_categorias(conn)
        assert [r["nombre"] for r in conn.execute("SELECT nombre FROM categorias ORDER BY rowid")] == ["Ropa d'Ana", "Otros"]


def test_el_indice_de_challenges_se_usa(client):
    with db.conexion() as conn:
        plan = " ".join(r["detail"] for r in conn.execute(
            "EXPLAIN QUERY PLAN SELECT id FROM challenges WHERE challenge = 'x' AND tipo = 'login'"))
    assert "idx_challenges_challenge" in plan
