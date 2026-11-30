class Conta:
    def __init__(self, nome: str, saldo_inicial: float = 0.0):
        if not nome or not nome.strip():
            raise ValueError("O nome da conta não pode ser vazio.")
        if saldo_inicial < 0:
            raise ValueError("O saldo inicial não pode ser negativo.")

        self.nome = nome.strip()
        self.saldo = float(saldo_inicial)

    def depositar(self, valor: float):
        if valor <= 0:
            raise ValueError("O valor do depósito deve ser maior que zero.")
        self.saldo += valor

    def sacar(self, valor: float):
        if valor <= 0:
            raise ValueError("O valor do saque deve ser maior que zero.")
        if valor > self.saldo:
            raise ValueError("Saldo insuficiente.")
        self.saldo -= valor