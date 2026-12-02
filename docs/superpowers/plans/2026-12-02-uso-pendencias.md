# Revisão do uso: pendências, novidades e "o que mudou" — plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** a nota de pendências ganha o estado "fazendo" e passa a receber as perguntas do Butler que ninguém respondeu, a `novidades` aceita acréscimo pedido pelo dono, e "o que fiz hoje?" tem um comando pronto.

**Architecture:** duas mudanças no `butler.py`, com teste: `pedidos --desde` (um filtro de data no `git log` que já existe) e o `fim`, que carimba cada pergunta com a data em que entrou e grava como linha da nota de pendências a que passou do prazo, num ponto de tipo próprio. O resto é texto de três skills (`pendencias`, `novidades`, `consultar`). Nenhuma skill nova, nenhuma seção nova na nota de regras.

**Tech Stack:** Python 3 da biblioteca padrão, git pelo `lib/historico.py`, skills em Markdown.

**Spec:** [`docs/superpowers/specs/2026-12-02-revisao-do-uso.md`](../specs/2026-12-02-revisao-do-uso.md), itens M7, M8 e M14.

## Global Constraints

- Teste primeiro: cada teste novo falha antes da mudança. Cada arquivo de teste roda sozinho e imprime `ALL PASS`.
- Um `estado.json` de versão anterior continua legível: `perguntas` sem o campo `desde` não quebram nem somem. O campo novo entra sem subir a `versao` do arquivo (a docstring de `lib/estado.py` já permite).
- Nada de um vault específico em `plugins/butler/`: nem caminho, nem nome de pessoa, nem regra.
- O script nunca imprime nem grava no histórico um dado sensível: a linha que o `fim` escreve passa pelo mesmo filtro do `ponto`.
- Fonte única: o formato da linha de pendência mora em `pendencias/SKILL.md`; o das perguntas, na docstring de `lib/estado.py`; os subcomandos, na docstring do `butler.py`.
- Português do Brasil, UTF-8, LF. Sem datas no texto dos documentos.
- Versão: próxima minor. Nunca `git commit --no-verify`. Merge e instalação só com pedido explícito do dono.
- As Tasks 2, 3 e 4 só começam depois da resposta do dono à pergunta que abre cada uma. A Task 1 não depende dele.
- Outros planos desta revisão tocam os mesmos arquivos: `cmd_fim` (mecanica, conferencia, outros), `pendencias/SKILL.md` (outros, R5: marcadores sem leitor), `consultar/SKILL.md` (garimpo, S8), `gerente/SKILL.md` (mecanica). Faça cada mudança daqui no ponto indicado e, se o arquivo já tiver mudado, refaça a base antes de editar.

## Review Focus

1. **Nota de pendências com BOM ou CRLF:** a linha acrescentada pelo `fim` não muda o resto do arquivo (Task 2, `test_linha_preserva_bom_e_crlf`).
2. **Nota de pendências editada à mão durante o pedido, ainda sem ponto:** o `fim` não a toca, para não levar a edição do dono para dentro do ponto dele; a pergunta fica para o próximo `fim` (Task 2, `test_nota_de_pendencias_sem_ponto_adia`).
3. **`estado.json` antigo, com perguntas sem `desde`:** continuam na lista, ganham a data do primeiro `fim` e só vencem a partir dela (Task 2, `test_estado_antigo_sem_desde_continua_legivel`).
4. **Pergunta com quebra de linha:** vira uma linha só na nota, senão quebra o formato rígido (Task 2, dentro de `test_pergunta_vencida_vira_linha_da_nota`).
5. **`pedidos --desde` num dia com mais de 20 pedidos:** sem `--limite`, não corta em 20. Não tem teste (seriam 60 processos); o revisor confere a linha do `limite` em `cmd_pedidos` (Task 1, passo 3).

## Itens descartados na conferência

- **M7, "`revisar` acusa pendência com link quebrado":** já acontece. Conferido num vault de teste: uma linha da nota de pendências com `[[Nota que não existe]]` sai no `revisar` (e no `conferir` da própria nota) como `link_quebrado`, e `[[Nota#Seção]]` de nota que existe não é acusada. O que faltava era a pendência citar a nota por wikilink; isso entra como texto na Task 3. Quem avisa na hora em que a nota é apagada são os itens M3 e M4, do plano `conferencia`.
- **M8, "já vi tudo":** a `novidades` já aceita "pode limpar tudo" e a seção inteira. A Task 4 só acrescenta a frase aos gatilhos.
- **M7, marca de feito (`[x]`) na nota de pendências:** não entra. Ver a avaliação abaixo.

## Avaliação: a nota de tarefas feita à mão

O caso: o dono criou uma nota com duas listas, "A fazer" e "Fazendo", cheia de wikilinks para seções de outras notas (itens para testar, ideias).

- **O que o estado "fazendo" resolve.** "Fazendo" vira um marcador `(fazendo)` na linha da pendência. O item que aponta para uma nota leva o `[[link]]` dela, com `#seção`, e a conferência que já existe acusa o link quando a nota some. "O que estou fazendo?" passa a ter resposta na `pendencias`. Não precisa de skill nova.
- **Por que `(fazendo)` e não `- [/]`.** O `situacao` e o aviso do início contam as linhas que começam com `- [ ]`. Conferido num vault de teste: uma linha `- [/]` sai da contagem; uma linha com `(fazendo)` continua contada. O marcador entre parênteses é o mecanismo que o formato já tem e não pede mudança no script.
- **Marca de feito: não.** Feito continua tirando a linha. O histórico guarda o que saiu (`pedidos --nota <nota de pendências>`), e uma lista que guarda o feito só cresce, que é o problema apontado na `novidades`. O `[x]` das listas de consumo é regra de cada vault, não do plugin.
- **O que não resolve, de propósito.** A lista "A fazer" da nota do dono espelha o que as notas de origem já listam, e um espelho desatualiza a cada item novo. A fila continua nas notas de origem; para as pendências vai só o item que o dono nomear. Uma visão de todos os itens abertos do vault é um recurso do Obsidian (uma consulta ou uma Base) e fica com o item N4.
- **A regra que muda.** Hoje a skill diz "não é lista de tarefas da vida". O uso mostra o dono usando a nota assim (pedidos de listar e remover) e criando outra nota quando foi recusado. Aceitar o que ele mandar pôr como a fazer muda o que a nota é: é a decisão que abre a Task 3.
- **A nota que já existe no vault.** O plano não a toca. Depois da versão, passar os itens dela para as pendências é um pedido do dono ao gerente, se ele quiser.

---

### Task 1: `pedidos --desde` e a `consultar` apontando para ele (M14)

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/historico.py` (`Historico.commits`)
- Modify: `plugins/butler/skills/gerente/butler.py` (docstring do `pedidos`, `cmd_pedidos`, parser)
- Modify: `plugins/butler/skills/consultar/SKILL.md`
- Test: `plugins/butler/skills/gerente/tests/test_pedidos_desde.py` (novo)

**Interfaces:**
- Produces: `Historico.commits(limite=500, caminho=None, pedido=None, desde=None)`; `desde` é um texto que o git entende em `--since=`.
- Produces: `butler.py pedidos [--nota ARQ] [--desde hoje|ontem|AAAA-MM-DD] [--limite N] [--todos]`. Com `--desde`, a resposta traz também `"desde": "AAAA-MM-DDT00:00:00"` (o começo do dia que o script usou, na hora local). A Task 4 cita este comando.

- [ ] **Step 1: Escrever os testes que falham**

O `ponto` repassa o ambiente ao git, então um ponto antigo se faz com as variáveis de data do git.

```python
"""`pedidos --desde`: o que foi feito desde um dia, sem ir direto no git."""
from apoio import Ambiente, nota, rodar_testes

VELHO = {"GIT_AUTHOR_DATE": "2026-01-05T10:00:00", "GIT_COMMITTER_DATE": "2026-01-05T10:00:00"}


def _pedido(amb, rotulo, arquivo, **env):
    token = amb.inicio(rotulo, sessao="s")["token"]
    amb.escrever(arquivo, nota(arquivo.rsplit("/", 1)[-1][:-3]))
    amb.rodar("ponto", "--token", token, "--rotulo", rotulo, arquivo, **env)
    amb.rodar("fim", "--token", token)


def test_desde_hoje_so_traz_os_pedidos_de_hoje():
    # preparar; _pedido(amb, "pedido antigo", "Casa/A.md", **VELHO); _pedido(amb, "pedido novo", "Casa/B.md")
    resposta = amb.rodar("pedidos", "--desde", "hoje")
    assert [p["rotulo"] for p in resposta["pedidos"]] == ["pedido novo"]
    assert resposta["desde"].endswith("T00:00:00")
    assert [p["rotulo"] for p in amb.rodar("pedidos", "--desde", "ontem")["pedidos"]] == ["pedido novo"]
    assert len(amb.rodar("pedidos", "--desde", "2026-01-05")["pedidos"]) == 2
    assert len(amb.rodar("pedidos")["pedidos"]) == 2  # sem --desde, nada muda


def test_desde_com_todos_traz_a_mudanca_feita_a_mao():
    # preparar; um pedido qualquer; amb.escrever("Casa/Fora.md", ...) sem ponto; outro inicio/fim (grava o ponto de fora)
    pedidos = amb.rodar("pedidos", "--desde", "hoje", "--todos")["pedidos"]
    assert any("fora" in p["tipos"] and "Casa/Fora.md" in p["arquivos"] for p in pedidos)


def test_desde_invalido_e_erro_de_uso():
    assert "hoje, ontem ou AAAA-MM-DD" in amb.rodar("pedidos", "--desde", "semana passada", esperado=2)["erro"]
    amb.rodar("pedidos", "--desde", "2026-02-30", esperado=2)
```

Cada teste abre `amb = Ambiente()` e fecha no `finally`, como em `test_fim_e_duvidas.py`. O arquivo termina com `if __name__ == "__main__": rodar_testes(globals())`.

- [ ] **Step 2: Rodar e ver falhar**

Run: `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_pedidos_desde.py`
Expected: `FAIL` nos três (o argparse recusa `--desde`, saída 2 sem JSON) e `3 FAILED`.

- [ ] **Step 3: Implementar**

- `Historico.commits`: com `desde`, acrescenta `--since=<desde>` aos argumentos do `git log`.
- `butler.py`: `_inicio_do_dia(texto) -> str | None`, que devolve `"AAAA-MM-DDT00:00:00"` para `hoje`, `ontem` (data local) ou uma data ISO válida (`datetime.date.fromisoformat`), e `None` para o resto. A hora vai sempre explícita: o git lê uma data sem hora como "aquele dia, na hora de agora".
- `cmd_pedidos`: `--desde` inválido sai com `USO` e `erro: "--desde espera hoje, ontem ou AAAA-MM-DD"`. O `--limite` passa a ter padrão `None` no parser; o teto é `args.limite or (None if args.desde else 20)`, e sem teto o laço não corta. A resposta ganha `desde` quando o filtro foi usado.
- Docstring do `butler.py`, subcomando `pedidos`: a assinatura nova e uma frase ("`--desde` traz os pedidos a partir do começo daquele dia, sem o teto de 20").

- [ ] **Step 4: Rodar e ver passar**

Run: `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_pedidos_desde.py && sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_revisao.py`
Expected: `ALL PASS` nos dois.

- [ ] **Step 5: Apontar a `consultar` para o comando**

Em `plugins/butler/skills/consultar/SKILL.md`:
- Na `description`, acrescentar os gatilhos: "o que eu fiz hoje?", "o que mudou ontem?", "quais as últimas notas triadas?".
- Um passo novo antes do passo 2 atual:

```markdown
2. **Pergunta sobre o que mudou** ("o que eu fiz hoje?", "o que mudou ontem?", "quais notas foram criadas esta semana?", "o que eu apaguei?"): a resposta vem do histórico, não das notas. Rode `sh "${CLAUDE_PLUGIN_ROOT}/hooks/python.sh" "${CLAUDE_PLUGIN_ROOT}/skills/gerente/butler.py" pedidos --desde <hoje|ontem|AAAA-MM-DD>` e responda pelos `rotulo` e `arquivos` de cada pedido; para "ontem", deixe de fora os que começaram hoje (`primeiro`). `--todos` inclui o que foi mudado à mão no Obsidian. Nunca rode `git` direto na pasta do histórico. Saída 4: diga que este vault não tem histórico nesta máquina.
```

- Renumerar os passos seguintes.

- [ ] **Step 6: Validar e commit**

Run: `claude plugin validate plugins/butler`
Expected: validação sem erro.

```bash
git add plugins/butler/skills/gerente/lib/historico.py plugins/butler/skills/gerente/butler.py plugins/butler/skills/gerente/tests/test_pedidos_desde.py plugins/butler/skills/consultar/SKILL.md
git commit -m "feat(butler): pedidos --desde, e a consultar responde o que mudou por ele"
```

---

### Task 2: pergunta sem resposta ganha data e, vencida, vira pendência (M7)

**Decisão do dono antes de começar:** "Uma pergunta do Butler que ficou mais de 7 dias sem resposta deve (A) ser gravada pelo `fim` como linha `[eu]` na nota de pendências e sair da lista de perguntas, (B) só sair da lista, ficando no diário, ou (C) continuar como hoje? E o prazo: 7 dias fixos no script, ou uma linha na nota de regras?" Recomendado: **A, com 7 dias fixos**. A pergunta deixa de acompanhar todo `fim`, mas fica onde o dono lê; o prazo é mecânica do plugin, como os limiares da conferência, e vira linha na nota de regras só se o dono pedir. O plano abaixo é o da opção recomendada. Com B, a Task encolhe: sem `_pendurar`, sem o tipo novo, e a pergunta vencida vai para o diário.

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/estado.py` (docstring, `PRAZO_PERGUNTA_DIAS`, `vencida`)
- Modify: `plugins/butler/skills/gerente/lib/historico.py` (`TIPOS` e a docstring dos tipos)
- Modify: `plugins/butler/skills/gerente/butler.py` (`cmd_duvida`, `cmd_fim`, `_pendurar`, docstring do `fim`)
- Modify: `plugins/butler/skills/gerente/SKILL.md` (uma frase no item "Quando rodar o `fim`")
- Test: `plugins/butler/skills/gerente/tests/test_perguntas_vencidas.py` (novo)

**Interfaces:**
- Produces: toda pergunta em `estado.json` e toda dúvida na trava têm `desde: "AAAA-MM-DD"` (a data local em que entraram). A dúvida repetida mantém a primeira data (`trava.somar_duvida` já guarda a primeira versão).
- Produces: `estado.PRAZO_PERGUNTA_DIAS = 7` e `estado.vencida(pergunta, hoje: datetime.date) -> bool`: verdadeiro só para um dicionário com `desde` legível e mais de 7 dias de idade. Sem `desde`, com data ilegível ou sem ser dicionário: falso.
- Produces: tipo de ponto `pergunta` em `historico.TIPOS`. Fica fora do `pedidos` sem `--todos` e fora do desfazer do pedido, porque `operacoes.commits_do_pedido` e `cmd_pedidos` só leem `nota` e `desfaz`.
- Produces: o `fim` devolve `viraram_pendencia: [{"pergunta": ..., "nota": ...}]` (lista vazia quando nada venceu). A linha gravada, que a Task 3 documenta na skill:
  `- [ ] [eu] <pergunta em uma linha>[ Proposta do Butler: <proposta>.][ Nota: [[<nome da nota, sem pasta e sem .md>]].] (desde <desde da pergunta>)`

- [ ] **Step 1: Escrever os testes que falham**

Apoio do arquivo: `ITENS = nota("Pendências", "## Itens\n\n- [ ] [eu] testar o X (desde 2026-01-01)")` (a nota padrão do `Ambiente` não tem a seção `## Itens`) e `_envelhecer(amb, dias)`, que abre o `estado.json` do histórico e põe em cada pergunta `desde = hoje - dias`. `_pergunta(amb)` cria `Inbox/X.md`, abre um pedido, roda `duvida --pergunta "De quem é\na nota X?" --proposta compartilhada --nota Inbox/X.md` e o `fim`.

```python
def test_duvida_e_fim_carimbam_desde():
    # _pergunta(amb); depois um fim com resumo {"perguntas": [{"pergunta": "Outra?"}]}
    hoje = datetime.date.today().isoformat()
    assert [p["desde"] for p in amb.estado()["perguntas"]] == [hoje, hoje]


def test_estado_antigo_sem_desde_continua_legivel():
    # _pergunta(amb); tirar o campo `desde` de cada pergunta no estado.json; inicio + fim
    assert amb.rodar("situacao")["perguntas"][0]["nota"] == "Inbox/X.md"
    assert amb.estado()["perguntas"][0]["desde"] == datetime.date.today().isoformat()
    assert fim["viraram_pendencia"] == []


def test_pergunta_no_prazo_fica():
    # nota ITENS; _pergunta(amb); _envelhecer(amb, 7); inicio + fim
    assert len(amb.estado()["perguntas"]) == 1 and "De quem" not in amb.ler("Sistema/Pendências.md")


def test_pergunta_vencida_vira_linha_da_nota():
    # nota ITENS com ponto; _pergunta(amb); _envelhecer(amb, 8); inicio + fim
    assert fim["viraram_pendencia"] == [{"pergunta": "De quem é\na nota X?", "nota": "Inbox/X.md"}]
    assert amb.estado()["perguntas"] == []
    texto = amb.ler("Sistema/Pendências.md")
    linha = f"- [ ] [eu] De quem é a nota X? Proposta do Butler: compartilhada. Nota: [[X]]. (desde {data_velha})"
    assert linha in texto and texto.index(linha) < texto.index("## Veja também")
    assert texto.index("testar o X") < texto.index(linha)  # entra no fim de `## Itens`
    assert amb.rodar("situacao")["pendencias"] == 2
    assert amb.inicio("depois", sessao="s")["mudancas_de_fora"]["arquivos"] == []  # o fim gravou o ponto dela
    assert "[pergunta]" in amb.git("log", "-1", "--format=%s", "--", "Sistema/Pendências.md")


def test_desfazer_o_pedido_nao_leva_a_linha():
    # como o anterior, mas o pedido que fecha grava antes um ponto de Casa/A.md
    plano = amb.rodar("desfazer", "--token", novo, "--pedido", pedido)["plano"]
    assert "Sistema/Pendências.md" not in json.dumps(plano, ensure_ascii=False)


def test_sem_secao_itens_ou_sem_a_nota_a_pergunta_fica():
    # nota padrão do Ambiente (sem `## Itens`): vencida continua em perguntas e a nota não muda;
    # depois, com a nota apagada (ponto do apagado gravado), idem
    assert fim["viraram_pendencia"] == [] and len(amb.estado()["perguntas"]) == 1


def test_nota_de_pendencias_sem_ponto_adia():
    # nota ITENS; vencida; durante o pedido, o dono acrescenta uma linha à nota, sem ponto; fim --sem-ponto-ok
    assert fim["viraram_pendencia"] == [] and len(amb.estado()["perguntas"]) == 1
    assert "De quem" not in amb.ler("Sistema/Pendências.md")


def test_linha_com_dado_sensivel_devolve_a_nota():
    # nota ITENS; duvida --pergunta "Senha: hunter22 vale para a nota X?"; vencida; inicio + fim
    assert amb.ler("Sistema/Pendências.md") == antes and len(amb.estado()["perguntas"]) == 1


def test_linha_preserva_bom_e_crlf():
    # nota ITENS gravada com BOM e \r\n (binario=True), com ponto; vencida; inicio + fim
    dados = open(amb.caminho("Sistema/Pendências.md"), "rb").read()
    assert dados.startswith(b"\xef\xbb\xbf") and b"\n" not in dados.replace(b"\r\n", b"")
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_perguntas_vencidas.py`
Expected: `FAIL` com `KeyError: 'desde'` ou `KeyError: 'viraram_pendencia'`; `test_pergunta_no_prazo_fica` pode passar antes da mudança (ele fixa o limite, não o comportamento novo).

- [ ] **Step 3: Implementar a data e o prazo**

- `lib/estado.py`: a constante, `vencida` e a docstring. Na docstring: o formato de `perguntas` passa a `{"pergunta", "proposta", "nota", "desde"}`; a pergunta com mais de `PRAZO_PERGUNTA_DIAS` dias sai da lista quando o `fim` consegue gravá-la na nota de pendências; uma pergunta de estado antigo, sem `desde`, ganha a data do primeiro `fim`.
- `cmd_duvida`: `duvida["desde"]` com a data local de hoje.
- `cmd_fim`: depois de montar `perguntas` (trava, resumo, estado anterior), `setdefault("desde", hoje)` em cada uma que for dicionário.

- [ ] **Step 4: Implementar `_pendurar(ctx, atual, vencidas) -> list`**

Em `butler.py`, chamada no `cmd_fim` depois do carimbo e antes de `trava.soltar`; o que ela devolve sai de `perguntas` e vai, só com `pergunta` e `nota`, para `viraram_pendencia`. O evento `fim` do diário ganha `viraram_pendencia=<quantas>`. As regras, na ordem:

1. Devolve `[]` sem tocar em nada se: não há vencida; `ctx.ok` é falso; as regras não declaram `pendencias`; a nota não existe; a nota está em `_sem_ponto(ctx)` (mudou sem ponto); ou falta o título `## Itens` (sem diferenciar maiúsculas).
2. Monta uma linha por pergunta, no formato de **Interfaces**, com a pergunta e a proposta em uma linha só (`" ".join(texto.split())`).
3. Insere as linhas depois da última linha não vazia da seção `## Itens` (antes do próximo título `## `, ou no fim do arquivo). Lê e grava em bytes, mantendo o BOM e o fim de linha que o arquivo já usa.
4. Passa a nota por `ctx.filtrar` e grava com `ctx.hist.gravar(..., "pergunta", "pergunta sem resposta virou pendência", atual["pedido"], rotulo_pedido=atual["rotulo"])`. Se o filtro recusar ou o git não gravar, regrava os bytes originais e devolve `[]`.

- `lib/historico.py`: `"pergunta"` em `TIPOS` e na frase da docstring que lista os tipos ("`pergunta` (uma pergunta sem resposta que o `fim` passou para a nota de pendências)").
- Docstring do `butler.py`, subcomando `fim`: uma frase com o prazo, a condição e o campo `viraram_pendencia`.

- [ ] **Step 5: Rodar e ver passar**

Run: `for t in plugins/butler/skills/gerente/tests/test_perguntas_vencidas.py plugins/butler/skills/gerente/tests/test_fim_e_duvidas.py plugins/butler/skills/gerente/tests/test_desfazer.py plugins/butler/skills/gerente/tests/test_diario.py; do sh plugins/butler/hooks/python.sh "$t"; done`
Expected: `ALL PASS` nos quatro.

- [ ] **Step 6: Uma frase no gerente**

Em `plugins/butler/skills/gerente/SKILL.md`, no item "**Quando rodar o `fim`**", acrescentar no fim: "Se o `fim` devolver `viraram_pendencia`, diga em uma linha quais perguntas antigas foram para a nota de pendências."

- [ ] **Step 7: Commit**

```bash
git add plugins/butler/skills/gerente/lib/estado.py plugins/butler/skills/gerente/lib/historico.py plugins/butler/skills/gerente/butler.py plugins/butler/skills/gerente/SKILL.md plugins/butler/skills/gerente/tests/test_perguntas_vencidas.py
git commit -m "feat(butler): pergunta sem resposta ganha data e, vencida, vira pendência"
```

---

### Task 3: estado "fazendo" e item que aponta para nota, na `pendencias` (M7)

**Decisão do dono antes de começar:** "A nota de pendências passa a aceitar o que você mandar pôr como a fazer, mesmo sem ter nascido de um pedido no vault (hoje a skill diz 'não é lista de tarefas da vida')? O que está em andamento leva `(fazendo)` no fim da linha, e feito continua tirando a linha, sem `[x]`?" Recomendado: **sim às três**, pelos motivos da seção "Avaliação". Se o dono preferir manter a nota só para o que nasce no vault, entram só o marcador `(fazendo)` e o wikilink, sem a troca da frase de escopo.

**Files:**
- Modify: `plugins/butler/skills/pendencias/SKILL.md`
- Modify: `plugins/butler/skills/preparar/templates/Pendências.md`

**Interfaces:**
- Consumes: o formato da linha que o `fim` grava (Task 2).
- Produces: o marcador `(fazendo)`, sempre logo antes de `(desde AAAA-MM-DD)`.

Não há teste novo: nenhuma linha de script muda (conferido: o `situacao` já conta a linha com `(fazendo)` e o `revisar` já acusa o wikilink quebrado na nota de pendências).

- [ ] **Step 1: Editar `pendencias/SKILL.md`**

- `description`: acrescentar "guarda o que você mandar pôr como a fazer e marca o que está em andamento" e os gatilhos "o que eu tô fazendo?", "tô fazendo X", "coloca na minha lista de tarefas".
- Abertura: "Só esta skill e as escritas toleradas do painel mexem nela" ganha "e o `fim` do gerente, que grava a pergunta sem resposta há mais de 7 dias".
- **Formato:** acrescentar à lista de marcadores `(fazendo)` (em andamento), penúltimo, logo antes de `(desde …)`. Um exemplo a mais no bloco:
  `- [ ] [eu] testar [[Nota#Seção]] (fazendo) (desde AAAA-MM-DD)`
  E uma linha: "Item sobre uma nota leva o `[[link]]` dela, com `#seção` quando for um trecho, em vez de copiar o conteúdo: a conferência acusa o link quando a nota some."
- **Entrar na fila:** trocar a frase "Não é lista de tarefas da vida: só o que nasceu de um pedido no vault ou de uma conversa sobre ele." por: "Entra também o que o usuário mandar pôr como a fazer, por pedido explícito. Nunca espelhe uma lista que já existe em outra nota: entra o item que o usuário nomear, com o link para a origem." Acrescentar: "A pergunta do Butler sem resposta há mais de 7 dias entra sozinha, pelo `fim`, como `[eu]` com a proposta e o link da nota."
- **Seção nova, `## Fazendo`**, entre "Entrar na fila" e "Consultar":

```markdown
## Fazendo

"Tô fazendo X", "comecei X": a linha ganha `(fazendo)`. "Parei", "deixa pra depois": o marcador sai e a linha fica. Se o item ainda não está na nota, entra já com o marcador. Não é parada (nada se perde): preâmbulo, edição, `B ponto`, `B fim`, e uma linha de confirmação.
```

- **Consultar:** "responda agrupado por assunto" passa a "responda primeiro o que está `(fazendo)`, depois o resto agrupado por assunto". Acrescentar: "'O que eu tô fazendo?' traz só as linhas com `(fazendo)`."

- [ ] **Step 2: Editar o molde**

Em `plugins/butler/skills/preparar/templates/Pendências.md`: a primeira frase passa a "O que ficou para depois, o que você mandou pôr como a fazer e as perguntas do Butler que ficaram sem resposta."; na frase do formato, `(fazendo)` entra na lista dos marcadores opcionais, antes de "e por último `(desde AAAA-MM-DD)`".

- [ ] **Step 3: Validar**

Run: `sh plugins/butler/hooks/python.sh plugins/butler/hooks/tests/test_plugin_integrity.py && claude plugin validate plugins/butler`
Expected: `ALL PASS` e validação sem erro.

- [ ] **Step 4: Commit**

```bash
git add plugins/butler/skills/pendencias/SKILL.md "plugins/butler/skills/preparar/templates/Pendências.md"
git commit -m "feat(butler): pendências com estado fazendo e item que aponta para a nota"
```

---

### Task 4: `novidades` aceita acréscimo pedido pelo dono (M8)

**Decisão do dono antes de começar:** "A nota de novidades aceita item por pedido explícito seu, além do que a triagem acrescenta?" Recomendado: **sim, só para o que já está numa nota do vault** (o subtítulo continua sendo o link da nota). Coisa para fazer ou testar que não é uma nota vai para as pendências (Task 3), e nenhuma outra skill acrescenta por conta própria.

**Files:**
- Modify: `plugins/butler/skills/novidades/SKILL.md`
- Modify: `plugins/butler/skills/gerente/lib/regras.py` (só a docstring)

**Interfaces:**
- Consumes: `butler.py pedidos --desde` (Task 1).

Não há teste novo: é texto de skill e uma linha de docstring.

- [ ] **Step 1: Editar `novidades/SKILL.md`**

- `description`: tirar "Só a skill `butler:triagem` acrescenta itens; não use para registrar nada a pedido direto do usuário." Pôr no lugar: "A triagem acrescenta sozinha; o usuário também pode pedir ('adiciona na lista de novidades', 'joga no novidades o que triamos hoje') e tirar ('já vi', 'já vi tudo', 'remove da lista de novidades')."
- Abertura: "Só a skill `butler:triagem` acrescenta itens; esta skill só lê, responde e remove pelo aviso do usuário." passa a "A `butler:triagem` acrescenta a cada nota movida; esta skill responde, acrescenta por pedido explícito do usuário e remove pelo aviso dele."
- **Entrar**, reescrita com as duas portas:

```markdown
## Entrar

- **Pela triagem,** logo depois de mover uma nota (ver o passo dela no `skills/triagem/SKILL.md`). A escrita entra no mesmo pedido e no mesmo `B ponto` daquela nota.
- **Por pedido explícito do usuário,** para o que já está numa nota do vault: preâmbulo do gerente, uma linha sob o subtítulo da nota (`### [[Nota]]`, ou `### [[Nota#Seção]]` quando ele nomear um trecho), com um resumo de 1 frase tirado da nota, `B ponto`, `B fim`. "O que triamos hoje" sai de `B pedidos --desde hoje`. É acréscimo: segue direto.
- O que não é uma nota do vault (uma coisa a fazer, uma ideia solta) não entra aqui: ofereça, em uma linha, guardar como pendência (`butler:pendencias`).
- Outra skill nunca acrescenta por conta própria.
```

- **Sair:** na primeira linha, "ou 'pode limpar tudo'" passa a "'já vi tudo' ou 'pode limpar tudo'".

- [ ] **Step 2: Declarar o caminho na docstring das regras**

Em `plugins/butler/skills/gerente/lib/regras.py`, na frase de `## Caminhos`, acrescentar `novidades` (sem padrão) à lista de nomes. A skill já lê esse caminho e o leitor já aceita qualquer nome; faltava a fonte dizer.

- [ ] **Step 3: Validar e commit**

Run: `sh plugins/butler/hooks/python.sh plugins/butler/hooks/tests/test_plugin_integrity.py && claude plugin validate plugins/butler`
Expected: `ALL PASS` e validação sem erro.

```bash
git add plugins/butler/skills/novidades/SKILL.md plugins/butler/skills/gerente/lib/regras.py
git commit -m "feat(butler): novidades aceita acréscimo pedido pelo dono"
```

---

### Task 5: versão, histórico e roadmap

**Files:**
- Modify: `plugins/butler/.claude-plugin/plugin.json` (`version`: próxima minor)
- Modify: `plugins/butler/UPGRADING.md` (seção nova no topo)
- Modify: `docs/roadmap.md` (só conferir)

- [ ] **Step 1: Subir a versão e escrever a seção**

A seção leva o número da próxima minor e o título "pendências com estado, perguntas com prazo, o que mudou". Itens, um por linha, só os que o dono aprovou:
- `pedidos --desde` e a `consultar` respondendo "o que fiz hoje?" por ele (M14);
- perguntas com `desde`; a que passa de 7 dias vira linha da nota de pendências, num ponto do tipo `pergunta` (M7);
- `pendencias`: `(fazendo)`, item com link para a nota, o que o dono mandar pôr como a fazer (M7);
- `novidades`: acréscimo por pedido explícito (M8).

**Ao atualizar:** "O `estado.json` continua legível: as perguntas que já estavam nele ganham a data do primeiro `fim` depois da atualização e contam os 7 dias a partir dela. A pergunta vencida só vai para a nota de pendências se a nota tiver a seção `## Itens`; sem ela, a pergunta continua na lista. Quem mantém à mão uma nota de tarefas pode pedir ao gerente para passar os itens para as pendências; nada é movido sozinho."

- [ ] **Step 2: Roadmap**

Conferido: o `docs/roadmap.md` não tem item que corresponda a M7, M8 ou M14 (eles nasceram na spec desta revisão). Nada sai dele. Se a Task 2 ficou com a opção B ou C, ou a Task 3 ou a 4 foi recusada pelo dono, registre o item em "Recusado" com o motivo em uma linha.

- [ ] **Step 3: Rodar tudo**

Run: `for t in plugins/butler/hooks/tests/test_*.py plugins/butler/skills/*/tests/test_*.py; do sh plugins/butler/hooks/python.sh "$t"; done && claude plugin validate plugins/butler && claude plugin validate .`
Expected: `ALL PASS` em cada arquivo (o `test_versao_tem_secao_no_historico` confere a seção) e as duas validações sem erro.

- [ ] **Step 4: Commit**

```bash
git add plugins/butler/.claude-plugin/plugin.json plugins/butler/UPGRADING.md docs/roadmap.md
git commit -m "chore(butler): versão com pendências, novidades e pedidos --desde"
```
