from financeiro.fechamento import Fechamento

class Conciliacao:
    def __init__(self, fechamento: Fechamento):
        self.fechamento = fechamento

    def esta_conciliado(self, saldo_esperado: float) -> bool:
        return self.fechamento.saldo_periodo() == saldo_esperado

    def validar_conciliacao(self, saldo_esperado: float):
        if not self.esta_conciliado(saldo_esperado):
            raise ValueError("Conciliação falhou: o saldo do período não bate com o esperado.")
        return True