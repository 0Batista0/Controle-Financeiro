class Conta:
    def __init__(self, nome: str, saldo_inicial: float = 0.0):
        if not nome or not nome.strip():
            raise ValueError("O nome da conta não pode ser vazio.")
        self.nome = nome.strip()
        self.saldo = saldo_inicial

    def depositar(self, valor: float):
        if valor <= 0:
            raise ValueError("O valor do depósito deve ser positivo.")
        self.saldo += valor

    def sacar(self, valor: float):
        if valor <= 0:
            raise ValueError("O valor do saque deve ser positivo.")
        if valor > self.saldo:
            raise ValueError("Saldo insuficiente.")
        self.saldo -= valor