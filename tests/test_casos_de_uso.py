from datetime import date
from pathlib import Path

import pytest

from financeiro.aplicacao.casos_de_uso import ImportarExtrato
from financeiro.aplicacao.portas import CriadorLeitores, Leitor
from financeiro.dominio.erros import ErroDeDominio, NaoEncontrado
from financeiro.infraestrutura import memoria
from financeiro.infraestrutura.barramento import BarramentoEmMemoria
from financeiro.infraestrutura.importadores import CriadorImportador
from financeiro.composicao import regras_padrao

EXEMPLOS = Path(__file__).resolve().parent.parent / "exemplos"


def registrar(app, valor=30):
    return app.registrar.executar("Show", valor, "Lazer", "Carteira", date(2026, 5, 3))


def test_registrar_conciliar_estornar(app):
    l = registrar(app)
    assert app.saldos.executar() == {"Carteira": 70.0}
    app.conciliar.executar(l.id)
    app.estornar.executar(l.id)
    assert app.saldos.executar() == {"Carteira": 100.0}


def test_registrar_com_categoria_ou_conta_inexistente(app):
    with pytest.raises(NaoEncontrado):
        app.registrar.executar("x", 1, "Nada", "Carteira")
    with pytest.raises(NaoEncontrado):
        app.registrar.executar("x", 1, "Lazer", "Nada")
    assert app.listar.executar() == []


def test_cadastros_duplicados_e_meta_invalida(app):
    with pytest.raises(ErroDeDominio):
        app.cadastrar_conta.executar("Carteira")
    with pytest.raises(ErroDeDominio):
        app.cadastrar_categoria.executar("Lazer", "receita")
    app.cadastrar_categoria.executar("Salário", "receita")
    with pytest.raises(ErroDeDominio):
        app.definir_meta.executar("Salário", 2026, 5, 10)


def test_meta_estourada_gera_alerta_e_auditoria(app, alertas):
    app.definir_meta.executar("Lazer", 2026, 5, 50)
    registrar(app)
    assert alertas == []
    registrar(app)
    assert "Meta estourada" in alertas[0]
    assert any(t.startswith("MetaEstourada") for t in app.auditoria.executar())


def test_importar_e_exportar(app, tmp_path):
    novos = app.importar.executar(EXEMPLOS / "bancoy.csv", "bancoy", "Carteira")
    assert [l.categoria.nome for l in novos] == ["Alimentação", "Grandes despesas"]
    app.exportar.executar(2026, 11, "pdf", tmp_path / "r.pdf")
    assert (tmp_path / "r.pdf").exists()
    with pytest.raises(ErroDeDominio):
        app.exportar.executar(2026, 11, "doc", tmp_path / "r.doc")


def test_importacao_invalida_nao_grava_nada(app, tmp_path):
    arquivo = tmp_path / "ruim.csv"
    arquivo.write_text("data,descricao,valor\n2026-01-01,ok,-1\n2026-01-02,zero,0\n")
    with pytest.raises(ValueError):
        app.importar.executar(arquivo, "bancox", "Carteira")
    assert app.listar.executar() == []


def test_leitor_pode_ser_trocado_por_duble():
    class LeitorFalso(Leitor):
        def ler(self, caminho):
            return [{"data": "2026-01-01", "descricao": "uber", "valor": "-5"}]

    class CriadorFalso(CriadorLeitores):
        def criar(self, caminho):
            return LeitorFalso()

    contas = memoria.RepositorioContaMemoria()
    contas._guardar("C", object())
    caso = ImportarExtrato(
        memoria.RepositorioLancamentoMemoria(), contas, memoria.RepositorioCategoriaMemoria(),
        BarramentoEmMemoria(), CriadorFalso(), CriadorImportador(), regras_padrao())
    assert caso.executar("sem-arquivo", "bancox", "C")[0].categoria.nome == "Transporte"
