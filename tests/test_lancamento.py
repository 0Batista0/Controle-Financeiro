import pytest
from datetime import date
from financeiro.dominio.categoria import Categoria
from financeiro.dominio.lancamento import Lancamento

def test_criar_lancamento_valido():
    cat = Categoria("Mercado", "despesa")
    lanc = Lancamento("Supermercado", 150.0, cat)
    
    assert lanc.descricao == "Supermercado"
    assert lanc.valor == 150.0
    assert lanc.categoria.nome == "Mercado"
    assert lanc.data == date.today()

def test_lancamento_valor_invalido():
    cat = Categoria("Salário", "receita")
    with pytest.raises(ValueError):
        Lancamento("Pagamento", -100.0, cat)