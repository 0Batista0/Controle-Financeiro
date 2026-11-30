"""Contratos que a aplicação exige do mundo externo."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Movimento:
    """Linha de extrato já interpretada, ainda sem categoria."""
    data: date
    descricao: str
    valor: float  # sempre positivo
    tipo: str     # "receita" ou "despesa"


@dataclass(frozen=True)
class Relatorio:
    titulo: str
    colunas: tuple
    linhas: tuple
    resumo: str


class Leitor(ABC):
    @abstractmethod
    def ler(self, caminho) -> list[dict]:
        """Lê um formato de arquivo e devolve os registros crus."""


class CriadorLeitores(ABC):
    @abstractmethod
    def criar(self, caminho) -> Leitor: ...


class Importador(ABC):
    @abstractmethod
    def interpretar(self, registros: list[dict]) -> list[Movimento]:
        """Traduz as colunas de um banco."""


class CriadorImportadores(ABC):
    @abstractmethod
    def criar(self, banco: str) -> Importador: ...


class Exportador(ABC):
    @abstractmethod
    def exportar(self, relatorio: Relatorio, destino) -> None: ...


class Notificacao(ABC):
    @abstractmethod
    def enviar(self, mensagem: str) -> None: ...


class RegistroAuditoria(ABC):
    @abstractmethod
    def registrar(self, texto: str) -> None: ...

    @abstractmethod
    def listar(self) -> list[str]: ...


class BarramentoEventos(ABC):
    @abstractmethod
    def inscrever(self, tipo: type, manipulador) -> None: ...

    @abstractmethod
    def publicar(self, evento) -> None: ...
