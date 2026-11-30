# Sistema de Gestão Financeira 

Este projeto é um sistema de controle e gestão financeira desenvolvido em Python, aplicando conceitos de **Programação Orientada a Objetos (POO)** e **Testes Automatizados com Pytest**.

---

## Tecnologias Utilizadas

- **Python 3.11+**
- **Pytest** (para testes unitários)
- **Git / GitHub** (controle de versão)

---

## Como Executar o Projeto

Siga o passo a passo abaixo para configurar o ambiente e executar os testes na sua máquina.

---

### Passo 1 — Preparando o Ambiente

Antes de começar, certifique-se de ter o **Python 3.11+** e o **Git** instalados em seu computador.

#### 1. Clonar o repositório
Abra o terminal e clone este repositório:
```bash
git clone https://github.com/0Batista0/Controle-Financeiro.git
```

Em seguida, entre na pasta do projeto:
```bash
cd Controle-Financeiro
```

#### 2. Criar o Ambiente Virtual (`venv`)
Para isolar as dependências do projeto, crie um ambiente virtual:

- **Windows:**
  ```powershell
  python -m venv venv
  ```

- **Linux / macOS:**
  ```bash
  python3 -m venv venv
  ```

#### 3. Ativar o Ambiente Virtual
Ative o ambiente virtual criado:

- **Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```

- **Linux / macOS:**
  ```bash
  source venv/bin/activate
  ```

---

### Passo 2 — Instalando as Dependências

Com o ambiente virtual ativado, instale os pacotes necessários listados no arquivo `requirements.txt`:

```bash
pip install -r requirements.txt
```

---

### Passo 3 — Executando os Testes Automatizados

Para rodar a suíte de testes com o **Pytest** e verificar se todas as regras do sistema estão funcionando corretamente, execute:

```bash
pytest
```

Para visualizar os testes com detalhes de execução (modo verboso):

```bash
pytest -v
```

---

## 📂 Estrutura do Projeto

```text
Controle-Financeiro/
│
├── financeiro/              # Código principal da aplicação
│   ├── __init__.py
│   ├── categoria.py         # Módulo de gestão de categorias
│   ├── conta.py             # Módulo de saldo e movimentações
│   ├── lancamento.py        # Módulo de registros de crédito e débito
│   ├── extrato.py           # Módulo de extrato por período
│   ├── fechamento.py        # Módulo de fechamento financeiro
│   └── conciliacao.py       # Módulo de conciliação bancária
│
├── tests/                   # Suíte de testes automatizados
│   ├── __init__.py
│   ├── test_categoria.py
│   ├── test_conta.py
│   ├── test_lancamento.py
│   ├── test_extrato.py
│   ├── test_fechamento.py
│   └── test_conciliacao.py
│
├── .gitignore               # Arquivo de exclusões do Git
├── requirements.txt         # Lista de dependências
└── README.md                # Documentação do projeto
```
---

### 1. Por que validar no construtor (__init__) e usar raise ValueError em vez de print()?
Validamos no __init__ para garantir a invariante do objeto, impedindo que ele seja instanciado em um estado inválido. O print() apenas exibe uma mensagem na tela, mas permite que o código continue executando com dados corrompidos. O raise ValueError interrompe a execução com um erro explícito e permite a validação por testes automatizados (pytest.raises).

### 2. Como as classes se relacionam (Associação e Injeção de Dependência)?
As classes comunicam-se via Associação. O Lancamento recebe uma Categoria pronta; o Fechamento recebe uma lista de Lancamentos; a Conciliacao recebe um Fechamento; e o Extrato recebe uma lista de Fechamentos. Isso evita acoplamento forte entre as classes.

### 3. Como a classe Conciliacao valida o saldo?
Ela recebe um objeto Fechamento e compara o resultado de fechamento.saldo_periodo() com o saldo esperado do extrato bancário. Usa a função round(..., 2) para evitar erros de precisão decimal inerentes aos pontos flutuantes do Python. Se houver divergência, lança uma exceção ValueError.

### 4. Como é gerido o saldo da conta?
A alteração de saldo da classe Conta é encapsulada em métodos próprios (depositar e sacar). O método depositar impede valores negativos ou nulos, e o sacar valida se existe saldo suficiente antes de efetuar a operação, protegendo o atributo interno.

---

### Passo 4 — Executando o sistema

```bash
python main.py                           # cenário de demonstração (grava em financeiro.db)
python main.py                           # rode de novo: os dados continuam lá
python main.py menu                      # menu interativo
python main.py --armazenamento memoria   # sem gravar em disco
```

Para importar um extrato pelo menu, cadastre uma conta e use `exemplos/bancox.csv` (banco `bancox`) ou `exemplos/bancoy.csv` (banco `bancoy`).

## Estrutura

```
financeiro/dominio/         entidades, regras, estratégias, eventos, contratos de repositório
financeiro/aplicacao/       casos de uso, portas e handlers
financeiro/infraestrutura/  memória, SQLite, leitores, importadores, exportadores, barramento
financeiro/entrada/         menu e cenário
financeiro/composicao.py    raiz de composição
```

As decisões de projeto estão em [DECISOES.md](DECISOES.md).
