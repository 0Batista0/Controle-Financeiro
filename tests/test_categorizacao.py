"""Padrão bônus: Chain of Responsibility."""
from financeiro.dominio.categoria import Categoria
from financeiro.dominio.categorizacao import RegraPorDescricao, RegraPorValor

COMIDA = Categoria("Alimentação", "despesa")
GRANDE = Categoria("Grandes despesas", "despesa")
corrente = RegraPorDescricao("mercado", COMIDA, RegraPorValor(1000, GRANDE))


def nome(descricao, valor, tipo="despesa"):
    return corrente.categorizar(descricao, valor, tipo).nome


def test_primeira_regra_que_decide_vence():
    assert nome("MERCADO atacado", 5000) == "Alimentação"


def test_passa_adiante():
    assert nome("Geladeira", 2000) == "Grandes despesas"


def test_ninguem_decide():
    assert nome("Xerox", 2) == "Outros"
    assert nome("Pix recebido", 2, "receita") == "Outras receitas"


def test_regra_respeita_o_tipo():
    assert nome("Estorno mercado", 5, "receita") == "Outras receitas"
