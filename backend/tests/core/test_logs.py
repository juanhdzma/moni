import json
import logging
import subprocess
import sys
from pathlib import Path

from backend.core.logs import FORMATO, FormatoClaveValor


def test_el_mensaje_sale_escapado_y_el_registro_queda_intacto():
    registro = logging.makeLogRecord({"name": "moni", "levelname": "INFO", "msg": 'nombre="%s"', "args": ('a"\nb ñ',)})
    linea = FormatoClaveValor(FORMATO).format(registro)
    assert "\n" not in linea
    assert json.loads(linea.split(" msg=", 1)[1]) == 'nombre="a"\nb ñ"'
    assert registro.message == 'nombre="a"\nb ñ"'


def test_openapi_sale_limpio_por_stdout_aunque_se_logueen_errores():
    codigo = "import logging, runpy; from backend.core.logs import configurar_logs; configurar_logs();" \
        " logging.getLogger('moni').error('sin dist'); runpy.run_module('backend.scripts.openapi', run_name='__main__')"
    r = subprocess.run([sys.executable, "-c", codigo], capture_output=True, text=True, cwd=Path(__file__).parents[3])
    assert "openapi" in json.loads(r.stdout) and "sin dist" in r.stderr


def test_la_excepcion_sale_en_la_misma_linea():
    try:
        raise RuntimeError("boom\nsegunda")
    except RuntimeError:
        registro = logging.makeLogRecord({"name": "moni", "levelname": "ERROR", "msg": "falló", "exc_info": sys.exc_info()})
    linea = FormatoClaveValor(FORMATO).format(registro)
    assert "\n" not in linea and linea.count(" exc=") == 1
    traza = json.loads(linea.split(" exc=", 1)[1])
    assert traza.startswith("Traceback") and "RuntimeError: boom" in traza


def test_los_logs_de_uvicorn_salen_con_el_mismo_formato():
    codigo = (
        "import logging.config; from uvicorn.config import LOGGING_CONFIG; logging.config.dictConfig(LOGGING_CONFIG);"
        " from backend.core.logs import configurar_logs; configurar_logs();"
        " logging.getLogger('uvicorn.access').info('%s - \"%s %s HTTP/%s\" %d', '1.2.3.4', 'GET', '/api/x', '1.1', 200);"
        " logging.getLogger('uvicorn.error').info('arrancó')"
    )
    r = subprocess.run([sys.executable, "-c", codigo], capture_output=True, text=True, check=True, cwd=Path(__file__).parents[3])
    lineas = r.stderr.strip().splitlines()
    assert r.stdout == "" and len(lineas) == 2
    assert all(linea.startswith("ts=") and " msg=" in linea for linea in lineas)
    assert "logger=uvicorn.access" in lineas[0] and "/api/x" in lineas[0]
