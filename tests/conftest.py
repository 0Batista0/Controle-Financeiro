import pytest

from financeiro.composicao import montar_aplicacao


@pytest.fixture(params=["memoria", "sqlite"])
def armazenamento(request):
    return request.param


@pytest.fixture
def alertas():
    return []


@pytest.fixture
def app(armazenamento, tmp_path, alertas):
    sistema = montar_aplicacao(armazenamento, tmp_path / "t.db", saida=alertas.append)
    sistema.cadastrar_conta.executar("Carteira", 100)
    sistema.cadastrar_categoria.executar("Lazer", "despesa")
    yield sistema
    sistema.fechar()
