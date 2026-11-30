import calendar
from datetime import date

from financeiro.aplicacao.portas import Relatorio
from financeiro.dominio.categoria import Categoria
from financeiro.dominio.conta import Conta
from financeiro.dominio.erros import ErroDeDominio, NaoEncontrado
from financeiro.dominio.eventos import LancamentoRegistrado
from financeiro.dominio.extrato import Extrato
from financeiro.dominio.fechamento import Fechamento
from financeiro.dominio.lancamento import Lancamento, Status
from financeiro.dominio.meta import Meta


def periodo_do_mes(ano: int, mes: int):
    if not 1 <= mes <= 12:
        raise ErroDeDominio("Mês inválido.")
    return date(ano, mes, 1), date(ano, mes, calendar.monthrange(ano, mes)[1])


class CadastrarConta:
    def __init__(self, contas):
        self.contas = contas

    def executar(self, nome: str, saldo_inicial: float = 0.0) -> Conta:
        conta = Conta(nome, saldo_inicial)
        try:
            self.contas.obter(conta.nome)
        except NaoEncontrado:
            self.contas.salvar(conta)
            return conta
        raise ErroDeDominio(f"A conta '{conta.nome}' já existe.")


class CadastrarCategoria:
    def __init__(self, categorias):
        self.categorias = categorias

    def executar(self, nome: str, tipo: str) -> Categoria:
        categoria = Categoria(nome, tipo)
        try:
            existente = self.categorias.obter(categoria.nome)
        except NaoEncontrado:
            self.categorias.salvar(categoria)
            return categoria
        if existente.tipo != categoria.tipo:
            raise ErroDeDominio(f"A categoria '{existente.nome}' já existe como {existente.tipo}.")
        return existente


class DefinirMeta:
    def __init__(self, metas, categorias):
        self.metas = metas
        self.categorias = categorias

    def executar(self, categoria: str, ano: int, mes: int, limite: float) -> Meta:
        if self.categorias.obter(categoria).tipo != "despesa":
            raise ErroDeDominio("Metas valem apenas para categorias de despesa.")
        meta = Meta(categoria, ano, mes, limite)
        self.metas.salvar(meta)
        return meta


class RegistrarLancamento:
    def __init__(self, lancamentos, contas, categorias, barramento):
        self.lancamentos = lancamentos
        self.contas = contas
        self.categorias = categorias
        self.barramento = barramento

    def executar(self, descricao, valor, categoria: str, conta: str, data: date = None) -> Lancamento:
        self.contas.obter(conta)
        lancamento = Lancamento(descricao, valor, self.categorias.obter(categoria), data, conta)
        self.lancamentos.salvar(lancamento)
        # O evento só é publicado depois de o estado estar salvo.
        self.barramento.publicar(LancamentoRegistrado(lancamento))
        return lancamento


class ConciliarLancamento:
    def __init__(self, lancamentos):
        self.lancamentos = lancamentos

    def executar(self, id: str) -> Lancamento:
        lancamento = self.lancamentos.obter(id)
        lancamento.conciliar()
        self.lancamentos.salvar(lancamento)
        return lancamento


class EstornarLancamento:
    def __init__(self, lancamentos):
        self.lancamentos = lancamentos

    def executar(self, id: str) -> Lancamento:
        lancamento = self.lancamentos.obter(id)
        lancamento.estornar()
        self.lancamentos.salvar(lancamento)
        return lancamento


class ListarLancamentos:
    def __init__(self, lancamentos):
        self.lancamentos = lancamentos

    def executar(self) -> list[Lancamento]:
        return self.lancamentos.listar()


class ConsultarSaldos:
    """Saldo atual = saldo inicial + receitas - despesas (calculado, não gravado)."""

    def __init__(self, contas, lancamentos):
        self.contas = contas
        self.lancamentos = lancamentos

    def executar(self) -> dict:
        saldos = {c.nome: c.saldo for c in self.contas.listar()}
        for l in self.lancamentos.listar():
            if l.status != Status.ESTORNADO:
                sinal = 1 if l.categoria.tipo == "receita" else -1
                saldos[l.conta] = round(saldos[l.conta] + sinal * l.valor, 2)
        return saldos


class ImportarExtrato:
    def __init__(self, lancamentos, contas, categorias, barramento,
                 leitores, importadores, regras):
        self.lancamentos = lancamentos
        self.contas = contas
        self.categorias = categorias
        self.barramento = barramento
        self.leitores = leitores
        self.importadores = importadores
        self.regras = regras

    def executar(self, caminho, banco: str, conta: str) -> list[Lancamento]:
        self.contas.obter(conta)
        registros = self.leitores.criar(caminho).ler(caminho)
        movimentos = self.importadores.criar(banco).interpretar(registros)

        # Valida tudo antes de gravar qualquer coisa.
        novos, categorias_novas = [], {}
        for m in movimentos:
            categoria = self.regras.categorizar(m.descricao, m.valor, m.tipo)
            try:
                existente = self.categorias.obter(categoria.nome)
            except NaoEncontrado:
                existente = categorias_novas.setdefault(categoria.nome, categoria)
            if existente.tipo != m.tipo:
                raise ErroDeDominio(f"Categoria '{existente.nome}' não aceita {m.tipo}.")
            novos.append(Lancamento(m.descricao, m.valor, existente, m.data, conta))

        for categoria in categorias_novas.values():
            self.categorias.salvar(categoria)
        self.lancamentos.salvar_todos(novos)
        for lancamento in novos:
            self.barramento.publicar(LancamentoRegistrado(lancamento))
        return novos


class GerarRelatorioMensal:
    def __init__(self, lancamentos):
        self.lancamentos = lancamentos

    def extrato(self, ano: int, mes: int) -> Extrato:
        inicio, fim = periodo_do_mes(ano, mes)
        do_periodo = self.lancamentos.listar_por_periodo(inicio, fim)
        return Extrato([Fechamento(inicio, fim, do_periodo)])

    def executar(self, ano: int, mes: int) -> Relatorio:
        extrato = self.extrato(ano, mes)
        linhas = tuple(
            (l.data.isoformat(), l.descricao, l.categoria.nome, l.categoria.tipo,
             f"{l.valor:.2f}", l.status.value)
            for f in extrato.fechamentos for l in f.lancamentos)
        resumo = (f"Lançamentos: {extrato.total_lancamentos()} | "
                  f"Receitas: {extrato.total_receitas_acumuladas():.2f} | "
                  f"Despesas: {extrato.total_despesas_acumuladas():.2f} | "
                  f"Saldo: {extrato.resultado_consolidado():.2f} | "
                  f"Conciliação pendente: {'sim' if extrato.tem_conciliacao_pendente() else 'não'}")
        return Relatorio(f"Relatório {mes:02d}/{ano}",
                         ("data", "descrição", "categoria", "tipo", "valor", "status"),
                         linhas, resumo)


class ExportarRelatorio:
    def __init__(self, gerar: GerarRelatorioMensal, exportadores: dict):
        self.gerar = gerar
        self.exportadores = exportadores

    def executar(self, ano: int, mes: int, formato: str, destino) -> None:
        exportador = self.exportadores.get(formato.lower())
        if exportador is None:
            raise ErroDeDominio(f"Formato de relatório desconhecido: {formato}.")
        exportador.exportar(self.gerar.executar(ano, mes), destino)


class ConsultarAuditoria:
    def __init__(self, auditoria):
        self.auditoria = auditoria

    def executar(self) -> list[str]:
        return self.auditoria.listar()
