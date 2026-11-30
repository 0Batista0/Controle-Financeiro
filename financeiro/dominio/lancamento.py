import math
import uuid
from datetime import date
from enum import Enum

from financeiro.dominio.categoria import Categoria
from financeiro.dominio.erros import TransicaoInvalida


class Status(Enum):
    PENDENTE = "pendente"
    CONCILIADO = "conciliado"
    ESTORNADO = "estornado"


TRANSICOES = {
    Status.PENDENTE: {Status.CONCILIADO, Status.ESTORNADO},
    Status.CONCILIADO: {Status.ESTORNADO},
    Status.ESTORNADO: set(),
}


class Lancamento:
    def __init__(self, descricao: str, valor: float, categoria: Categoria,
                 data: date = None, conta: str = "Carteira", id: str = None,
                 status: Status = Status.PENDENTE):
        if not descricao or not descricao.strip():
            raise ValueError("A descrição não pode ser vazia.")
        if not math.isfinite(valor) or round(valor, 2) <= 0:
            raise ValueError("O valor do lançamento deve ser maior que zero.")

        self.id = id or str(uuid.uuid4())
        self.descricao = descricao.strip()
        self.valor = round(float(valor), 2)
        self.categoria = categoria
        self.data = data or date.today()
        self.conta = conta
        self._status = status

    @property
    def status(self) -> Status:
        return self._status

    def conciliar(self):
        self._mudar_para(Status.CONCILIADO)

    def estornar(self):
        self._mudar_para(Status.ESTORNADO)

    def _mudar_para(self, novo: Status):
        if novo not in TRANSICOES[self._status]:
            raise TransicaoInvalida(
                f"Lançamento {self._status.value} não pode passar a {novo.value}.")
        self._status = novo
