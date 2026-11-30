"""Cenário com dados fixos. Rodar duas vezes com SQLite demonstra a persistência."""
from datetime import date


def executar(app, saida=print):
    if app.listar.executar():
        saida("Dados de uma execução anterior encontrados; nada foi duplicado.")
    else:
        app.cadastrar_conta.executar("Carteira", 500)
        app.cadastrar_categoria.executar("Salário", "receita")
        app.cadastrar_categoria.executar("Alimentação", "despesa")
        app.definir_meta.executar("Alimentação", 2026, 11, 400)
        for descricao, valor, categoria, dia in [
                ("Salário de novembro", 3000, "Salário", 5),
                ("Mercado", 320, "Alimentação", 8),
                ("Restaurante", 150, "Alimentação", 20)]:
            app.registrar.executar(descricao, valor, categoria, "Carteira", date(2026, 11, dia))
            saida(f"Registrado: {descricao} {valor:.2f}")

    saida("\nLançamentos:")
    for l in app.listar.executar():
        saida(f"  {l.data} {l.descricao:<22} {l.valor:>9.2f} {l.categoria.tipo}")
    saida(app.relatorio.executar(2026, 11).resumo)
    for conta, saldo in app.saldos.executar().items():
        saida(f"Saldo de {conta}: {saldo:.2f}")
    saida("\nAuditoria:")
    for texto in app.auditoria.executar():
        saida(f"  {texto}")
