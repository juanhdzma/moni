import sqlite3
from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter, ValidationError, field_validator

from ..calculos import operaciones
from ..calculos.catalogo.categorias import validar_categoria, validar_simbolo
from ..calculos.catalogo.constantes import PALABRA_TRUNCATE, clase_pasivo_de
from ..calculos.base.errores import ErrorDeDominio
from ..calculos.base.formato import plural
from ..calculos.operaciones.proximas import parse_clave
from ..schemas.activo import ActivoIn
from ..schemas.ajustes import CategoriaIn, OpOcultaBackup
from ..schemas.pasivo import PasivoIn
from ..schemas.inversion import InvIn
from ..schemas.recurrente import RecIn
from ..schemas.transaccion import TxIn
from ..schemas.validadores import MontoCero
from . import estado as store
from .mensajes import mensaje_en_espanol
from .sql import ACTIVO_COLS, PASIVO_COLS, INV_COLS, REC_COLS, TX_COLS


class AjusteBackup(BaseModel):
    clave: Literal["moneda_simbolo"]
    valor: str

    @field_validator("valor")
    @classmethod
    def _valor(cls, v: str) -> str:
        return validar_simbolo(v)


IMPORT_TABLES = [
    ("pasivos", ["id"] + PASIVO_COLS + ["total_intereses"], PasivoIn, ("pasivo", "pasivos")),
    ("inversiones", ["id"] + INV_COLS, InvIn, ("inversión", "inversiones")),
    ("activos", ["id"] + ACTIVO_COLS, ActivoIn, ("activo", "activos")),
    ("recurrentes", ["id"] + REC_COLS, RecIn, ("recurrente", "recurrentes")),
    ("transacciones", ["id"] + TX_COLS, TxIn, ("transacción", "transacciones")),
    ("categorias", ["tipo", "nombre"], CategoriaIn, ("categoría", "categorías")),
    ("ops_ocultas", ["clave", "tipo", "fuente_id", "fecha", "creada_en"], OpOcultaBackup, ("operación oculta", "operaciones ocultas")),
]


def _normalizar_inversion(fila, hoy, ahora):
    operaciones.normalizar_tasa(fila)
    operaciones.completar_inversion(fila, None, hoy, ahora)


def _normalizar_activo(fila, hoy, ahora):
    operaciones.completar_activo(fila, None, hoy, ahora)


def _normalizar_pasivo(fila, hoy, ahora):
    operaciones.normalizar_tasa(fila)
    fila.setdefault("total_intereses", 0)


def _normalizar_tx(fila, hoy, ahora):
    fila["fecha"] = fila["fecha"] or ahora


def _clase_desde_es_tarjeta(fila: dict) -> dict:
    sin_es_tarjeta = {k: v for k, v in fila.items() if k != "es_tarjeta"}
    if "clase_pasivo" in fila or "es_tarjeta" not in fila:
        return sin_es_tarjeta
    return {**sin_es_tarjeta, "clase_pasivo": clase_pasivo_de(fila["es_tarjeta"])}


def _normalizar_op_oculta(fila, hoy, ahora):
    try:
        fila["tipo"], fila["fuente_id"], fila["fecha"] = parse_clave(fila["clave"])
    except ValueError as e:
        raise ErrorDeDominio(f"Operación oculta inválida: {e}") from e
    fila["creada_en"] = fila["creada_en"] or ahora


NORMALIZADORES = {
    "pasivos": _normalizar_pasivo,
    "inversiones": _normalizar_inversion,
    "activos": _normalizar_activo,
    "transacciones": _normalizar_tx,
    "ops_ocultas": _normalizar_op_oculta,
}

PRENORMALIZADORES = {"pasivos": _clase_desde_es_tarjeta}


def _mensajes(error):
    return "; ".join(mensaje_en_espanol(e) for e in error.errors())


def _errores_en_espanol(error):
    return "; ".join(f"{'.'.join(map(str, e['loc']))}: {mensaje_en_espanol(e)}" for e in error.errors())


CAMPOS_EXTRA = {
    "id": TypeAdapter(Annotated[int, Field(gt=0, strict=True)]),
    "total_intereses": TypeAdapter(Annotated[MontoCero, Field(strict=True)]),
}


def _validar_extra(table, idx, campo, validador, valor):
    try:
        return validador.validate_python(valor)
    except ValidationError as e:
        raise ErrorDeDominio(f"Fila {table}[{idx}] inválida: {campo}: {_mensajes(e)}") from e


def _solo_campos_del_modelo(model, fila):
    return {k: v for k, v in fila.items() if k in model.model_fields}


def _validar_fila(table, model, row, idx, hoy=None, ahora=None):
    if not isinstance(row, dict):
        raise ErrorDeDominio(f"Fila {table}[{idx}]: se esperaba un objeto")
    try:
        limpia = model.model_validate(_solo_campos_del_modelo(model, PRENORMALIZADORES.get(table, lambda r: r)(row))).model_dump()
    except ValidationError as e:
        raise ErrorDeDominio(f"Fila {table}[{idx}] inválida: {_errores_en_espanol(e)}") from e
    for campo, validador in CAMPOS_EXTRA.items():
        if row.get(campo) is not None:
            limpia[campo] = _validar_extra(table, idx, campo, validador, row[campo])
    if table in NORMALIZADORES:
        NORMALIZADORES[table](limpia, hoy, ahora)
    return limpia


def _validar_categorias(filas):
    vistas = {}
    for i, fila in enumerate(filas):
        try:
            fila["nombre"] = validar_categoria(fila["tipo"], fila["nombre"], vistas.setdefault(fila["tipo"], set()))
        except ErrorDeDominio as e:
            raise ErrorDeDominio(f"Fila categorias[{i}] inválida: {e}") from e
        vistas[fila["tipo"]].add(fila["nombre"])
    return filas


def validar_import(payload, hoy, ahora):
    validadas = {
        table: [_validar_fila(table, model, r, i, hoy, ahora) for i, r in enumerate(payload.get(table) or [])]
        for table, _cols, model, _nombres in IMPORT_TABLES
    }
    _validar_categorias(validadas["categorias"])
    validadas["ajustes"] = [
        _validar_fila("ajustes", AjusteBackup, r, i) for i, r in enumerate(payload.get("ajustes") or [])
    ]
    return validadas


def _mensaje_integridad(error):
    detalle = str(error)
    if detalle.startswith("UNIQUE"):
        return f"Import falló (¿ids duplicados? borrá los datos existentes primero): {detalle}"
    return f"Import falló: fila inválida ({detalle})"


def _texto_importado(counts):
    partes = [plural(counts[table], *nombres) for table, _c, _m, nombres in IMPORT_TABLES]
    return "Importado: " + ", ".join(partes)


def _exigir_tarjetas_de_las_tx(conn, transacciones):
    tarjetas = {f["id"] for f in conn.execute("SELECT id FROM pasivos WHERE es_tarjeta = 1")}
    for i, tx in enumerate(transacciones):
        if tx["tarjeta_id"] is not None and tx["tarjeta_id"] not in tarjetas:
            raise ErrorDeDominio(f"Fila transacciones[{i}] inválida: tarjeta_id: La tarjeta indicada no existe")


def insertar_import(conn, validadas):
    counts = {}
    try:
        for table, cols, _model, _nombres in IMPORT_TABLES:
            col_list = ", ".join(cols)
            placeholders = ", ".join("?" * len(cols))
            for row in validadas[table]:
                conn.execute(
                    f"INSERT INTO {table} ({col_list}) VALUES ({placeholders})",
                    [row.get(c) for c in cols],
                )
            counts[table] = len(validadas[table])
        _exigir_tarjetas_de_las_tx(conn, validadas["transacciones"])
        for ajuste in validadas["ajustes"]:
            store.guardar_moneda_simbolo(conn, ajuste["valor"])
        counts["ajustes"] = len(validadas["ajustes"])
        conn.commit()
    except sqlite3.IntegrityError as e:
        conn.rollback()
        raise ErrorDeDominio(_mensaje_integridad(e))
    return {"counts": counts, "texto": _texto_importado(counts)}


def aviso_truncate() -> dict:
    entidades = [nombres[1] for _t, _c, _m, nombres in IMPORT_TABLES]
    texto = (
        f"Esto borra permanentemente todos los {', '.join(entidades[:-1])} y {entidades[-1]}. "
        "Se conservan los ajustes y las suscripciones push."
    )
    return {"palabra": PALABRA_TRUNCATE, "texto": texto, "entidades": entidades}


def exportar_filas(conn) -> dict:
    filas = {
        table: [dict(r) for r in conn.execute(f"SELECT * FROM {table} ORDER BY rowid")]
        for table, *_ in IMPORT_TABLES
    }
    filas["ajustes"] = [dict(r) for r in conn.execute("SELECT clave, valor FROM ajustes ORDER BY clave")]
    return filas


def vaciar_tablas(conn) -> None:
    for table, *_ in IMPORT_TABLES:
        conn.execute(f"DELETE FROM {table}")
        conn.execute("DELETE FROM sqlite_sequence WHERE name = ?", (table,))
