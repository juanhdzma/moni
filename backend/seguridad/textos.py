DISPOSITIVOS = (("iPhone", "iPhone"), ("iPad", "iPad"), ("Android", "Android"), ("Macintosh", "Mac"), ("Windows", "Windows"))


def nombre_dispositivo(user_agent: str) -> str:
    return next((nombre for marca, nombre in DISPOSITIVOS if marca in user_agent), "Este dispositivo")


def textos_sesion(fila: dict) -> dict:
    return {
        "titulo": fila["user_agent"] or "Sesión",
        "detalle": f"{fila['ip']} · {fila['metodo']} · {fila['ultimo_uso_texto']}",
    }


def textos_passkey(fila: dict) -> dict:
    return {
        "detalle": f"Último uso: {fila['ultimo_uso_texto']}",
        "confirmar_eliminar": f"Confirma con tu clave para eliminar la passkey «{fila['nombre']}».",
    }
