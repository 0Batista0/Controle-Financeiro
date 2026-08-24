# Sistema de Gestão Financeira 💰

Este projeto é um sistema de controle e gestão financeira desenvolvido em Python, aplicando conceitos de **Programação Orientada a Objetos (POO)** e **Testes Automatizados com Pytest**.

---

## 🛠️ Tecnologias Utilizadas

- **Python 3.11+**
- **Pytest** (para testes unitários)
- **Git / GitHub** (controle de versão)

---

## 🚀 Como Executar o Projeto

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