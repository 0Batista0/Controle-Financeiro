from financeiro.aplicacao.portas import Notificacao


class NotificacaoConsole(Notificacao):
    def __init__(self, saida=print):
        self.saida = saida

    def enviar(self, mensagem):
        self.saida(f"[ALERTA] {mensagem}")
