import pytest
from financeiro.dominio.categoria import Categoria

def test_criar_categoria_valida():
    cat = Categoria("Alimentação", "despesa")
    assert cat.nome == "Alimentação"
    assert cat.tipo == "despesa"

def test_categoria_nome_vazio():
    with pytest.raises(ValueError):
        Categoria("   ", "despesa")

def test_categoria_tipo_invalido():
    with pytest.raises(ValueError):
        Categoria("Investimento", "outros")