from main import main


def rodar(respostas, *argumentos):
    fila, saida = iter(respostas), []
    main(["menu", *argumentos], entrada=lambda _: next(fila), saida=saida.append)
    return "\n".join(str(x) for x in saida)


def test_menu_registra_e_lista():
    texto = rodar(["1", "Carteira", "1.000,50", "2", "Lazer", "despesa",
                   "4", "Show", "10", "Lazer", "Carteira", "03/05/2026", "5", "0"],
                  "--armazenamento", "memoria")
    assert "Saldo de Carteira: 990.50" in texto


def test_menu_traduz_erros():
    texto = rodar(["1", "Carteira", "abc", "99", "6", "0"], "--armazenamento", "memoria")
    assert "Erro: 'abc' não é um número." in texto
    assert "Opção inválida." in texto
    assert "Erro: Não há lançamentos." in texto


def test_cenario_duas_vezes(tmp_path):
    for _ in range(2):
        saida = []
        main(["--banco", str(tmp_path / "x.db")], saida=saida.append)
    assert any("execução anterior" in s for s in saida)
