from ..base.formato import cop
from ..base.numeros import pesos
from ..catalogo.constantes import CATEGORIAS_SISTEMA

_GASTO = CATEGORIAS_SISTEMA["gasto"]
_INGRESO = CATEGORIAS_SISTEMA["ingreso"]

PREFIJOS_TX = {
    "inversion_nueva": "Nueva inversión",
    "aporte": "Aporte",
    "rendimiento": "Rendimiento",
    "retiro_total": "Retiro total",
    "retiro_parcial": "Retiro parcial",
    "compra": "Compra",
    "venta": "Venta",
    "prestamo": "Préstamo",
    "cobro": "Cobro",
    "adelanto": "Adelanto",
    "credito": "Crédito",
}

PREFIJOS_PAGO = {"cuota": "Cuota", "abono": "Abono", "liquidar": "Liquidación"}


def descripcion_tx(prefijo: str, nombre: str) -> str:
    return f"{PREFIJOS_TX[prefijo]} · {nombre}"


def _tx(fecha: str, tipo: str, categoria: str, prefijo: str, nombre: str, monto: float, notas: str = "") -> dict:
    return {
        "fecha": fecha,
        "tipo": tipo,
        "categoria": categoria,
        "descripcion": descripcion_tx(prefijo, nombre),
        "monto": monto,
        "notas": notas,
    }


def tx_inversion_nueva(inv: dict) -> dict:
    return _tx(inv["fecha_inicio"], "gasto", _GASTO["inversion"], "inversion_nueva", inv["nombre"], inv["monto_invertido"])


def tx_aporte(nombre: str, monto: float, fecha: str, notas: str) -> dict:
    return _tx(fecha, "gasto", _GASTO["inversion"], "aporte", nombre, monto, notas)


def tx_rendimiento(nombre: str, monto: float, fecha: str, notas: str) -> dict:
    return _tx(fecha, "ingreso", _INGRESO["intereses"], "rendimiento", nombre, monto, notas)


def tx_retiro(prefijo: str, nombre: str, monto: float, fecha: str, notas: str) -> dict:
    return _tx(fecha, "ingreso", _INGRESO["retiro_inversion"], prefijo, nombre, monto, notas)


def tx_compra_activo(activo: dict) -> dict:
    return _tx(activo["fecha_adquisicion"], "gasto", _GASTO["compra_activos"], "compra", activo["nombre"], activo["valor_inicial"])


def tx_venta_activo(nombre: str, precio: float, fecha: str, notas: str) -> dict:
    return _tx(fecha, "ingreso", _INGRESO["venta_activos"], "venta", nombre, precio, notas)


def tx_prestamo(nombre: str, monto: float, fecha: str, notas: str) -> dict:
    return _tx(fecha, "gasto", _GASTO["prestamo_otorgado"], "prestamo", nombre, monto, notas)


def tx_cobro(nombre: str, monto: float, fecha: str, notas: str) -> dict:
    return _tx(fecha, "ingreso", _INGRESO["cobro_prestamo"], "cobro", nombre, monto, notas)


def tx_adelanto_tarjeta(nombre: str, monto: float, fecha: str, notas: str, comision: float) -> dict:
    return {
        **_tx(fecha, "ingreso", _INGRESO["avance_tarjeta"], "adelanto", nombre, monto, notas),
        "costo": pesos(comision),
    }


def descripcion_pago(nombre: str, capital: float, intereses: float, modo: str = "cuota") -> str:
    return f"{PREFIJOS_PAGO[modo]} · {nombre} (capital {cop(capital)}, intereses {cop(intereses)})"


def tx_pago_pasivo(
    nombre: str, modo: str, capital: float, intereses: float, monto: float, fecha: str, notas: str, costo: float
) -> dict:
    return {
        "fecha": fecha, "tipo": "transfer", "categoria": CATEGORIAS_SISTEMA["transfer"]["pago_pasivo"],
        "descripcion": descripcion_pago(nombre, capital, intereses, modo),
        "monto": monto, "notas": notas, "costo": costo,
    }


def tx_credito_recibido(pasivo: dict) -> dict:
    return _tx(pasivo["fecha_inicio"], "ingreso", _INGRESO["credito_recibido"], "credito", pasivo["nombre"], pasivo["monto_inicial"])
