from financeiro.dominio.fechamento import Fechamento


class Extrato:
    def __init__(self, fechamentos: list[Fechamento]):
        self.fechamentos = tuple(fechamentos)

    def total_lancamentos(self) -> int:
        return sum(len(f.lancamentos) for f in self.fechamentos)

    def total_receitas_acumuladas(self) -> float:
        return round(sum(f.total_receitas() for f in self.fechamentos), 2)

    def total_despesas_acumuladas(self) -> float:
        return round(sum(f.total_despesas() for f in self.fechamentos), 2)

    def resultado_consolidado(self) -> float:
        return round(self.total_receitas_acumuladas() - self.total_despesas_acumuladas(), 2)

    def tem_conciliacao_pendente(self) -> bool:
        return any(f.tem_pendencias() for f in self.fechamentos)
