from fastapi import APIRouter, Response

from ..calculos.catalogo.categorias import validar_borrado, validar_categoria
from ..core import estado as store
from ..core.afectadas import CATEGORIAS, afectar
from ..core.db import conexion
from ..core.sql import iniciar_escritura
from ..schemas.categorias import CategoriaIn
from ..schemas.respuestas.comun import Categorias
from ..schemas.validadores import TipoTx

router = APIRouter()


@router.post("/api/categorias", status_code=201, response_model=Categorias)
def crear_categoria(body: CategoriaIn, response: Response):
    with conexion() as conn:
        iniciar_escritura(conn)
        nombre = validar_categoria(body.tipo, body.nombre, store.nombres_categorias(conn, body.tipo))
        store.agregar_categoria(conn, body.tipo, nombre)
        conn.commit()
        afectar(response, CATEGORIAS)
        return store.categorias(conn)


@router.delete("/api/categorias", status_code=204)
def borrar_categoria(tipo: TipoTx, nombre: str, response: Response):
    with conexion() as conn:
        validar_borrado(tipo, nombre)
        store.borrar_categoria(conn, tipo, nombre)
        conn.commit()
        afectar(response, CATEGORIAS)
