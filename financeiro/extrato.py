from datetime import date
from financeiro.fechamento import Fechamento

class Extrato:
    def __init__(self, fechamentos: list[Fechamento]):
        self.fechamentos = fechamentos

    def total_receitas_acumuladas(self) -> float:
        return sum(f.total_receitas() for f in self.fechamentos)

    def total_despesas_acumuladas(self) -> float:
        return sum(f.total_despesas() for f in self.fechamentos)

    def resultado_consolidado(self) -> float:
        return self.total_receitas_acumuladas() - self.total_despesas_acumuladas()