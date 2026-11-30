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

### Passo 4 — Executando o sistema

```bash
python main.py                           # cenário de demonstração (grava em financeiro.db)
python main.py                           # rode de novo: os dados continuam lá
python main.py menu                      # menu interativo
python main.py --armazenamento memoria   # sem gravar em disco
```

Para importar um extrato pelo menu (opção 8), cadastre uma conta e use `exemplos/bancox.csv` (banco `bancox`) ou `exemplos/bancoy.csv` (banco `bancoy`).

---

## Funcionalidades

- Cadastro de contas, categorias e metas de gasto por mês
- Registro, conciliação e estorno de lançamentos
- Importação de extratos (CSV, JSON, OFX) com categorização automática
- Relatórios mensais em CSV, HTML e PDF
- Alerta de meta estourada e auditoria dos eventos
- Persistência em SQLite ou em memória

As estratégias de juros, rendimento e correção monetária estão no domínio e nos testes, mas não aparecem no menu.

---

## Estrutura do Projeto

```text
Controle-Financeiro/
├── financeiro/
│   ├── dominio/          # entidades, regras, estratégias, eventos, contratos de repositório
│   ├── aplicacao/        # casos de uso, portas e manipuladores de eventos
│   ├── infraestrutura/   # memória, SQLite, leitores, importadores, exportadores, barramento
│   ├── entrada/          # menu de terminal e cenário de demonstração
│   └── composicao.py     # raiz de composição
├── tests/                # testes automatizados
├── exemplos/             # extratos para importação
├── main.py               # ponto de entrada
├── DECISOES.md           # decisões de projeto
├── requirements.txt
└── README.md
```

---

## Perguntas sobre o projeto

### 1. Por que validar no construtor (`__init__`) e usar `raise ValueError` em vez de `print()`?
Validamos no `__init__` para impedir que um objeto nasça em estado inválido. O `print()` apenas mostra uma mensagem e deixa o código continuar com dados incorretos. A exceção interrompe a execução e pode ser testada com `pytest.raises`.

### 2. Como as partes se relacionam?
O `Lancamento` recebe uma `Categoria`; o `Fechamento` recebe lançamentos; a `Conciliacao` recebe um `Fechamento`; e o `Extrato` recebe uma lista de fechamentos. Os casos de uso recebem repositórios e outros colaboradores por injeção de dependência, montados em `composicao.py`.

### 3. Como a `Conciliacao` valida o saldo?
Compara `fechamento.saldo_periodo()` com o saldo esperado, usando `round(..., 2)` para evitar diferenças de ponto flutuante. Se não bater, lança um erro com os dois valores.

### 4. Como o saldo da conta é calculado?
O saldo atual é calculado pelo caso de uso `ConsultarSaldos`: saldo inicial + receitas − despesas, ignorando estornados. Os métodos `depositar` e `sacar` de `Conta` continuam disponíveis, mas o registro de lançamentos não os utiliza, e por isso o saldo pode ficar negativo.

---

As decisões de projeto estão detalhadas em [DECISOES.md](DECISOES.md).
