from financeiro.aplicacao.portas import BarramentoEventos


class BarramentoEmMemoria(BarramentoEventos):
    """Síncrono. Sem `ao_falhar`, o erro sobe; com ele, a falha fica isolada."""

    def __init__(self, ao_falhar=None):
        self._manipuladores = {}
        self._ao_falhar = ao_falhar

    def inscrever(self, tipo, manipulador):
        self._manipuladores.setdefault(tipo, []).append(manipulador)

    def publicar(self, evento):
        for manipulador in list(self._manipuladores.get(type(evento), [])):
            try:
                manipulador(evento)
            except Exception as erro:
                if self._ao_falhar is None:
                    raise
                self._ao_falhar(evento, manipulador, erro)
