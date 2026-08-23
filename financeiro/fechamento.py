from datetime import date
from typing import List
from financeiro.lancamento import Lancamento

class Fechamento:
    def __init__(self, data_inicio: date, data_fim: date, lancamentos: List[Lancamento]):
        if data_inicio > data_fim:
            raise ValueError ("Data inicial não pode ser maior que a data final.")

        self.data_inicio = data_inicio
        self.data_fim = data_fim

        self.lancamentos = [
            l for l in lancamentos if data_inicio <= l.data <= data_fim
        ]

    def total_debitos(self) -> float:
        return sum(l.valor for l in self.lancamentos if l.tipo == 'DEBITO')

    def total_creditos(self) -> float:
        return sum(l.valor for l in self.lancamentos if l.tipo == 'CREDITO')

    def saldo_periodo(self) -> float:
        return self.total_creditos() - self.total_debitos()