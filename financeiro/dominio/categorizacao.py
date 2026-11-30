"""Padrão bônus: Chain of Responsibility para categorizar lançamentos importados.

Cada regra decide ou passa adiante. A ordem da corrente é a prioridade.
"""
from abc import ABC, abstractmethod

from financeiro.dominio.categoria import Categoria


class RegraCategorizacao(ABC):
    def __init__(self, proxima: "RegraCategorizacao" = None):
        self.proxima = proxima

    def categorizar(self, descricao: str, valor: float, tipo: str) -> Categoria:
        categoria = self._tentar(descricao, valor, tipo)
        if categoria is not None:
            return categoria
        if self.proxima is None:
            return Categoria("Outros" if tipo == "despesa" else "Outras receitas", tipo)
        return self.proxima.categorizar(descricao, valor, tipo)

    @abstractmethod
    def _tentar(self, descricao: str, valor: float, tipo: str):
        """Devolve uma Categoria ou None."""


class RegraPorDescricao(RegraCategorizacao):
    def __init__(self, termo: str, categoria: Categoria, proxima: RegraCategorizacao = None):
        super().__init__(proxima)
        self.termo = termo.casefold()
        self.categoria = categoria

    def _tentar(self, descricao, valor, tipo):
        if tipo == self.categoria.tipo and self.termo in descricao.casefold():
            return self.categoria
        return None


class RegraPorValor(RegraCategorizacao):
    def __init__(self, minimo: float, categoria: Categoria, proxima: RegraCategorizacao = None):
        super().__init__(proxima)
        self.minimo = minimo
        self.categoria = categoria

    def _tentar(self, descricao, valor, tipo):
        if tipo == self.categoria.tipo and valor >= self.minimo:
            return self.categoria
        return None
