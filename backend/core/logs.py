import json
import logging
import sys

FORMATO = "ts=%(asctime)s level=%(levelname)s logger=%(name)s msg=%(message)s"


class FormatoClaveValor(logging.Formatter):
    def formatMessage(self, record):
        return super().formatMessage(
            logging.makeLogRecord({**record.__dict__, "message": json.dumps(record.message, ensure_ascii=False)})
        )


def configurar_logs():
    salida = logging.StreamHandler(sys.stdout)
    salida.setFormatter(FormatoClaveValor(FORMATO))
    logging.basicConfig(level=logging.INFO, handlers=[salida])
