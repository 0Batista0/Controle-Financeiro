"""Contratos de persistência. `salvar` insere ou atualiza."""
from abc import ABC, abstractmethod

from financeiro.dominio.categoria import Categoria
from financeiro.dominio.conta import Conta
from financeiro.dominio.lancamento import Lancamento
from financeiro.dominio.meta import Meta


class RepositorioLancamento(ABC):
    @abstractmethod
    def salvar(self, lancamento: Lancamento) -> None: ...

    @abstractmethod
    def salvar_todos(self, lancamentos: list[Lancamento]) -> None:
        """Atômico: grava todos ou nenhum."""

    @abstractmethod
    def obter(self, id: str) -> Lancamento:
        """Levanta NaoEncontrado."""

    @abstractmethod
    def listar(self) -> list[Lancamento]:
        """Ordenados por data e, no mesmo dia, por descrição e id."""

    @abstractmethod
    def listar_por_periodo(self, inicio, fim) -> list[Lancamento]: ...


class RepositorioConta(ABC):
    @abstractmethod
    def salvar(self, conta: Conta) -> None: ...

    @abstractmethod
    def obter(self, nome: str) -> Conta: ...

    @abstractmethod
    def listar(self) -> list[Conta]: ...


class RepositorioCategoria(ABC):
    @abstractmethod
    def salvar(self, categoria: Categoria) -> None: ...

    @abstractmethod
    def obter(self, nome: str) -> Categoria: ...

    @abstractmethod
    def listar(self) -> list[Categoria]: ...


class RepositorioMeta(ABC):
    @abstractmethod
    def salvar(self, meta: Meta) -> None: ...

    @abstractmethod
    def listar(self) -> list[Meta]: ...
