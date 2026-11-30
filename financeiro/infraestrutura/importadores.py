"""Importadores por banco de origem, escolhidos por Simple Factory.

Os bancos são fictícios: cada um representa um leiaute diferente.
"""
from datetime import datetime

from financeiro.aplicacao.portas import CriadorImportadores, Importador, Movimento
from financeiro.dominio.erros import ErroDeDominio


class _ImportadorComSinal(Importador):
    """Valor negativo é despesa; positivo é receita."""
    campo_data = campo_descricao = campo_valor = formato_data = ""

    def interpretar(self, registros):
        movimentos = []
        for numero, registro in enumerate(registros, start=1):
            try:
                data = datetime.strptime(
                    str(registro[self.campo_data])[:self.tamanho_data], self.formato_data).date()
                valor = self.converter_valor(registro[self.campo_valor])
                descricao = str(registro[self.campo_descricao])
            except (KeyError, ValueError, TypeError, AttributeError) as erro:
                raise ErroDeDominio(f"Registro {numero} inválido: {erro}") from erro
            movimentos.append(Movimento(
                data, descricao, abs(valor), "despesa" if valor < 0 else "receita"))
        return movimentos

    tamanho_data = 10

    def converter_valor(self, texto):
        return float(texto)


class ImportadorBancoX(_ImportadorComSinal):
    """Colunas data (AAAA-MM-DD), descricao, valor (ponto decimal)."""
    campo_data, campo_descricao, campo_valor = "data", "descricao", "valor"
    formato_data = "%Y-%m-%d"


class ImportadorBancoY(_ImportadorComSinal):
    """Colunas Date (DD/MM/AAAA), Memo, Amount (formato brasileiro)."""
    campo_data, campo_descricao, campo_valor = "Date", "Memo", "Amount"
    formato_data = "%d/%m/%Y"

    def converter_valor(self, texto):
        return float(str(texto).replace(".", "").replace(",", "."))


class ImportadorOFX(_ImportadorComSinal):
    campo_data, campo_descricao, campo_valor = "DTPOSTED", "MEMO", "TRNAMT"
    formato_data = "%Y%m%d"
    tamanho_data = 8


class CriadorImportador(CriadorImportadores):
    IMPORTADORES = {"bancox": ImportadorBancoX, "bancoy": ImportadorBancoY, "ofx": ImportadorOFX}

    def criar(self, banco):
        classe = self.IMPORTADORES.get(banco.strip().lower())
        if classe is None:
            raise ErroDeDominio(f"Banco desconhecido: {banco}")
        return classe()
