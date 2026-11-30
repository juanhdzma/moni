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
        " logging.getLogger('moni').error('sin dist'); runpy.run_module('backend.openapi', run_name='__main__')"
    r = subprocess.run([sys.executable, "-c", codigo], capture_output=True, text=True, cwd=Path(__file__).parents[3])
    assert "openapi" in json.loads(r.stdout) and "sin dist" in r.stderr
