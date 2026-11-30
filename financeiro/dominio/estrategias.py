"""Strategy: rendimento, juros e correção monetária.

São três contratos porque os parâmetros e o significado diferem.
As taxas são sempre informadas por quem usa: nada de índice fixo no código.
"""
from abc import ABC, abstractmethod


def _nao_negativo(**valores):
    for nome, valor in valores.items():
        if valor < 0:
            raise ValueError(f"{nome} não pode ser negativo.")


class EstrategiaRendimento(ABC):
    @abstractmethod
    def render(self, valor: float, meses: int) -> float:
        """Devolve apenas o valor rendido."""


class EstrategiaJuros(ABC):
    @abstractmethod
    def montante(self, capital: float, taxa: float, periodos: int) -> float: ...


class EstrategiaCorrecao(ABC):
    @abstractmethod
    def corrigir(self, valor: float) -> float: ...


class JurosSimples(EstrategiaJuros):
    def montante(self, capital, taxa, periodos):
        _nao_negativo(capital=capital, taxa=taxa, periodos=periodos)
        return round(capital * (1 + taxa * periodos), 2)


class JurosCompostos(EstrategiaJuros):
    def montante(self, capital, taxa, periodos):
        _nao_negativo(capital=capital, taxa=taxa, periodos=periodos)
        return round(capital * (1 + taxa) ** periodos, 2)


class RendimentoPoupanca(EstrategiaRendimento):
    def __init__(self, taxa_mensal: float):
        _nao_negativo(taxa=taxa_mensal)
        self.taxa_mensal = taxa_mensal

    def render(self, valor, meses):
        return round(JurosCompostos().montante(valor, self.taxa_mensal, meses) - valor, 2)


class RendimentoCDBPrefixado(EstrategiaRendimento):
    def __init__(self, taxa_anual: float):
        _nao_negativo(taxa=taxa_anual)
        self.taxa_anual = taxa_anual

    def render(self, valor, meses):
        _nao_negativo(valor=valor, meses=meses)
        return round(valor * ((1 + self.taxa_anual) ** (meses / 12) - 1), 2)


class RendimentoCDBPosFixado(EstrategiaRendimento):
    """Rende conforme um índice que muda todo mês (0.01 = 1%)."""

    def __init__(self, indices_mensais: list[float]):
        for indice in indices_mensais:
            _nao_negativo(indice=indice)
        self.indices_mensais = tuple(indices_mensais)

    def render(self, valor, meses):
        _nao_negativo(valor=valor, meses=meses)
        if meses > len(self.indices_mensais):
            raise ValueError("Faltam índices para o prazo informado.")
        total = valor
        for indice in self.indices_mensais[:meses]:
            total *= 1 + indice
        return round(total - valor, 2)


class CorrecaoPorIndices(EstrategiaCorrecao):
    """Acumula uma série de índices mensais (0.01 = 1%)."""

    def __init__(self, indices: list[float]):
        self.indices = tuple(indices)

    def corrigir(self, valor):
        _nao_negativo(valor=valor)
        for indice in self.indices:
            valor *= 1 + indice
        return round(valor, 2)


class CorrecaoIPCA(CorrecaoPorIndices):
    pass


class CorrecaoSelic(CorrecaoPorIndices):
    pass
