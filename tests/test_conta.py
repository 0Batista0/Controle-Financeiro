import pytest
from financeiro.dominio.conta import Conta

def test_criar_conta_valida():
    conta = Conta("Banco do Brasil", 500.0)
    assert conta.saldo == 500.0

def test_depositar_e_sacar():
    conta = Conta("Nubank", 100.0)
    conta.depositar(50.0)
    assert conta.saldo == 150.0
    conta.sacar(30.0)
    assert conta.saldo == 120.0

def test_saque_saldo_insuficiente():
    conta = Conta("Carteira", 50.0)
    with pytest.raises(ValueError):
        conta.sacar(100.0)