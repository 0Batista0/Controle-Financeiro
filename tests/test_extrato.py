from datetime import date
from financeiro.dominio.categoria import Categoria
from financeiro.dominio.lancamento import Lancamento
from financeiro.dominio.fechamento import Fechamento
from financeiro.dominio.extrato import Extrato

def test_extrato_consolidado():
    cat_rec = Categoria("Serviços", "receita")
    cat_desp = Categoria("Impostos", "despesa")

    l1 = Lancamento("Projeto A", 2000.0, cat_rec, date(2026, 4, 10))
    l2 = Lancamento("Imposto A", 300.0, cat_desp, date(2026, 4, 15))
    f1 = Fechamento(date(2026, 4, 1), date(2026, 4, 30), [l1, l2])

    l3 = Lancamento("Projeto B", 1500.0, cat_rec, date(2026, 5, 10))
    f2 = Fechamento(date(2026, 5, 1), date(2026, 5, 31), [l3])

    extrato = Extrato([f1, f2])

    assert extrato.total_receitas_acumuladas() == 3500.0
    assert extrato.total_despesas_acumuladas() == 300.0
    assert extrato.resultado_consolidado() == 3200.0