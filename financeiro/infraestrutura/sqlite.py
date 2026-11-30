"""Repositórios SQLite. Dinheiro é gravado em centavos (INTEGER); data em ISO 8601."""
import sqlite3
from datetime import date

from financeiro.aplicacao.portas import RegistroAuditoria
from financeiro.dominio.categoria import Categoria
from financeiro.dominio.conta import Conta
from financeiro.dominio.erros import NaoEncontrado
from financeiro.dominio.lancamento import Lancamento, Status
from financeiro.dominio.meta import Meta
from financeiro.dominio.repositorios import (
    RepositorioCategoria, RepositorioConta, RepositorioLancamento, RepositorioMeta)

ESQUEMA = """
CREATE TABLE IF NOT EXISTS conta (nome TEXT PRIMARY KEY, saldo_inicial INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS categoria (nome TEXT PRIMARY KEY, tipo TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS lancamento (
    id TEXT PRIMARY KEY, descricao TEXT NOT NULL, valor INTEGER NOT NULL,
    data TEXT NOT NULL, status TEXT NOT NULL,
    categoria TEXT NOT NULL REFERENCES categoria(nome),
    conta TEXT NOT NULL REFERENCES conta(nome));
CREATE TABLE IF NOT EXISTS meta (
    categoria TEXT NOT NULL REFERENCES categoria(nome), ano INTEGER, mes INTEGER,
    limite INTEGER NOT NULL, PRIMARY KEY (categoria, ano, mes));
CREATE TABLE IF NOT EXISTS auditoria (id INTEGER PRIMARY KEY, texto TEXT NOT NULL);
"""


def conectar(caminho) -> sqlite3.Connection:
    conexao = sqlite3.connect(caminho)
    conexao.execute("PRAGMA foreign_keys = ON")
    conexao.executescript(ESQUEMA)
    return conexao


def _centavos(valor):
    return round(valor * 100)


class _SQLite:
    def __init__(self, conexao):
        self.conexao = conexao

    def _gravar(self, sql, valores):
        with self.conexao:
            self.conexao.execute(sql, valores)

    def _um(self, sql, chave, nome):
        linha = self.conexao.execute(sql, (chave,)).fetchone()
        if linha is None:
            raise NaoEncontrado(f"{nome} não encontrado(a): {chave}")
        return linha


class RepositorioLancamentoSQLite(_SQLite, RepositorioLancamento):
    _INSERIR = """INSERT INTO lancamento VALUES (?,?,?,?,?,?,?)
        ON CONFLICT(id) DO UPDATE SET descricao=excluded.descricao, valor=excluded.valor,
        data=excluded.data, status=excluded.status, categoria=excluded.categoria,
        conta=excluded.conta"""
    _SELECIONAR = """SELECT l.id, l.descricao, l.valor, l.data, l.status,
        c.nome, c.tipo, l.conta FROM lancamento l JOIN categoria c ON c.nome = l.categoria"""
    _ORDEM = " ORDER BY l.data, l.descricao, l.id"

    @staticmethod
    def _valores(l):
        return (l.id, l.descricao, _centavos(l.valor), l.data.isoformat(),
                l.status.value, l.categoria.nome, l.conta)

    @staticmethod
    def _montar(linha):
        id, descricao, valor, dia, status, categoria, tipo, conta = linha
        return Lancamento(descricao, valor / 100, Categoria(categoria, tipo),
                          date.fromisoformat(dia), conta, id, Status(status))

    def salvar(self, lancamento):
        self._gravar(self._INSERIR, self._valores(lancamento))

    def salvar_todos(self, lancamentos):
        with self.conexao:  # uma única transação
            self.conexao.executemany(self._INSERIR, [self._valores(l) for l in lancamentos])

    def obter(self, id):
        return self._montar(self._um(self._SELECIONAR + " WHERE l.id = ?", id, "Lançamento"))

    def listar(self):
        return [self._montar(x) for x in self.conexao.execute(self._SELECIONAR + self._ORDEM)]

    def listar_por_periodo(self, inicio, fim):
        sql = self._SELECIONAR + " WHERE l.data BETWEEN ? AND ?" + self._ORDEM
        return [self._montar(x) for x in
                self.conexao.execute(sql, (inicio.isoformat(), fim.isoformat()))]


class RepositorioContaSQLite(_SQLite, RepositorioConta):
    def salvar(self, conta):
        self._gravar("INSERT INTO conta VALUES (?,?) ON CONFLICT(nome) "
                     "DO UPDATE SET saldo_inicial=excluded.saldo_inicial",
                     (conta.nome, _centavos(conta.saldo)))

    def obter(self, nome):
        n, saldo = self._um("SELECT * FROM conta WHERE nome = ?", nome, "Conta")
        return Conta(n, saldo / 100)

    def listar(self):
        return [Conta(n, s / 100) for n, s in
                self.conexao.execute("SELECT * FROM conta ORDER BY nome")]


class RepositorioCategoriaSQLite(_SQLite, RepositorioCategoria):
    def salvar(self, categoria):
        self._gravar("INSERT INTO categoria VALUES (?,?) ON CONFLICT(nome) "
                     "DO UPDATE SET tipo=excluded.tipo", (categoria.nome, categoria.tipo))

    def obter(self, nome):
        return Categoria(*self._um("SELECT * FROM categoria WHERE nome = ?", nome, "Categoria"))

    def listar(self):
        return [Categoria(*x) for x in
                self.conexao.execute("SELECT * FROM categoria ORDER BY nome")]


class RepositorioMetaSQLite(_SQLite, RepositorioMeta):
    def salvar(self, meta):
        self._gravar("INSERT INTO meta VALUES (?,?,?,?) ON CONFLICT(categoria, ano, mes) "
                     "DO UPDATE SET limite=excluded.limite",
                     (meta.categoria, meta.ano, meta.mes, _centavos(meta.limite)))

    def listar(self):
        sql = "SELECT categoria, ano, mes, limite FROM meta ORDER BY ano, mes, categoria"
        return [Meta(c, a, m, v / 100) for c, a, m, v in self.conexao.execute(sql)]


class AuditoriaSQLite(_SQLite, RegistroAuditoria):
    def registrar(self, texto):
        self._gravar("INSERT INTO auditoria (texto) VALUES (?)", (texto,))

    def listar(self):
        return [t for (t,) in self.conexao.execute("SELECT texto FROM auditoria ORDER BY id")]
