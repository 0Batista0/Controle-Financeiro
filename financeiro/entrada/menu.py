"""Menu de terminal. Só traduz texto em chamadas de casos de uso."""
from datetime import date, datetime

OPCOES = """
1) Cadastrar conta        6) Conciliar lançamento
2) Cadastrar categoria    7) Estornar lançamento
3) Definir meta           8) Importar extrato
4) Registrar lançamento   9) Exportar relatório
5) Listar e ver saldos   10) Ver auditoria
0) Sair"""


def executar(app, entrada=input, saida=print):
    def numero(pergunta):
        texto = entrada(pergunta).strip()
        if "," in texto:
            texto = texto.replace(".", "").replace(",", ".")
        try:
            return float(texto)
        except ValueError:
            raise ValueError(f"'{texto}' não é um número.") from None

    def inteiro(pergunta):
        texto = entrada(pergunta).strip()
        if not texto.isdigit():
            raise ValueError(f"'{texto}' não é um número inteiro.")
        return int(texto)

    def data(pergunta):
        texto = entrada(pergunta).strip()
        if not texto:
            return date.today()
        try:
            return datetime.strptime(texto, "%d/%m/%Y").date()
        except ValueError:
            raise ValueError("Use a data no formato DD/MM/AAAA.") from None

    def escolher_lancamento():
        itens = app.listar.executar()
        for i, l in enumerate(itens, start=1):
            saida(f"{i}) {l.data} {l.descricao} {l.valor:.2f} [{l.status.value}]")
        if not itens:
            raise ValueError("Não há lançamentos.")
        posicao = inteiro("Número: ")
        if not 1 <= posicao <= len(itens):
            raise ValueError("Número fora da lista.")
        return itens[posicao - 1].id

    def listar():
        for l in app.listar.executar():
            saida(f"{l.data} {l.descricao} {l.valor:.2f} "
                  f"{l.categoria.nome} {l.conta} [{l.status.value}]")
        for conta, saldo in app.saldos.executar().items():
            saida(f"Saldo de {conta}: {saldo:.2f}")

    def exportar():
        ano, mes = inteiro("Ano: "), inteiro("Mês: ")
        formato = entrada("Formato (csv, html, pdf): ").strip().lower()
        destino = f"relatorios/relatorio-{ano}-{mes:02d}.{formato}"
        app.exportar.executar(ano, mes, formato, destino)
        saida(f"Gerado: {destino}")

    def importar():
        arquivo = entrada("Arquivo: ").strip()
        banco = entrada("Banco (bancox, bancoy, ofx): ")
        novos = app.importar.executar(arquivo, banco, entrada("Conta: ").strip())
        saida(f"Importados: {len(novos)}")

    acoes = {
        "1": lambda: app.cadastrar_conta.executar(entrada("Nome: "), numero("Saldo inicial: ")),
        "2": lambda: app.cadastrar_categoria.executar(
            entrada("Nome: "), entrada("Tipo (receita/despesa): ")),
        "3": lambda: app.definir_meta.executar(
            entrada("Categoria: "), inteiro("Ano: "), inteiro("Mês: "), numero("Limite: ")),
        "4": lambda: app.registrar.executar(
            entrada("Descrição: "), numero("Valor: "), entrada("Categoria: "),
            entrada("Conta: "), data("Data (DD/MM/AAAA, vazio = hoje): ")),
        "5": listar,
        "6": lambda: app.conciliar.executar(escolher_lancamento()),
        "7": lambda: app.estornar.executar(escolher_lancamento()),
        "8": importar,
        "9": exportar,
        "10": lambda: [saida(t) for t in app.auditoria.executar()],
    }

    while True:
        saida(OPCOES)
        try:
            opcao = entrada("Opção: ").strip()
            if opcao == "0":
                return
            if opcao not in acoes:
                saida("Opção inválida.")
                continue
            acoes[opcao]()
            saida("OK.")
        except (ValueError, OSError) as erro:
            saida(f"Erro: {erro}")
        except (EOFError, KeyboardInterrupt):
            return
