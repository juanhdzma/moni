import pytest

from backend.calculos.catalogo import categorias as C
from backend.calculos.catalogo.categorias import CategoriaDuplicada


def test_categorias_con_custom():
    cats = C.categorias_con_custom([
        {"tipo": "ingreso", "nombre": "Freelance"},
        {"tipo": "ingreso", "nombre": "Intereses"},
        {"tipo": "gasto", "nombre": "Viajes"},
    ])
    assert list(cats) == ["ingreso", "gasto", "transfer"]
    assert cats["ingreso"][-1] == {"nombre": "Freelance", "sistema": False, "aria_eliminar": "Eliminar Freelance", "confirmar_eliminar": "¿Eliminar la categoría «Freelance»?"}
    assert [c["nombre"] for c in cats["ingreso"]].count("Intereses") == 1
    assert cats["gasto"] == [{"nombre": "Inversión", "sistema": True}, {"nombre": "Compra activos", "sistema": True}, {"nombre": "Préstamo otorgado", "sistema": True}, {"nombre": "Viajes", "sistema": False, "aria_eliminar": "Eliminar Viajes", "confirmar_eliminar": "¿Eliminar la categoría «Viajes»?"}]
    assert C.categorias_con_custom([])["transfer"] == [{"nombre": "Pago pasivo", "sistema": True}]


def test_es_categoria_sistema():
    assert C.es_categoria_sistema("ingreso", "Intereses")
    assert not C.es_categoria_sistema("gasto", "Freelance")
    assert not C.es_categoria_sistema("otro", "Intereses")


def test_validar_categoria_solo_comprueba_duplicados():
    assert C.validar_categoria("Mercado", ["Viajes"]) is None
    for nombre, existentes in [("Inversión", []), ("Intereses", []), ("Viajes", ["Viajes"])]:
        with pytest.raises(CategoriaDuplicada) as e:
            C.validar_categoria(nombre, existentes)
        assert (e.value.mensaje, e.value.status) == ("Categoría repetida", 409)


def test_categorias_con_custom_ignora_tipos_desconocidos_y_no_muta_el_sistema():
    cats = C.categorias_con_custom([{"tipo": "otro", "nombre": "X"}, {"tipo": "gasto", "nombre": "Viajes"}])
    assert "otro" not in cats and cats["gasto"][-1] == {"nombre": "Viajes", "sistema": False, "aria_eliminar": "Eliminar Viajes", "confirmar_eliminar": "¿Eliminar la categoría «Viajes»?"}
    assert C.categorias_con_custom([])["gasto"][-1] == {"nombre": "Préstamo otorgado", "sistema": True}
    assert C.NOMBRES_SISTEMA == {
        "Crédito recibido", "Avance de tarjeta", "Intereses", "Dividendos", "Venta activos", "Cobro préstamo", "Préstamo otorgado",
        "Inversión", "Compra activos", "Pago pasivo", "Retiro inversión",
    }


def test_categorias_manuales_quita_las_internas_y_pone_primero_las_propias():
    cats = C.categorias_con_custom([{"tipo": "ingreso", "nombre": "Salario"}])
    assert C.categorias_manuales(cats, "ingreso") == ["Salario", "Intereses", "Dividendos"]
    assert C.categorias_manuales(cats, "gasto") == []
