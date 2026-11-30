from datetime import date

import pytest

from financeiro.dominio.categoria import Categoria
from financeiro.dominio.conciliacao import Conciliacao
from financeiro.dominio.erros import ErroDeDominio, TransicaoInvalida
from financeiro.dominio.extrato import Extrato
from financeiro.dominio.fechamento import Fechamento
from financeiro.dominio.lancamento import Lancamento
from financeiro.dominio.meta import Meta

CAT = Categoria("Lazer", "despesa")


def lanc(valor=10):
    return Lancamento("x", valor, CAT, date(2026, 5, 2))


def periodo(itens):
    return Fechamento(date(2026, 5, 1), date(2026, 5, 31), itens)


def test_transicoes():
    l = lanc()
    l.conciliar()
    l.estornar()
    with pytest.raises(TransicaoInvalida):
        l.conciliar()


def test_estornado_fica_fora_do_fechamento():
    l = lanc()
    l.estornar()
    assert periodo([l, lanc(5)]).total_despesas() == 5


def test_periodo_sem_lancamentos():
    assert periodo([]).saldo_periodo() == 0


def test_extrato_conta_e_detecta_pendencia():
    l = lanc()
    assert Extrato([periodo([l])]).tem_conciliacao_pendente()
    l.conciliar()
    extrato = Extrato([periodo([l])])
    assert extrato.total_lancamentos() == 1
    assert not extrato.tem_conciliacao_pendente()


def test_transferencias():
    assert Conciliacao.conferir_transferencias([lanc(10)], [lanc(4), lanc(6)])
    with pytest.raises(ErroDeDominio, match="não conferem"):
        Conciliacao.conferir_transferencias([lanc(10)], [lanc(9)])


def test_meta():
    meta = Meta("Lazer", 2026, 5, 10)
    assert not meta.estourada([lanc(10)])
    assert meta.estourada([lanc(10.01)])
    with pytest.raises(ValueError):
        Meta("Lazer", 2026, 13, 10)


@pytest.mark.parametrize("valor", [0, -1, 0.001, float("nan"), float("inf")])
def test_valores_invalidos(valor):
    with pytest.raises(ValueError):
        lanc(valor)
