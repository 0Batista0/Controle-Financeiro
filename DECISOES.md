# Documento de decisões

## Padrões usados e a dor que cada um resolve
| Padrão | Dor antes dele | Onde |
|---|---|---|
| Strategy | `if/elif` crescendo a cada regra de juros, rendimento ou correção | `dominio/estrategias.py` |
| Simple Factory | a escolha de leitor e importador espalhada em quem importa | `leitores.py`, `importadores.py` |
| Factory Method (com um método modelo) | o fluxo de exportação repetido em cada formato | `exportadores.py` |
| Injeção de dependências | casos de uso presos a um banco ou formato, difíceis de testar | `composicao.py` |
| Repository | regras de negócio misturadas com SQL | `dominio/repositorios.py` |
| Publicação e assinatura (barramento) | registrar um lançamento teria de conhecer metas, alertas e auditoria | `barramento.py`, `manipuladores.py` |
| Chain of Responsibility (bônus) | regras de categorização com prioridade dentro da importação | `categorizacao.py` |

## Padrões considerados e recusados
- **State:** os estados do lançamento só mudam quais transições valem, sem comportamento próprio; uma tabela basta.
- **Singleton:** a raiz de composição já cria uma instância de cada objeto, sem estado global.
- **Observer direto na entidade:** obrigaria quem publica a gerenciar assinantes; o barramento concentra isso.
- **Command:** não há fila nem desfazer genérico; estornar é uma regra do domínio.
- **Builder:** os objetos têm poucos parâmetros, e argumentos nomeados bastam.
- **Composite:** não há categorias dentro de categorias.
- **Decorator:** não há comportamento extra (log, repetição) a empilhar sobre uma operação.

## Parte 1 — Domínio
- **`Fechamento` referencia ou copia?** Referencia os lançamentos, numa tupla: a lista não muda depois, mas cada objeto continua sendo o mesmo. Não é uma "foto" imutável; como o fechamento é recalculado a cada relatório e não é gravado, isso basta. Estornados ficam de fora.
- **`Conciliacao` é classe própria**, porque conferir é outra responsabilidade que não a de somar. Ela compara o saldo do período com o esperado e confere débitos contra créditos de transferências.
- **Período vazio** é válido e soma zero. **Conciliação que não bate** levanta erro com os dois valores.
- **`Extrato` é classe própria**: consolida vários fechamentos e informa se há lançamentos pendentes.
- **Estados do lançamento:** pendente → conciliado → estornado (ou pendente → estornado). Estornado é final.

## Parte 2 — Strategy
- **Três contratos separados** (rendimento, juros, correção): os parâmetros e o resultado diferem (valor rendido, montante, valor corrigido). A poupança reutiliza o cálculo de juros compostos, sem fingir ser do mesmo tipo.
- **Rendimentos:** poupança, CDB pré-fixado e CDB pós-fixado (um índice por mês).
- **A estratégia é um objeto passado por quem calcula.** Não há entidade de aplicação financeira neste sistema, então nenhuma a guarda como atributo.
- **Extensão sem editar:** um novo índice ou regime de juros é uma nova subclasse.
- As estratégias fazem parte do domínio e têm testes, mas **não aparecem no menu**.
- As taxas e índices são informados por quem usa; o código não traz valores oficiais.

## Parte 3 — Criação de objetos
| Caso | Escolha | Motivo |
|---|---|---|
| Leitor | Simple Factory (`CriadorLeitor`) | depende só da extensão |
| Importador | Simple Factory (`CriadorImportador`) | depende só do identificador do banco |
| Exportador | Factory Method (`criar_documento`) | há um fluxo comum (cabeçalho, corpo, rodapé, salvar) e só o documento varia |

- O leitor devolve **registros crus**, não `Lancamento`: o formato do arquivo (leitor) e o leiaute do banco (importador) variam de forma independente, e o extrato não traz categoria.
- Fábricas, repositórios, barramento, regras e exportadores são **injetados**. Os casos de uso criam internamente só objetos de domínio.
- **Raiz de composição:** `financeiro/composicao.py`. Leitores, notificação e armazenamento podem ser trocados sem editar casos de uso (há teste com dublê).
- Os bancos "X" e "Y" são fictícios. O leitor OFX é simplificado.

## Parte 4 — Persistência e camadas
- **Consultas além de obter e listar:** `listar_por_periodo` (relatórios e metas). `salvar_todos` está no contrato para a importação ser atômica.
- **Consulta difícil de posicionar:** o saldo por conta. Ficou no caso de uso `ConsultarSaldos`, porque é regra de negócio e não de armazenamento.
- **SQLite:** dinheiro em centavos (`INTEGER`), data em ISO 8601, referências a conta pelo nome e a categoria pelo nome, com chave estrangeira.
- **O que não é gravado:** fechamentos, extratos, relatórios e saldo atual (todos calculados); estratégias de cálculo; regras de categorização (definidas na composição).
- **Teste que passa em memória e falha no SQLite:** nenhum na execução registrada. A memória guarda cópias justamente para se comportar como um banco. Diferença conhecida: a chave estrangeira só existe no SQLite.
- **Testes de arquitetura:** zero violações na primeira execução; a estrutura já foi escrita com a regra em vista.
- **Trocar SQLite por ORM:** mudariam `infraestrutura/sqlite.py` e `composicao.py`; domínio, aplicação e entrada não. Um ORM passaria a compensar com mais relacionamentos e migrações de esquema.
- **Contratos:** repositórios no domínio; leitores, importadores, exportador, notificação, auditoria e barramento nas portas da aplicação.

## Final — Eventos
- **Para a persistência ficar completa** seria preciso gravar as regras de categorização (para o usuário editá-las) e, se existirem no futuro, as aplicações financeiras.
- **Por que esses fatos:** o registro de um lançamento e o estouro de uma meta têm quem reaja a eles. Conciliar, estornar e cadastrar não anunciam eventos porque hoje nada reage; por isso também não aparecem na auditoria.
- `LancamentoRegistrado` e `MetaEstourada`, imutáveis (`frozen`) e no passado.
- **Carregam objetos**, não ids: os handlers rodam no mesmo processo e precisam de categoria, data e valor. O `frozen` não congela o objeto interno.
- Publicados **depois** de salvar.
- Handlers: `RegistrarAuditoria`, `VerificarMetas` e `AlertarMetaEstourada`, independentes.
- **Falha: isolar e registrar.** O lançamento é um fato; um alerta que falha não deve desfazê-lo. O erro vai para o log e para a auditoria (menu, opção 10), que o próprio usuário consulta. Não há repetição automática.
- O alerta é reenviado a cada novo gasto enquanto a meta continuar estourada.
- **Atomicidade:** um lançamento é uma única gravação (o saldo é calculado). O lote importado é uma transação. Categorias novas da importação e a auditoria são gravadas à parte: uma queda no meio pode deixar categoria sem uso ou lançamento sem registro de auditoria.
- **Com filas reais, mudariam:** um novo adaptador no lugar de `infraestrutura/barramento.py`; `composicao.py`; `dominio/eventos.py` (ids e dados serializáveis); `aplicacao/manipuladores.py` (recarregar pelo id e ser idempotente); `aplicacao/casos_de_uso.py` (montar os novos eventos); `infraestrutura/sqlite.py` (outbox, para não perder eventos). **Não mudariam:** as entidades, `entrada/`, leitores, importadores e exportadores.

## Interface
Menu de terminal e cenário fixo: não exigem dependências e demonstram o sistema. A interface precisou saber o que os casos de uso não sabem: formato de número e data digitados, e numeração para escolher um lançamento. Uma API REST ficou de fora por acrescentar dependência sem exercitar regra nova. **Se a interface fosse trocada,** mudariam `entrada/` e `main.py`; domínio e aplicação continuariam iguais, porque a interface só chama casos de uso. Uma API com requisições simultâneas ainda exigiria rever a conexão SQLite em `composicao.py`.

## Padrão bônus — Chain of Responsibility
- **Dor:** extratos importados não trazem categoria, e as regras (por descrição, por valor, padrão) têm prioridade e crescem. Sem o padrão, seria um `if/elif` dentro de `ImportarExtrato`.
- **Solução:** `dominio/categorizacao.py`; a ordem montada na composição é a prioridade. Testes em `tests/test_categorizacao.py`.
- **Alternativas rejeitadas:** `if/elif` (obriga a editar o caso de uso a cada regra); lista de funções percorrida em laço (mais simples em Python e uma opção legítima; a corrente foi escolhida por manter estado e comportamento de cada regra juntos); Composite (resolve hierarquia de categorias, que o sistema não tem).
- **Custos:** mais classes, ordem implícita na montagem e depuração percorrendo a corrente.
- **Fontes:** Gamma, Helm, Johnson e Vlissides, *Design Patterns* (1994), "Chain of Responsibility"; material da disciplina, capítulo 23: https://eduardo-da-silva.github.io/poo2/modulo6/capitulo23/

## Limitações e o que faria diferente
- Não há entidades `Investimento`, `Carteira` ou `Orçamento` (exemplos de composição e associação do capítulo 3); o orçamento por categoria é representado por `Meta`, que referencia a categoria pelo nome.
- Usar `Decimal` no lugar de `float` para dinheiro.
- Importar o mesmo arquivo duas vezes duplica os lançamentos; falta um identificador de origem.
- Despesas podem deixar o saldo negativo (`Conta.sacar` não é usado no registro).
- Nomes de conta e categoria funcionam como chave; renomear exigiria ids.
- Transferência entre contas não tem caso de uso nem opção no menu.
