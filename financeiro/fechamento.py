from datetime import date
from financeiro.lancamento import Lancamento

class Fechamento:
    def __init__(self, data_inicio: date, data_fim: date, lancamentos: list[Lancamento]):
        if data_inicio > data_fim:
            raise ValueError("Data inicial não pode ser maior que a data final.")

        self.data_inicio = data_inicio
        self.data_fim = data_fim
        
        # Filtra apenas os lançamentos que pertencem ao período solicitado
        self.lancamentos = [
            l for l in lancamentos if data_inicio <= l.data <= data_fim
        ]

    def total_receitas(self) -> float:
        return sum(l.valor for l in self.lancamentos if l.categoria.tipo == "receita")

    def total_despesas(self) -> float:
        return sum(l.valor for l in self.lancamentos if l.categoria.tipo == "despesa")

    def saldo_periodo(self) -> float:
        return self.total_receitas() - self.total_despesas()