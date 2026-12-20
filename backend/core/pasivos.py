from ..calculos.base.numeros import pesos
from ..calculos.catalogo.constantes import CATEGORIAS_SISTEMA
from .sql import actualizar_columnas, buscar_row

_PAGO_PASIVO = CATEGORIAS_SISTEMA["transfer"]["pago_pasivo"]


def tiene_tx_ligadas(conn, tarjeta_id) -> bool:
    return conn.execute("SELECT 1 FROM transacciones WHERE tarjeta_id = ? LIMIT 1", (tarjeta_id,)).fetchone() is not None


def ajustar_intereses_de_pago(conn, tx: dict, costo_nuevo: float) -> None:
    # el costo de un pago es sus intereses: editar o borrar el movimiento mantiene total_intereses al día
    if tx.get("pasivo_id") is None or tx["categoria"] != _PAGO_PASIVO:
        return
    pasivo = buscar_row(conn, "pasivos", tx["pasivo_id"])
    if pasivo is None:
        return
    total = max(0.0, pesos(pasivo["total_intereses"] + costo_nuevo - tx["costo"]))
    actualizar_columnas(conn, "pasivos", pasivo["id"], {"total_intereses": total})
