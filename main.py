"""Ponto de partida único.

    python main.py                          # cenário, SQLite
    python main.py menu                     # menu interativo
    python main.py --armazenamento memoria  # sem gravar em disco
"""
import argparse

from financeiro.composicao import montar_aplicacao
from financeiro.entrada import cenario, menu


def main(argumentos=None, entrada=input, saida=print):
    analisador = argparse.ArgumentParser(description="Controle financeiro pessoal")
    analisador.add_argument("modo", nargs="?", default="cenario", choices=["cenario", "menu"])
    analisador.add_argument("--armazenamento", default="sqlite", choices=["sqlite", "memoria"])
    analisador.add_argument("--banco", default="financeiro.db")
    opcoes = analisador.parse_args(argumentos)

    app = montar_aplicacao(opcoes.armazenamento, opcoes.banco, saida)
    try:
        if opcoes.modo == "menu":
            menu.executar(app, entrada, saida)
        else:
            cenario.executar(app, saida)
    finally:
        app.fechar()


if __name__ == "__main__":
    main()
