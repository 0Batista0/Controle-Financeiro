"""Exceções do domínio. Todas herdam de ValueError."""


class ErroDeDominio(ValueError):
    pass


class NaoEncontrado(ErroDeDominio):
    pass


class TransicaoInvalida(ErroDeDominio):
    pass
