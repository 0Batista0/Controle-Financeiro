import pytest

from financeiro.dominio import estrategias as e


def test_juros():
    assert e.JurosSimples().montante(1000, 0.1, 2) == 1200
    assert e.JurosCompostos().montante(1000, 0.1, 2) == 1210


def test_rendimentos():
    assert e.RendimentoPoupanca(0.005).render(1000, 1) == 5
    assert e.RendimentoCDBPrefixado(0.12).render(1000, 12) == 120


@pytest.mark.parametrize("classe", [e.CorrecaoIPCA, e.CorrecaoSelic])
def test_correcoes(classe):
    assert classe([0.01, 0.02]).corrigir(100) == 103.02


def test_erros():
    with pytest.raises(ValueError):
        e.JurosSimples().montante(-1, 0.1, 1)
    with pytest.raises(ValueError):
        e.RendimentoPoupanca(-0.1)
    with pytest.raises(TypeError):
        e.EstrategiaJuros()


def test_cdb_pos_fixado():
    cdb = e.RendimentoCDBPosFixado([0.01, 0.02])
    assert cdb.render(1000, 2) == 30.2
    assert cdb.render(1000, 0) == 0
    with pytest.raises(ValueError):
        cdb.render(1000, 3)
