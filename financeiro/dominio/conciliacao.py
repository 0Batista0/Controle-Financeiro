from financeiro.dominio.erros import ErroDeDominio
from financeiro.dominio.fechamento import Fechamento
from financeiro.dominio.lancamento import Lancamento


class Conciliacao:
    def __init__(self, fechamento: Fechamento):
        self.fechamento = fechamento

    def esta_conciliado(self, saldo_esperado: float) -> bool:
        # round evita divergências de ponto flutuante
        return round(self.fechamento.saldo_periodo(), 2) == round(saldo_esperado, 2)

    def validar_conciliacao(self, saldo_esperado: float) -> bool:
        if not self.esta_conciliado(saldo_esperado):
            raise ErroDeDominio(
                "Conciliação falhou: o saldo do período é "
                f"{self.fechamento.saldo_periodo():.2f}, mas o esperado é {saldo_esperado:.2f}.")
        return True

    @staticmethod
    def conferir_transferencias(debitos: list[Lancamento], creditos: list[Lancamento]) -> bool:
        """O que saiu de uma conta precisa ter entrado na outra."""
        saiu = round(sum(l.valor for l in debitos), 2)
        entrou = round(sum(l.valor for l in creditos), 2)
        if saiu != entrou:
            raise ErroDeDominio(
                f"Transferências não conferem: débitos {saiu:.2f}, créditos {entrou:.2f}.")
        return True
