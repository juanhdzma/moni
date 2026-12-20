import re
from pathlib import Path

from backend.main import app

LIB = Path(__file__).resolve().parents[3] / "web" / "src" / "lib"
CARPETAS = ("api", "seguridad")
# client.ts no consume endpoints: solo lista prefijos de login para no redirigir al fallar.
OMITIDOS = {"client.ts"}
ENTIDADES = ("tx", "pasivo", "inv", "activo", "rec", "cobrar")
# Rutas del backend que ningun archivo de web consume: /api/push/enviar la usa un cliente externo con bearer.
SIN_CONSUMIDOR_EN_WEB = {("/api/push/enviar", "post")}

LITERAL = re.compile(r"""(['"`])(/api/[^'"`]*)\1""")
POST_ANTES = re.compile(r"\bpost(<[^()]*>)?\($")
METODO = re.compile(r"method:\s*'(\w+)'")


def _normalizar(ruta):
    ruta = re.sub(r"\$\{query\(.*?\)\}", "", ruta)
    ruta = re.sub(r"\{(\w+)(:\w+)?\}", "{}", ruta)
    return re.sub(r"\$\{[^}]*\}", "{}", ruta)


def _llamadas_del_front():
    llamadas = set()
    for carpeta in CARPETAS:
        for archivo in sorted((LIB / carpeta).glob("*.ts")):
            if archivo.name in OMITIDOS:
                continue
            texto = archivo.read_text()
            for m in LITERAL.finditer(texto):
                resto = texto[m.end():m.end() + 160]
                siguiente = LITERAL.search(resto)
                resto = resto[:siguiente.start()] if siguiente else resto
                metodo = METODO.search(resto)
                if metodo:
                    verbo = metodo.group(1).lower()
                else:
                    verbo = "post" if POST_ANTES.search(texto[max(0, m.start() - 40):m.start()]) else "get"
                rutas = [m.group(2)]
                if "${entidad}" in rutas[0]:
                    rutas = [rutas[0].replace("${entidad}", e) for e in ENTIDADES]
                for ruta in rutas:
                    llamadas.add((_normalizar(ruta), verbo, archivo.name))
    return llamadas


def _rutas_del_openapi():
    return {
        (re.sub(r"\{\w+\}", "{}", ruta), verbo)
        for ruta, metodos in app.openapi()["paths"].items()
        for verbo in metodos
    }


def test_cada_llamada_del_front_existe_en_el_openapi_con_ese_metodo():
    llamadas = _llamadas_del_front()
    assert len(llamadas) > 60, "el extractor dejo de encontrar las llamadas de web/src/lib"
    publicadas = _rutas_del_openapi()
    huerfanas = sorted((r, v, f) for r, v, f in llamadas if (r, v) not in publicadas)
    assert huerfanas == []


def test_cada_ruta_del_backend_tiene_consumidor_en_el_front_o_esta_documentada():
    consumidas = {(r, v) for r, v, _ in _llamadas_del_front()}
    sin_consumidor = sorted(_rutas_del_openapi() - consumidas - SIN_CONSUMIDOR_EN_WEB)
    assert sin_consumidor == []
