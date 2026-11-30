"""Fatos que já aconteceram."""
from dataclasses import dataclass

from financeiro.dominio.lancamento import Lancamento
from financeiro.dominio.meta import Meta


@dataclass(frozen=True)
class LancamentoRegistrado:
    lancamento: Lancamento


@dataclass(frozen=True)
class MetaEstourada:
    meta: Meta
    gasto: float
