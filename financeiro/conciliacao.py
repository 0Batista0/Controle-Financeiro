from financeiro.fechamento import Fechamento

class Conciliacao:
    def __init__(self, fechamento: Fechamento):
        self.fechamento = fechamento

    def esta_conciliado(self, saldo_esperado: float) -> bool:
        # Usa round para evitar divergências em números com ponto flutuante (float)
        return round(self.fechamento.saldo_periodo(), 2) == round(saldo_esperado, 2)

    def validar_conciliacao(self, saldo_esperado: float) -> bool:
        if not self.esta_conciliado(saldo_esperado):
            raise ValueError("Conciliação falhou: o saldo do período não bate com o esperado.")
        return True