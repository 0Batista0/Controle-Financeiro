# Controle Financeiro — POO2 💰

Este é um projeto de controle financeiro desenvolvido em Python para a disciplina de **Programação Orientada a Objetos 2 (POO2)**. O objetivo principal é aplicar na prática os pilares de POO (encapsulamento, associação, composição, abstração e delegação) junto a uma suíte completa de **testes automatizados com Pytest**.

Este `README.md` documenta a estrutura da aplicação, o papel de cada módulo e as decisões de projeto tomadas ao longo do desenvolvimento.

---

## 📑 Índice

- [Controle Financeiro — POO2 💰](#controle-financeiro--poo2-)
  - [📑 Índice](#-índice)
  - [Passo 1 — Preparando o Ambiente](#passo-1--preparando-o-ambiente)
  - [Passo 2 — Estrutura do Pacote `financeiro`](#passo-2--estrutura-do-pacote-financeiro)
  - [Passo 3 — Categoria](#passo-3--categoria)
    - [Decisão de Projeto \& Regras de Negócio:](#decisão-de-projeto--regras-de-negócio)
  - [Passo 4 — Conta](#passo-4--conta)
    - [Decisão de Projeto \& Regras de Negócio:](#decisão-de-projeto--regras-de-negócio-1)
  - [Passo 5 — Lançamento](#passo-5--lançamento)
    - [Decisão de Projeto \& Regras de Negócio:](#decisão-de-projeto--regras-de-negócio-2)
  - [Passo 6 — Fechamento](#passo-6--fechamento)
    - [Decisão de Projeto \& Regras de Negócio:](#decisão-de-projeto--regras-de-negócio-3)
  - [Passo 7 — Conciliação](#passo-7--conciliação)
    - [Decisão de Projeto \& Regras de Negócio:](#decisão-de-projeto--regras-de-negócio-4)
  - [Passo 8 — Extrato](#passo-8--extrato)
    - [Decisão de Projeto \& Regras de Negócio:](#decisão-de-projeto--regras-de-negócio-5)
  - [Passo 9 — Executando os Testes Automatizados](#passo-9--executando-os-testes-automatizados)
    - [Executar todos os testes:](#executar-todos-os-testes)
    - [Executar em modo detalhado (verbose):](#executar-em-modo-detalhado-verbose)
  - [Resumo do Aprendizado](#resumo-do-aprendizado)
  - [Melhorias Futuras](#melhorias-futuras)

---

## Passo 1 — Preparando o Ambiente

Antes de executar os testes ou implementar novas funcionalidades, prepare o seu ambiente virtual (`venv`) e instale as dependências.

```bash
# Criar o ambiente virtual
python3 -m venv .venv

# Ativar o ambiente virtual (Linux/macOS)
source .venv/bin/activate

# Ou no Windows (PowerShell):
# .\.venv\Scripts\Activate.ps1

# Instalar as dependências
pip install -r requirements.txt
```

> **Dependências Principais:**
>
> - `pytest`: Framework de testes unitários automatizados.

---

## Passo 2 — Estrutura do Pacote `financeiro`

O código-fonte da aplicação fica no diretório `financeiro/`, e todos os testes automatizados ficam na pasta `tests/`. Cada classe do domínio possui seu respectivo arquivo de teste espelhado.

```text
Controle-Financeiro/
├── financeiro/              # Código do domínio da aplicação
│   ├── __init__.py
│   ├── categoria.py         # Módulo de gestão de categorias
│   ├── conta.py             # Módulo de gerenciamento de saldo e conta
│   ├── lancamento.py        # Módulo de registros de lançamentos
│   ├── fechamento.py        # Módulo de fechamento e consolidação de período
│   ├── conciliacao.py       # Módulo de validação e conciliação bancária
│   └── extrato.py           # Módulo de geração de extrato por período
│
├── tests/                   # Suíte de testes unitários com Pytest
│   ├── __init__.py
│   ├── test_categoria.py
│   ├── test_conta.py
│   ├── test_lancamento.py
│   ├── test_fechamento.py
│   ├── test_conciliacao.py
│   └── test_extrato.py
│
├── .gitignore
├── requirements.txt         # Dependências do projeto (pytest)
└── README.md                # Documentação do projeto
```

---

## Passo 3 — Categoria

A classe `Categoria` representa a classificação das movimentações do sistema (ex: Alimentação, Transporte, Salário).

### Decisão de Projeto & Regras de Negócio:

- **Validação de String Vazia:** O nome da categoria não pode ser uma string vazia ou composta apenas por espaços. Se um nome inválido for passado, uma exceção `ValueError` é lançada.
- **Normalização com `strip()`:** Todo nome informado é limpo com `.strip()` para remover espaços desnecessários no início e no fim antes de ser atribuído à instância.

---

## Passo 4 — Conta

A classe `Conta` gerencia a entidade financeira, mantendo o controle sobre o saldo e as operações de depósitos e saques.

### Decisão de Projeto & Regras de Negócio:

- **Encapsulamento e Objeto Rico:** A alteração direta do saldo é desencorajada/protegida. A atualização de valores ocorre exclusivamente através de métodos específicos (ex: `depositar` ou `sacar`), garantindo que o estado interno do objeto permaneça sempre válido.
- **Validação de Invariantes:** Operações financeiras recusam valores negativos ou nulos, e saques que excedem o saldo disponível lançam exceções adequadas, mantendo a integridade dos dados.

---

## Passo 5 — Lançamento

A classe `Lancamento` representa uma movimentação financeira individual de crédito ou débito associada a uma `Categoria`.

### Decisão de Projeto & Regras de Negócio:

- **Associação com Categoria:** Em vez de armazenar apenas o nome em formato de texto (`str`), o lançamento guarda a referência para o objeto `Categoria` real. Isso permite reaproveitar regras e dados da categoria diretamente pelo lançamento.
- **Validação de Valores:** Um lançamento sempre representa um valor monetário positivo; o tipo de operação (se soma ou subtrai) é determinado pela sua regra associada no fluxo financeiro.

---

## Passo 6 — Fechamento

O `Fechamento` consolida o resultado financeiro de um intervalo de datas específico (data de início e data de fim), processando uma lista de instâncias de `Lancamento`.

### Decisão de Projeto & Regras de Negócio:

- **Filtragem por Período:** O fechamento itera sobre os lançamentos fornecidos e filtra apenas aqueles que possuem data compreendida entre a `data_inicio` e a `data_fim`.
- **Diferenciação de Saldos:** Enquanto o saldo de uma `Conta` representa o valor acumulado vivo no tempo, o saldo de um `Fechamento` é uma fotografia estática do resultado (Receitas − Despesas) dentro de uma janela de tempo delimitada.

---

## Passo 7 — Conciliação

A classe `Conciliacao` é responsável por verificar se o saldo apurado em uma `Conta` bate com o valor apurado pelo `Fechamento` de determinado período.

### Decisão de Projeto & Regras de Negócio:

- **Desacoplamento:** A conciliação atua como uma classe de serviço/validação que compara o estado da conta e do fechamento, identificando eventuais divergências financeiras.
- **Ajuste de Arredondamento:** Comparações financeiras levam em consideração a imprecisão de representação de números de ponto flutuante (`float`), prevenindo falsos negativos resultantes de dízimas ou arredondamentos.

---

## Passo 8 — Extrato

A classe `Extrato` agrega múltiplos objetos de `Fechamento` em um período maior para gerar uma visão consolidada da saúde financeira.

### Decisão de Projeto & Regras de Negócio:

- **Delegação e Agregação:** Em vez de re-processar cada lançamento individual novamente, o `Extrato` reutiliza os totais já calculados por cada `Fechamento` contido no seu intervalo.
- **Visão de Alto Nível:** Fornece relatórios sumarizados de receitas, despesas e saldo final para o período requisitado.

---

## Passo 9 — Executando os Testes Automatizados

A suíte de testes foi construída com **Pytest** para garantir a confiabilidade de todas as regras do sistema.

### Executar todos os testes:

```bash
pytest
```

### Executar em modo detalhado (verbose):

```bash
pytest -v
```

---

## Resumo do Aprendizado

| Conceito de POO / Padrão         | Aplicação Prática no Projeto                                                              |
| :------------------------------- | :---------------------------------------------------------------------------------------- |
| **Encapsulamento / Objeto Rico** | `Conta` controla o acesso e modificação do saldo interno via métodos apropriados.         |
| **Validação de Entradas**        | `Categoria` e `Conta` validam campos obrigatórios e disparam `ValueError`.                |
| **Associação**                   | `Lancamento` referencia a instância de `Categoria`.                                       |
| **Agregação & Filtragem**        | `Fechamento` agrupa e consolida uma coleção de objetos `Lancamento` por período.          |
| **Delegação**                    | `Extrato` soma totais de receitas e despesas consultando os métodos de cada `Fechamento`. |
| **Testes Unitários**             | Suíte completa em `tests/` cobrindo cenários com `pytest`.                                |

---

## Melhorias Futuras

- [ ] Implementar suporte ao módulo `decimal.Decimal` em vez de `float` para precisão financeira exata.
- [ ] Adicionar persistência de dados em banco de dados SQLite ou JSON.
- [ ] Criar uma interface CLI ou Web para interagir dinamicamente com o sistema.
