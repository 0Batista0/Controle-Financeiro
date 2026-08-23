from datetime import date
from financeiro.categoria import Categoria
from financeiro.lancamento import Lancamento
from financeiro.fechamento import Fechamento
from financeiro.extrato import Extrato

def test_extrato_consolida_multiplos_fechamentos():
    cat = Categoria("Geral")
    
    # Fechamento de Janeiro
    l1 = Lancamento("Salário Jan", 3000.0, date(2026, 1, 5), cat, "CREDITO")
    l2 = Lancamento("Aluguel Jan", 1000.0, date(2026, 1, 10), cat, "DEBITO")
    f_jan = Fechamento(date(2026, 1, 1), date(2026, 1, 31), [l1, l2])
    
    # Fechamento de Fevereiro
    l3 = Lancamento("Salário Fev", 3000.0, date(2026, 2, 5), cat, "CREDITO")
    l4 = Lancamento("Aluguel Fev", 1000.0, date(2026, 2, 10), cat, "DEBITO")
    f_fev = Fechamento(date(2026, 2, 1), date(2026, 2, 28), [l3, l4])
    
    # Extrato Consolidado
    extrato = Extrato([f_jan, f_fev])
    
    assert extrato.total_receitas() == 6000.0
    assert extrato.total_despesas() == 2000.0
    assert extrato.saldo_final() == 4000.0