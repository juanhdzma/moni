from ..base.fechas import fecha_dma
from ..base.formato import cop


def confirmar_eliminar(nombre: str) -> str:
    return f'¿Eliminar "{nombre}"?'


def _titulo(accion: str, fila: dict) -> str:
    return f"{accion} · {fila['nombre']}"


def con_textos_activo(activo: dict) -> dict:
    fecha = activo.get("fecha_adquisicion")
    return {**activo, "textos": {
        "compra": f"Compra {cop(activo['valor_inicial'])}",
        "desde": f"Adquirido {fecha_dma(fecha)}" if fecha else None,
        "titulo_valor": _titulo("Actualizar valor", activo),
        "titulo_venta": _titulo("Vender", activo),
        "confirmar_eliminar": confirmar_eliminar(activo["nombre"]),
    }}


def con_textos_inversion(inv: dict) -> dict:
    fecha = inv.get("fecha_inicio")
    return {**inv, "textos": {
        "invertido": f"Invertido {cop(inv['monto_invertido'])}",
        "desde": f"Desde {fecha_dma(fecha)}" if fecha else None,
        "titulo_rendimiento": _titulo("Registrar rendimiento", inv),
        "titulo_valor": _titulo("Actualizar valor", inv),
        "titulo_aporte": _titulo("Invertir más", inv),
        "titulo_retiro": _titulo("Retirar", inv),
        "confirmar_eliminar": confirmar_eliminar(inv["nombre"]),
    }}


def con_textos_recurrente(rec: dict) -> dict:
    accion = "Pausar" if rec["activo"] else "Activar"
    return {**rec, "textos": {
        "detalle": f"{rec['frecuencia_label']} · {cop(rec['monto'])}",
        "accion_alternar": accion,
        "aria_alternar": f"{accion}: {rec['nombre']}",
        "titulo_registrar": _titulo("Registrar", rec),
        "confirmar_eliminar": confirmar_eliminar(rec["nombre"]),
    }}
