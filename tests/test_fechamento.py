import pytest
from datetime import date
from financeiro.dominio.categoria import Categoria
from financeiro.dominio.lancamento import Lancamento
from financeiro.dominio.fechamento import Fechamento

def test_fechamento_calculo_totais():
    cat_rec = Categoria("Salário", "receita")
    cat_desp = Categoria("Aluguel", "despesa")

    l1 = Lancamento("Salário Mês", 3000.0, cat_rec, date(2026, 5, 10))
    l2 = Lancamento("Aluguel Mês", 1200.0, cat_desp, date(2026, 5, 15))

    fechamento = Fechamento(date(2026, 5, 1), date(2026, 5, 31), [l1, l2])

    assert fechamento.total_receitas() == 3000.0
    assert fechamento.total_despesas() == 1200.0
    assert fechamento.saldo_periodo() == 1800.0

def test_fechamento_datas_invalidas():
    with pytest.raises(ValueError):
        Fechamento(date(2026, 5, 31), date(2026, 5, 1), [])