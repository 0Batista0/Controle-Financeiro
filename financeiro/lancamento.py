from datetime import date
from financeiro.categoria import Categoria

class Lancamento:
    def __init__(self, descricao: str, valor: float, categoria: Categoria, data: date = None):
        if not descricao or not descricao.strip():
            raise ValueError("A descrição não pode ser vazia.")
        if valor <= 0:
            raise ValueError("O valor do lançamento deve ser maior que zero.")

        self.descricao = descricao.strip()
        self.valor = float(valor)
        self.categoria = categoria
        self.data = data or date.today()