from backend.api import backup
from backend.core import estado
from backend.core.db import conexion

from .helpers_api import HOY


def _escribir_desde_otra_conexion():
    with conexion() as otra:
        otra.execute("INSERT INTO activos (nombre, valor_inicial, valor_actual) VALUES ('Nuevo', 1, 1)")
        otra.commit()


def test_el_backup_lee_todas_las_tablas_del_mismo_snapshot(client, monkeypatch):
    class EscribeAMitad:
        def __iter__(self):
            for n, entrada in enumerate(backup_tablas):
                if n == 1:
                    _escribir_desde_otra_conexion()
                yield entrada

    backup_tablas = backup.IMPORT_TABLES
    monkeypatch.setattr(backup, "IMPORT_TABLES", EscribeAMitad())
    assert client.get("/api/backup").json()["activos"] == []
    monkeypatch.setattr(backup, "IMPORT_TABLES", backup_tablas)
    assert len(client.get("/api/backup").json()["activos"]) == 1


def test_cargar_estado_lee_todas_las_tablas_del_mismo_snapshot(client, monkeypatch):
    original = estado.filas

    def filas_con_escritura(conn, tabla):
        resultado = original(conn, tabla)
        if tabla == "transacciones":
            _escribir_desde_otra_conexion()
        return resultado

    monkeypatch.setattr(estado, "filas", filas_con_escritura)
    with conexion() as conn:
        assert estado.cargar_estado(conn, HOY, ("transacciones", "activos"))["activos"] == []
