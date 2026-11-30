from ...seguridad import tiempo
from ...seguridad.textos import nombre_dispositivo
from .endpoint import nombre_servicio


def fila_suscripcion(fila, endpoint_actual: str | None) -> dict:
    titulo = nombre_dispositivo(fila["user_agent"], "Dispositivo sin identificar")
    activado = f"Activado: {tiempo.texto_bogota(fila['creada'])}" if fila["creada"] else "Sin fecha de activación"
    return {
        "id": fila["id"],
        "titulo": titulo,
        "detalle": f"Servicio de {nombre_servicio(fila['endpoint'])} · {activado}",
        "actual": fila["endpoint"] == endpoint_actual,
        "aria_quitar": f"Quitar {titulo}",
        "confirmar_eliminar": f"¿Dejar de enviar avisos a «{titulo}»?",
    }
