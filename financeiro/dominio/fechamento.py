from datetime import date

from financeiro.dominio.lancamento import Lancamento, Status


class Fechamento:
    def __init__(self, data_inicio: date, data_fim: date, lancamentos: list[Lancamento]):
        if data_inicio > data_fim:
            raise ValueError("Data inicial não pode ser maior que a data final.")

        self.data_inicio = data_inicio
        self.data_fim = data_fim
        # Referencia (não copia) os lançamentos do período; estornados ficam de fora.
        self.lancamentos = tuple(
            l for l in lancamentos
            if data_inicio <= l.data <= data_fim and l.status != Status.ESTORNADO
        )

    def total_receitas(self) -> float:
        return self._total("receita")

    def total_despesas(self) -> float:
        return self._total("despesa")

    def saldo_periodo(self) -> float:
        return round(self.total_receitas() - self.total_despesas(), 2)

    def tem_pendencias(self) -> bool:
        return any(l.status == Status.PENDENTE for l in self.lancamentos)

    def _total(self, tipo: str) -> float:
        return round(sum(l.valor for l in self.lancamentos if l.categoria.tipo == tipo), 2)
