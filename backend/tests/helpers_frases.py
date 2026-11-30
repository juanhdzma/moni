def texto_de(frase: dict) -> str:
    return "".join(p["texto"] for p in frase["partes"])
