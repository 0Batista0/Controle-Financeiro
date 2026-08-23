import pytest
from financeiro.categoria import Categoria

def test_criar_categoria_valida():
    cat = Categoria("Alimentação")
    assert cat.nome == "Alimentação"

def test_criar_categoria_com_nome_vazio():
    with pytest.raises(ValueError, match="O nome da categoria não pode ser vazio."):
        Categoria("   ")