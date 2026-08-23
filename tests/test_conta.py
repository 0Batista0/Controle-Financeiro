import pytest
from financeiro.conta import Conta

def test_criar_conta_com_saldo_inicial():
    conta = Conta("Carteira", 100.0)
    assert conta.nome == "Carteira"
    assert conta.saldo == 100.0

def test_depositar_valor_positivo():
    conta = Conta("Banco", 50.0)
    conta.depositar(30.0)
    assert conta.saldo == 80.0

def test_saque_com_saldo_insuficiente():
    conta = Conta("Banco", 20.0)
    with pytest.raises(ValueError, match="Saldo insuficiente."):
        conta.sacar(50.0)