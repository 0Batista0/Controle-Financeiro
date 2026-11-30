from financeiro.dominio.lancamento import Lancamento, Status


class Meta:
    """Limite de gasto de uma categoria de despesa em um mês."""

    def __init__(self, categoria: str, ano: int, mes: int, limite: float):
        if not categoria or not categoria.strip():
            raise ValueError("A meta precisa de uma categoria.")
        if not 1 <= mes <= 12:
            raise ValueError("Mês inválido.")
        if limite <= 0:
            raise ValueError("O limite da meta deve ser maior que zero.")
        self.categoria = categoria.strip()
        self.ano = ano
        self.mes = mes
        self.limite = round(float(limite), 2)

    def vale_para(self, lancamento: Lancamento) -> bool:
        return (lancamento.categoria.nome == self.categoria
                and lancamento.categoria.tipo == "despesa"
                and (lancamento.data.year, lancamento.data.month) == (self.ano, self.mes))

    def gasto(self, lancamentos: list[Lancamento]) -> float:
        return round(sum(l.valor for l in lancamentos
                         if self.vale_para(l) and l.status != Status.ESTORNADO), 2)

    def estourada(self, lancamentos: list[Lancamento]) -> bool:
        return self.gasto(lancamentos) > self.limite
