import sqlite3
from datetime import date

import pytest

from financeiro.composicao import montar_aplicacao
from financeiro.dominio.categoria import Categoria
from financeiro.dominio.lancamento import Lancamento
from financeiro.infraestrutura import sqlite


def test_dados_sobrevivem_ao_reinicio(tmp_path):
    banco = tmp_path / "real.db"
    primeiro = montar_aplicacao("sqlite", banco)
    primeiro.cadastrar_conta.executar("Carteira", 10)
    primeiro.cadastrar_categoria.executar("Lazer", "despesa")
    primeiro.registrar.executar("Cinema", 4, "Lazer", "Carteira", date(2026, 5, 1))
    primeiro.fechar()

    segundo = montar_aplicacao("sqlite", banco)
    assert [l.descricao for l in segundo.listar.executar()] == ["Cinema"]
    assert segundo.saldos.executar() == {"Carteira": 6.0}
    segundo.fechar()


def test_lote_e_atomico(tmp_path):
    conexao = sqlite.conectar(tmp_path / "a.db")
    categoria = Categoria("Lazer", "despesa")
    sqlite.RepositorioCategoriaSQLite(conexao).salvar(categoria)
    conexao.execute("INSERT INTO conta VALUES ('Carteira', 0)")
    conexao.commit()
    repo = sqlite.RepositorioLancamentoSQLite(conexao)
    bom = Lancamento("ok", 1, categoria)
    ruim = Lancamento("conta inexistente", 1, categoria, conta="Fantasma")
    with pytest.raises(sqlite3.IntegrityError):
        repo.salvar_todos([bom, ruim])
    assert repo.listar() == []
    conexao.close()
