from datetime import date

import pytest

from financeiro.aplicacao import manipuladores as m
from financeiro.aplicacao.casos_de_uso import RegistrarLancamento
from financeiro.composicao import montar_aplicacao
from financeiro.dominio.categoria import Categoria
from financeiro.dominio.conta import Conta
from financeiro.dominio.eventos import LancamentoRegistrado, MetaEstourada
from financeiro.dominio.lancamento import Lancamento
from financeiro.dominio.meta import Meta
from financeiro.infraestrutura import memoria
from financeiro.infraestrutura.barramento import BarramentoEmMemoria

LAZER = Categoria("Lazer", "despesa")


class BarramentoEspiao:
    def __init__(self):
        self.eventos = []

    def publicar(self, evento):
        self.eventos.append(evento)


class NotificacaoQuebrada:
    def enviar(self, mensagem):
        raise RuntimeError("servidor fora do ar")


def evento(valor=20):
    return LancamentoRegistrado(Lancamento("Show", valor, LAZER, date(2026, 5, 3)))


def test_publica_depois_de_salvar():
    lancamentos = memoria.RepositorioLancamentoMemoria()
    contas = memoria.RepositorioContaMemoria()
    categorias = memoria.RepositorioCategoriaMemoria()
    contas.salvar(Conta("Carteira"))
    categorias.salvar(LAZER)
    vistos = []
    barramento = BarramentoEmMemoria()
    barramento.inscrever(LancamentoRegistrado, lambda e: vistos.append(len(lancamentos.listar())))
    RegistrarLancamento(lancamentos, contas, categorias, barramento).executar(
        "Show", 1, "Lazer", "Carteira")
    assert vistos == [1]


def test_verificar_metas_publica_somente_quando_estoura():
    metas = memoria.RepositorioMetaMemoria()
    lancamentos = memoria.RepositorioLancamentoMemoria()
    metas.salvar(Meta("Lazer", 2026, 5, 10))
    espiao = BarramentoEspiao()
    e = evento()
    lancamentos.salvar(e.lancamento)
    m.VerificarMetas(metas, lancamentos, espiao)(e)
    assert [(type(x), x.gasto) for x in espiao.eventos] == [(MetaEstourada, 20)]


def test_alerta_e_auditoria_isolados():
    mensagens = []

    class Falsa:
        enviar = staticmethod(mensagens.append)

    m.AlertarMetaEstourada(Falsa())(MetaEstourada(Meta("Lazer", 2026, 5, 10), 20))
    assert "Lazer" in mensagens[0]
    auditoria = memoria.AuditoriaMemoria()
    m.RegistrarAuditoria(auditoria)(evento())
    assert auditoria.listar()[0].startswith("LancamentoRegistrado")


def test_sem_isolamento_o_erro_sobe():
    barramento = BarramentoEmMemoria()
    barramento.inscrever(str, lambda e: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        barramento.publicar("x")


def test_falha_no_alerta_nao_desfaz_o_lancamento():
    app = montar_aplicacao(notificacao=NotificacaoQuebrada())
    app.cadastrar_conta.executar("Carteira")
    app.cadastrar_categoria.executar("Lazer", "despesa")
    app.definir_meta.executar("Lazer", 2026, 5, 1)
    app.registrar.executar("Show", 5, "Lazer", "Carteira", date(2026, 5, 3))
    assert len(app.listar.executar()) == 1
    assert any("FALHA em AlertarMetaEstourada" in t for t in app.auditoria.executar())
