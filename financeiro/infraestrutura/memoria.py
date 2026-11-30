"""Repositórios em memória. Guardam cópias, como um banco faria."""
import copy

from financeiro.aplicacao.portas import RegistroAuditoria
from financeiro.dominio.erros import NaoEncontrado
from financeiro.dominio.repositorios import (
    RepositorioCategoria, RepositorioConta, RepositorioLancamento, RepositorioMeta)


class _Memoria:
    def __init__(self):
        self._itens = {}

    def _guardar(self, chave, item):
        self._itens[chave] = copy.deepcopy(item)

    def _buscar(self, chave, nome):
        if chave not in self._itens:
            raise NaoEncontrado(f"{nome} não encontrado(a): {chave}")
        return copy.deepcopy(self._itens[chave])

    def _todos(self, ordem):
        return copy.deepcopy(sorted(self._itens.values(), key=ordem))


class RepositorioLancamentoMemoria(_Memoria, RepositorioLancamento):
    def salvar(self, lancamento):
        self._guardar(lancamento.id, lancamento)

    def salvar_todos(self, lancamentos):
        copias = {l.id: copy.deepcopy(l) for l in lancamentos}
        self._itens.update(copias)

    def obter(self, id):
        return self._buscar(id, "Lançamento")

    def listar(self):
        return self._todos(lambda l: (l.data, l.descricao, l.id))

    def listar_por_periodo(self, inicio, fim):
        return [l for l in self.listar() if inicio <= l.data <= fim]


class RepositorioContaMemoria(_Memoria, RepositorioConta):
    def salvar(self, conta):
        self._guardar(conta.nome, conta)

    def obter(self, nome):
        return self._buscar(nome, "Conta")

    def listar(self):
        return self._todos(lambda c: c.nome)


class RepositorioCategoriaMemoria(_Memoria, RepositorioCategoria):
    def salvar(self, categoria):
        self._guardar(categoria.nome, categoria)

    def obter(self, nome):
        return self._buscar(nome, "Categoria")

    def listar(self):
        return self._todos(lambda c: c.nome)


class RepositorioMetaMemoria(_Memoria, RepositorioMeta):
    def salvar(self, meta):
        self._guardar((meta.categoria, meta.ano, meta.mes), meta)

    def listar(self):
        return self._todos(lambda m: (m.ano, m.mes, m.categoria))


class AuditoriaMemoria(RegistroAuditoria):
    def __init__(self):
        self._textos = []

    def registrar(self, texto):
        self._textos.append(texto)

    def listar(self):
        return list(self._textos)
