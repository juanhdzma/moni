import json
import logging
import sys

FORMATO = "ts=%(asctime)s level=%(levelname)s logger=%(name)s msg=%(message)s"
LOGGERS_DE_UVICORN = ("uvicorn", "uvicorn.error", "uvicorn.access")


def _escapar(texto: str) -> str:
    return json.dumps(texto, ensure_ascii=False)


class FormatoClaveValor(logging.Formatter):
    def format(self, record):
        plano = logging.makeLogRecord(
            {**record.__dict__, "msg": _escapar(record.getMessage()), "args": None, "exc_info": None, "exc_text": None, "stack_info": None}
        )
        record.message = record.getMessage()
        linea = super().format(plano)
        if record.exc_info:
            linea += f" exc={_escapar(self.formatException(record.exc_info))}"
        return linea


def configurar_logs():
    salida = logging.StreamHandler(sys.stderr)
    salida.setFormatter(FormatoClaveValor(FORMATO))
    logging.basicConfig(level=logging.INFO, handlers=[salida])
    # uvicorn trae sus propios handlers y formato: se quitan para que todo salga por el del root
    for nombre in LOGGERS_DE_UVICORN:
        logger = logging.getLogger(nombre)
        logger.handlers = []
        logger.propagate = True
