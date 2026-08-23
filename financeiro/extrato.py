from typing import List
from financeiro.fechamento import Fechamento

class Extrato:
    def __init__(self, fechamentos: List[Fechamento]):
        self.fechamentos = fechamentos

    def total_receitas(self) -> float:
        return sum(f.total_creditos() for f in self.fechamentos)

    def total_despesas(self) -> float:
        return sum(f.total_debitos() for f in self.fechamentos)

    def saldo_final(self) -> float:
        return self.total_receitas() - self.total_despesas()