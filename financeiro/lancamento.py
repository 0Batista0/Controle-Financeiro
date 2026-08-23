from datetime import date
from financeiro.categoria import Categoria

class Lancamento:
    def __init__(self, descricao: str, valor: float, data: date, categoria: Categoria, tipo: str = "DEBITO"):
        if not descricao or not descricao.strip():
            raise ValueError("A descrição do lançamento não pode ser vazia.")
        if valor <= 0:
            raise ValueError("O valor do lançamento deve ser maior que zero.")
        if tipo not in ["DEBITO", "CREDITO"]:
            raise ValueError("O tipo deve ser 'DEBITO' ou 'CREDITO'.")

        self.descricao = descricao.strip()
        self.valor = valor
        self.data = data
        self.categoria = categoria
        self.tipo = tipo