"""Raiz de composição: o único módulo que conhece todas as camadas."""
import logging
from types import SimpleNamespace

from financeiro.aplicacao import casos_de_uso as uc
from financeiro.aplicacao import manipuladores as reacoes
from financeiro.dominio.categoria import Categoria
from financeiro.dominio.categorizacao import RegraPorDescricao, RegraPorValor
from financeiro.dominio.eventos import LancamentoRegistrado, MetaEstourada
from financeiro.infraestrutura import memoria, sqlite
from financeiro.infraestrutura.barramento import BarramentoEmMemoria
from financeiro.infraestrutura.exportadores import ExportadorCSV, ExportadorHTML, ExportadorPDF
from financeiro.infraestrutura.importadores import CriadorImportador
from financeiro.infraestrutura.leitores import CriadorLeitor
from financeiro.infraestrutura.notificacao import NotificacaoConsole


def regras_padrao():
    alimentacao = Categoria("Alimentação", "despesa")
    return RegraPorDescricao(
        "mercado", alimentacao, RegraPorDescricao(
            "restaurante", alimentacao, RegraPorDescricao(
                "uber", Categoria("Transporte", "despesa"), RegraPorDescricao(
                    "salario", Categoria("Salário", "receita"), RegraPorValor(
                        1000, Categoria("Grandes despesas", "despesa"))))))


def montar_aplicacao(armazenamento="memoria", banco="financeiro.db",
                     saida=print, notificacao=None):
    if armazenamento == "memoria":
        lancamentos = memoria.RepositorioLancamentoMemoria()
        contas = memoria.RepositorioContaMemoria()
        categorias = memoria.RepositorioCategoriaMemoria()
        metas = memoria.RepositorioMetaMemoria()
        auditoria = memoria.AuditoriaMemoria()
        fechar = lambda: None
    elif armazenamento == "sqlite":
        conexao = sqlite.conectar(banco)
        lancamentos = sqlite.RepositorioLancamentoSQLite(conexao)
        contas = sqlite.RepositorioContaSQLite(conexao)
        categorias = sqlite.RepositorioCategoriaSQLite(conexao)
        metas = sqlite.RepositorioMetaSQLite(conexao)
        auditoria = sqlite.AuditoriaSQLite(conexao)
        fechar = conexao.close
    else:
        raise ValueError(f"Armazenamento desconhecido: {armazenamento}")

    # Postura de falha: isolar e registrar. O lançamento já está salvo.
    def ao_falhar(evento, manipulador, erro):
        texto = (f"FALHA em {type(manipulador).__name__} ao tratar "
                 f"{type(evento).__name__}: {erro}")
        logging.getLogger("financeiro").warning(texto)
        auditoria.registrar(texto)

    barramento = BarramentoEmMemoria(ao_falhar)
    auditar = reacoes.RegistrarAuditoria(auditoria)
    barramento.inscrever(LancamentoRegistrado, auditar)
    barramento.inscrever(LancamentoRegistrado,
                         reacoes.VerificarMetas(metas, lancamentos, barramento))
    barramento.inscrever(MetaEstourada, auditar)
    barramento.inscrever(MetaEstourada, reacoes.AlertarMetaEstourada(
        notificacao or NotificacaoConsole(saida)))

    gerar = uc.GerarRelatorioMensal(lancamentos)
    return SimpleNamespace(
        cadastrar_conta=uc.CadastrarConta(contas),
        cadastrar_categoria=uc.CadastrarCategoria(categorias),
        definir_meta=uc.DefinirMeta(metas, categorias),
        registrar=uc.RegistrarLancamento(lancamentos, contas, categorias, barramento),
        conciliar=uc.ConciliarLancamento(lancamentos),
        estornar=uc.EstornarLancamento(lancamentos),
        listar=uc.ListarLancamentos(lancamentos),
        saldos=uc.ConsultarSaldos(contas, lancamentos),
        importar=uc.ImportarExtrato(lancamentos, contas, categorias, barramento,
                                    CriadorLeitor(), CriadorImportador(), regras_padrao()),
        relatorio=gerar,
        exportar=uc.ExportarRelatorio(gerar, {
            "csv": ExportadorCSV(), "html": ExportadorHTML(), "pdf": ExportadorPDF()}),
        auditoria=uc.ConsultarAuditoria(auditoria),
        fechar=fechar,
    )
