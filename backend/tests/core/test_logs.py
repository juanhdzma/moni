import json
import logging

from backend.core.logs import FORMATO, FormatoClaveValor


def test_el_mensaje_sale_escapado_y_el_registro_queda_intacto():
    registro = logging.makeLogRecord({"name": "moni", "levelname": "INFO", "msg": 'nombre="%s"', "args": ('a"\nb ñ',)})
    linea = FormatoClaveValor(FORMATO).format(registro)
    assert "\n" not in linea
    assert json.loads(linea.split(" msg=", 1)[1]) == 'nombre="a"\nb ñ"'
    assert registro.message == 'nombre="a"\nb ñ"'
