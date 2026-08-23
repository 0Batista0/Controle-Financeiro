from datetime import date
import pytest
from financeiro.categoria import Categoria
from financeiro.lancamento import Lancamento
from financeiro.fechamento import Fechamento

def test_fechamento_calculo_saldo():
    cat = Categoria("Geral")
    l1 = Lancamento("Salário", 3000.0, date(2026, 1, 5), cat, "CREDITO")
    l2 = Lancamento("Aluguel", 1000.0, date(2026, 1, 10), cat, "DEBITO")
    
    fechamento = Fechamento(date(2026, 1, 1), date(2026, 1, 31), [l1, l2])
    
    assert fechamento.total_creditos() == 3000.0
    assert fechamento.total_debitos() == 1000.0
    assert fechamento.saldo_periodo() == 2000.0

def test_fechamento_datas_invalidas():
    with pytest.raises(ValueError, match="Data inicial não pode ser maior que a data final."):
        Fechamento(date(2026, 1, 31), date(2026, 1, 1), [])