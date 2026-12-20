from typing import Annotated, Literal
from fastapi import APIRouter, Query, Response

from ..calculos.catalogo.constantes import ID_MAX
from ..calculos import operaciones
from ..calculos.operaciones import listados, movimientos
from ..core.reloj import fecha_o_hoy, hoy_bogota
from ..core.afectadas import PASIVOS, TRANSACCIONES, afectar, con_op_oculta
from ..core.db import conexion
from ..core.estado import coleccion, categorias, filas
from ..core.ops_ocultas import ocultar_op
from ..core.sql import (
    TX_COLS, buscar_row, delete_row, get_row, guardar_y_leer, iniciar_escritura, iniciar_lectura,
    insert_row, update_row,
)
from ..core.pasivos import ajustar_intereses_de_pago
from ..core.tarjetas import aplicar_efecto_en_tarjeta, deshacer_efecto_en_tarjeta, exigir_tarjeta
from ..schemas.respuestas.transacciones import ListadoTx, OpcionesTx, Tx, TxCruda
from ..schemas.transaccion import TxCrear, TxIn
from ..schemas.validadores import CategoriaFiltro, ColumnaTx, DireccionOrden, Id, MesFiltro, TipoTx
from .lecturas import register_lectura

router = APIRouter()
register_lectura(router, "tx", "transacciones", Tx)


def afectar_tx(response: Response, tarjetas: tuple, op_clave: str | None = None) -> None:
    entidades = (TRANSACCIONES, PASIVOS) if any(t is not None for t in tarjetas) else (TRANSACCIONES,)
    afectar(response, *con_op_oculta(entidades, op_clave))


@router.post("/api/tx", name="create_tx", response_model=TxCruda)
def create_tx(body: TxCrear, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        operaciones.validar_tx_manual(body.tipo, body.categoria, categorias(conn))
        data = {**body.model_dump(), "fecha": fecha_o_hoy(body.fecha, hoy_bogota())}
        exigir_tarjeta(conn, data["tarjeta_id"])
        new_id = insert_row(conn, "transacciones", TX_COLS, data)
        aplicar_efecto_en_tarjeta(conn, data)
        ocultar_op(conn, data["op_clave"])
        afectar_tx(response, (data["tarjeta_id"],), data["op_clave"])
        return guardar_y_leer(conn, "transacciones", new_id)


@router.put("/api/tx/{row_id:int}", name="update_tx", response_model=TxCruda)
def update_tx(row_id: Id, body: TxIn, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        anterior = get_row(conn, "transacciones", row_id)
        data = operaciones.completar_tx(body.model_dump(), anterior, body.model_fields_set)
        operaciones.validar_tx_manual(data["tipo"], data["categoria"], categorias(conn), anterior)
        exigir_tarjeta(conn, data["tarjeta_id"], ya_ligada=anterior["tarjeta_id"])
        deshacer_efecto_en_tarjeta(conn, anterior)
        costo = movimientos.costo_tras_editar(anterior, data)
        update_row(conn, "transacciones", [*TX_COLS, "costo"], row_id, {**data, "costo": costo})
        ajustar_intereses_de_pago(conn, anterior, costo)
        aplicar_efecto_en_tarjeta(conn, data)
        afectar_tx(response, (anterior["tarjeta_id"], data["tarjeta_id"]))
        return guardar_y_leer(conn, "transacciones", row_id)


@router.delete("/api/tx/{row_id:int}", status_code=204, name="delete_tx")
def delete_tx(row_id: Id, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        anterior = get_row(conn, "transacciones", row_id)
        deshacer_efecto_en_tarjeta(conn, anterior)
        ajustar_intereses_de_pago(conn, anterior, 0)
        delete_row(conn, "transacciones", row_id)
        conn.commit()
        afectar_tx(response, (anterior["tarjeta_id"],))


@router.get("/api/tx/opciones", response_model=OpcionesTx)
def opciones_tx(tx_id: Id | None = None):
    with conexion() as conn:
        iniciar_lectura(conn)
        tx = get_row(conn, "transacciones", tx_id) if tx_id is not None else None
        ligada = buscar_row(conn, "pasivos", tx["tarjeta_id"]) if tx and tx["tarjeta_id"] else None
        hoy = hoy_bogota()
        return listados.opciones_tx(
            categorias(conn), filas(conn, "pasivos"), tx, hoy.isoformat(), ligada
        )


@router.get("/api/tx", response_model=ListadoTx)
def listar_tx(
    col: ColumnaTx = "fecha",
    dir: DireccionOrden = -1,
    tipo: TipoTx | Literal[""] = "",
    mes: MesFiltro = "",
    cat: CategoriaFiltro = "",
    limite: Annotated[int, Query(ge=1, le=ID_MAX)] = listados.PAGINA_TX,
):
    with conexion() as conn:
        hoy = hoy_bogota()
        return listados.listar_transacciones(
            coleccion(conn, "transacciones", hoy), col, dir, tipo, mes, cat, hoy=hoy, limite=limite
        )
