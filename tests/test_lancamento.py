from datetime import date
import pytest
from financeiro.categoria import Categoria
from financeiro.lancamento import Lancamento

def test_criar_lancamento_valido():
    cat = Categoria("Mercado")
    lanc = Lancamento("Supermercado", 150.0, date.today(), cat, "DEBITO")
    assert lanc.descricao == "Supermercado"
    assert lanc.valor == 150.0
    assert lanc.tipo == "DEBITO"

def test_lancamento_valor_invalido():
    cat = Categoria("Mercado")
    with pytest.raises(ValueError, match="O valor do lançamento deve ser maior que zero."):
        Lancamento("Erro", 0, date.today(), cat)