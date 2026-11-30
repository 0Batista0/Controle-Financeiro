import pytest
from datetime import date
from financeiro.dominio.categoria import Categoria
from financeiro.dominio.lancamento import Lancamento
from financeiro.dominio.fechamento import Fechamento
from financeiro.dominio.conciliacao import Conciliacao

def test_conciliacao_sucesso():
    cat = Categoria("Vendas", "receita")
    l1 = Lancamento("Venda 1", 500.0, cat, date(2026, 5, 10))
    fechamento = Fechamento(date(2026, 5, 1), date(2026, 5, 31), [l1])
    
    conciliacao = Conciliacao(fechamento)
    assert conciliacao.validar_conciliacao(500.0) is True

def test_conciliacao_falha():
    cat = Categoria("Vendas", "receita")
    l1 = Lancamento("Venda 1", 500.0, cat, date(2026, 5, 10))
    fechamento = Fechamento(date(2026, 5, 1), date(2026, 5, 31), [l1])
    
    conciliacao = Conciliacao(fechamento)
    with pytest.raises(ValueError):
        conciliacao.validar_conciliacao(450.0)