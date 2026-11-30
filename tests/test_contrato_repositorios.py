"""A mesma suíte roda contra memória e SQLite."""
from datetime import date

import pytest

from financeiro.dominio.categoria import Categoria
from financeiro.dominio.conta import Conta
from financeiro.dominio.erros import NaoEncontrado
from financeiro.dominio.lancamento import Lancamento, Status
from financeiro.dominio.meta import Meta
from financeiro.infraestrutura import memoria, sqlite

CAT = Categoria("Lazer", "despesa")


@pytest.fixture(params=["memoria", "sqlite"])
def repos(request, tmp_path):
    if request.param == "memoria":
        yield (memoria.RepositorioLancamentoMemoria(), memoria.RepositorioContaMemoria(),
               memoria.RepositorioCategoriaMemoria(), memoria.RepositorioMetaMemoria(),
               memoria.AuditoriaMemoria())
        return
    conexao = sqlite.conectar(tmp_path / "c.db")
    repositorios = (sqlite.RepositorioLancamentoSQLite(conexao),
                    sqlite.RepositorioContaSQLite(conexao),
                    sqlite.RepositorioCategoriaSQLite(conexao),
                    sqlite.RepositorioMetaSQLite(conexao),
                    sqlite.AuditoriaSQLite(conexao))
    repositorios[1].salvar(Conta("Carteira"))
    repositorios[2].salvar(CAT)
    yield repositorios
    conexao.close()


def novo(descricao="Cinema", dia=10, valor=19.99):
    return Lancamento(descricao, valor, CAT, date(2026, 5, dia))


def test_salvar_e_obter(repos):
    lancamento = novo()
    repos[0].salvar(lancamento)
    lido = repos[0].obter(lancamento.id)
    assert (lido.descricao, lido.valor, lido.data, lido.categoria.nome, lido.status) == (
        "Cinema", 19.99, date(2026, 5, 10), "Lazer", Status.PENDENTE)


def test_obter_inexistente(repos):
    for repo in repos[:3]:
        with pytest.raises(NaoEncontrado):
            repo.obter("nada")


def test_salvar_de_novo_atualiza(repos):
    lancamento = novo()
    repos[0].salvar(lancamento)
    lancamento.conciliar()
    repos[0].salvar(lancamento)
    assert [l.status for l in repos[0].listar()] == [Status.CONCILIADO]


def test_alterar_sem_salvar_nao_persiste(repos):
    lancamento = novo()
    repos[0].salvar(lancamento)
    repos[0].obter(lancamento.id).estornar()
    assert repos[0].obter(lancamento.id).status == Status.PENDENTE


def test_ordem_e_periodo(repos):
    repos[0].salvar_todos([novo("B", 20), novo("C", 1), novo("A", 20)])
    assert [l.descricao for l in repos[0].listar()] == ["C", "A", "B"]
    achados = repos[0].listar_por_periodo(date(2026, 5, 20), date(2026, 5, 31))
    assert [l.descricao for l in achados] == ["A", "B"]


def test_conta_categoria_e_meta(repos):
    _, contas, categorias, metas, auditoria = repos
    contas.salvar(Conta("Banco", 10.5))
    categorias.salvar(CAT)
    metas.salvar(Meta("Lazer", 2026, 5, 100))
    metas.salvar(Meta("Lazer", 2026, 5, 200))
    auditoria.registrar("a")
    auditoria.registrar("b")
    assert contas.obter("Banco").saldo == 10.5
    assert categorias.obter("Lazer").tipo == "despesa"
    assert [m.limite for m in metas.listar()] == [200]
    assert auditoria.listar() == ["a", "b"]
