DISPOSITIVOS = (("iPhone", "iPhone"), ("iPad", "iPad"), ("Android", "Android"), ("Macintosh", "Mac"), ("Windows", "Windows"))
CONFIRMAR_AGREGAR_PASSKEY = "Confirma con tu clave para activar la passkey en «{nombre}»."


def nombre_dispositivo(user_agent: str, por_defecto: str = "Este dispositivo") -> str:
    return next((nombre for marca, nombre in DISPOSITIVOS if marca in user_agent), por_defecto)


def textos_sesion(fila: dict) -> dict:
    return {
        "titulo": "Esta sesión" if fila["actual"] else fila["user_agent"] or "Sesión",
        "detalle": f"{fila['ip']} · {fila['metodo']} · {fila['ultimo_uso_texto']}",
        "confirmar_eliminar": (
            "Confirma con tu clave para revocar la sesión de "
            f"«{nombre_dispositivo(fila['user_agent'], 'otro dispositivo')}»."
        ),
    }


def textos_passkey(fila: dict) -> dict:
    return {
        "detalle": f"Último uso: {fila['ultimo_uso_texto']}",
        "confirmar_eliminar": f"Confirma con tu clave para eliminar la passkey «{fila['nombre']}».",
    }
