import json
import sys
from types import SimpleNamespace

from ..api.meta import meta
from ..main import app
from ..schemas.meta import MetaOut


def meta_sin_dispositivo() -> dict:
    return MetaOut.model_validate(meta(SimpleNamespace(headers={}))).model_dump(mode="json")


if __name__ == "__main__":
    salida = meta_sin_dispositivo() if sys.argv[1:] == ["meta"] else app.openapi()
    print(json.dumps(salida, ensure_ascii=False, indent=2))
