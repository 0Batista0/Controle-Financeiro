from datetime import date
import pytest
from financeiro.categoria import Categoria
from financeiro.lancamento import Lancamento
from financeiro.fechamento import Fechamento
from financeiro.conciliacao import Conciliacao

def test_conciliacao_com_sucesso():
    cat = Categoria("Geral")
    l1 = Lancamento("Salário", 2000.0, date(2026, 1, 5), cat, "CREDITO")
    l2 = Lancamento("Luz", 200.0, date(2026, 1, 10), cat, "DEBITO")
    
    fechamento = Fechamento(date(2026, 1, 1), date(2026, 1, 31), [l1, l2])
    conciliacao = Conciliacao(fechamento)
    
    # Saldo do período: 2000 - 200 = 1800.0
    assert conciliacao.esta_conciliado(1800.0) is True
    assert conciliacao.validar_conciliacao(1800.0) is True

def test_conciliacao_com_erro_de_saldo():
    cat = Categoria("Geral")
    l1 = Lancamento("Salário", 2000.0, date(2026, 1, 5), cat, "CREDITO")
    
    fechamento = Fechamento(date(2026, 1, 1), date(2026, 1, 31), [l1])
    conciliacao = Conciliacao(fechamento)
    
    # Tentar conciliar com um saldo diferente do real (esperando 1500, mas o real é 2000)
    assert conciliacao.esta_conciliado(1500.0) is False
    with pytest.raises(ValueError, match="Conciliação falhou"):
        conciliacao.validar_conciliacao(1500.0)