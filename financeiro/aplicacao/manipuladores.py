"""Reações a eventos. Cada uma é independente das demais."""
from financeiro.aplicacao.casos_de_uso import periodo_do_mes
from financeiro.dominio.eventos import LancamentoRegistrado, MetaEstourada


class VerificarMetas:
    def __init__(self, metas, lancamentos, barramento):
        self.metas = metas
        self.lancamentos = lancamentos
        self.barramento = barramento

    def __call__(self, evento: LancamentoRegistrado):
        for meta in self.metas.listar():
            if not meta.vale_para(evento.lancamento):
                continue
            do_mes = self.lancamentos.listar_por_periodo(*periodo_do_mes(meta.ano, meta.mes))
            if meta.estourada(do_mes):
                self.barramento.publicar(MetaEstourada(meta, meta.gasto(do_mes)))


class AlertarMetaEstourada:
    def __init__(self, notificacao):
        self.notificacao = notificacao

    def __call__(self, evento: MetaEstourada):
        m = evento.meta
        self.notificacao.enviar(
            f"Meta estourada: {m.categoria} em {m.mes:02d}/{m.ano} "
            f"(gasto {evento.gasto:.2f}, limite {m.limite:.2f}).")


class RegistrarAuditoria:
    def __init__(self, auditoria):
        self.auditoria = auditoria

    def __call__(self, evento):
        if isinstance(evento, LancamentoRegistrado):
            l = evento.lancamento
            texto = f"LancamentoRegistrado: {l.descricao} {l.valor:.2f} ({l.categoria.nome})"
        else:
            texto = f"MetaEstourada: {evento.meta.categoria} gasto {evento.gasto:.2f}"
        self.auditoria.registrar(texto)
