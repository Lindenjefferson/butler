# Revisão do uso, tema triagem — plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** a triagem mostra o plano e espera o "ok" do dono antes de mover; a recomendação do Claude nunca vale como aprovação; pedido explícito de apagar ou desfazer não ganha pergunta a mais; preferência de condução mora na nota de regras; `fichar` e `fundir` deixam de ser skills; o fluxo do arquivo de atualização sai.

**Architecture:** quase tudo é texto de skill, porque a aprovação acontece na conversa e nenhum script a enxerga. O que um script confere vai para teste: a seção `## Preferências` em `lib/regras.py` (devolvida pelo `B situacao`), a exceção do `atualiza` que sai de `lib/conferencia.py`, e uma checagem de integridade para as duas skills que viram `references/`. Nenhum subcomando novo no `butler.py`.

**Tech Stack:** Markdown das skills e Python 3 da biblioteca padrão (testes sem pytest, cada arquivo imprime `ALL PASS`).

**Spec:** [`docs/superpowers/specs/2026-12-02-revisao-do-uso.md`](../specs/2026-12-02-revisao-do-uso.md), itens R4, R6, S10, M1 e M2.

## Global Constraints

- Branch `feat/uso-triagem` a partir da `main`. Um commit por tarefa. Nunca `git commit --no-verify`. Merge, push e instalação só com pedido explícito do dono.
- Tarefas 2, 4 e 5 abrem com uma **decisão do dono**. O plano está escrito para a opção recomendada; com outra resposta, ajuste só o trecho indicado na própria tarefa.
- Nada de um vault específico em `plugins/butler/` (nome de pessoa, caminho, regra). Os exemplos usam `<nota>`, `<pasta>`, `<lista>`.
- Português do Brasil, UTF-8, LF. Sem datas no texto.
- Fonte única: o modo da triagem mora em `skills/triagem/SKILL.md`; a regra "recomendação não é aval" mora no gerente §4; README, `CLAUDE.md` e `docs/como-e-um-pedido.md` só apontam.
- Uma nota de regras de versão anterior (sem `## Preferências`) continua legível: `preferencias` vem `[]`.
- Enxugar ao tocar: nenhuma frase sobre arquivo de atualização, `butler:fichar` ou `butler:fundir` sobra no que se instala (fora do `UPGRADING.md`, que é histórico).
- Depois de cada tarefa:
  `for t in plugins/butler/hooks/tests/test_*.py plugins/butler/skills/*/tests/test_*.py; do sh plugins/butler/hooks/python.sh "$t"; done` (todo arquivo imprime `ALL PASS`) e `claude plugin validate plugins/butler`.

## Review Focus

1. **"ok" aprovando o que era só recomendação** (Tarefa 5): descarte, união e item com ❓ só se aplicam quando o dono os cita. É o pedido expresso do dono; confira o texto da triagem e o parágrafo novo do gerente §4 lado a lado.
2. **Trava presa esperando o "ok"** (Tarefa 5): o plano só lê e não roda `B inicio`. Cada grupo aprovado é um pedido próprio, com `inicio` e `fim`.
3. **Desfazer por grupo** (Tarefa 5): "desfaz a última triagem" volta só o último grupo. O resumo de cada grupo diz o rótulo exato.
4. **Remover sem perguntar e levar dado que o pedido não citou** (Tarefa 4): só a nota nomeada e os links para ela saem direto. Menção que é dado em outra nota continua mostrando antes.
5. **Arquivo de atualização esquecido num Inbox** (Tarefa 2): passa a ter o achado `titulo_diferente`, que é parada. Não pode ser movido calado como nota comum.
6. **Item de exemplo no molde virando preferência** (Tarefa 3): a seção nasce sem item; há asserção para isso.
7. **Citação quebrada depois de mover as skills** (Tarefa 1): `test_caminhos_citados_existem` e o teste novo cobrem.

## Conferência dos itens no código atual

| Item | Conferido em | Resultado |
|---|---|---|
| R6 | `skills/fichar/SKILL.md` e `skills/fundir/SKILL.md` têm `user-invocable: false` e só a triagem as chama (passos 3 e 4) | Vale. O `test_plugin_integrity.py` não lista skills (percorre a pasta), então nada nele quebra; ganha um teste novo. |
| R4 | `triagem/SKILL.md` passo 2; exceções no gerente §4 e em `lib/conferencia.py` (`atualiza`); item "Prompt para o ChatGPT" em "Em espera" | Vale. |
| S10 | `references/remover.md` passo 3 ("Mostre sempre… Espere o sim") e passo 5 ("a linha fica"); `references/desfazer.md` passo 3 ("Espere o sim") | Vale: os dois contradizem "Pedido explícito já é o aval" do gerente §4. |
| M1 | `triagem/SKILL.md`: "Para cada nota, sem parar entre elas"; não há formato de plano | Vale. |
| M2 | gerente §7 só grava protegidas, exceções e liberações; `lib/regras.py` não tem seção de preferência | Vale. |

**Itens descartados na conferência:** nenhum.

## Coordenação com os outros planos

- **mecanica (S11)** pode ter movido "Aprender com o uso" para `skills/gerente/references/`. Se sim, a Tarefa 3 edita o arquivo novo, não o §7.
- **conferencia (M3)** mexe no passo 6 de `remover.md` (links para a nota apagada). A Tarefa 4 mexe só nos passos 3 e 5.
- **garimpo (S8)** pode ter levado o "Resumo do Inbox" do `garimpo` para a `consultar`. Na Tarefa 2, a frase sobre `atualiza:` sai de onde ela estiver (`grep`).
- **outros (R5)** mexe em `colhidos` e nas escritas toleradas. Este plano não toca neles.

---

### Task 1: `fichar` e `fundir` viram `references/` da triagem (R6)

**Files:**
- Move: `plugins/butler/skills/fichar/SKILL.md` → `plugins/butler/skills/triagem/references/fichar.md`
- Move: `plugins/butler/skills/fundir/SKILL.md` → `plugins/butler/skills/triagem/references/fundir.md`
- Modify: `plugins/butler/skills/triagem/SKILL.md` (passos 3 e 4), `plugins/butler/skills/gerente/SKILL.md` (§4 e §6), `plugins/butler/skills/garimpo/SKILL.md`, `plugins/butler/skills/garimpo/scripts/ja_no_vault.py` (docstring), `plugins/butler/skills/gerente/lib/regras.py` (docstring), `plugins/butler/skills/preparar/SKILL.md`, `plugins/butler/skills/preparar/templates/Regras do Butler.md`
- Modify: `README.md` (tabela de skills), `CLAUDE.md` (linha "Cada rotina com skill própria" e linha do gerente no mapa), `docs/arquitetura.md`, `docs/diagramas/arquitetura-visao-geral.diagrama.json`
- Test: `plugins/butler/hooks/tests/test_plugin_integrity.py`

- [ ] **Step 1: teste que falha.** Em `test_plugin_integrity.py`:

```python
def test_fichar_e_fundir_sao_referencias_da_triagem():
    skills = os.path.join(PLUGIN, "skills")
    for nome in ("fichar", "fundir"):
        assert not os.path.exists(os.path.join(skills, nome)), f"skills/{nome} ainda é skill"
        assert os.path.isfile(os.path.join(skills, "triagem", "references", nome + ".md")), nome
    for caminho in _arquivos(PLUGIN):
        if os.path.basename(caminho) != "UPGRADING.md":  # o histórico cita as skills antigas
            assert not re.search(r"butler:(fichar|fundir)\b", _ler(caminho)), caminho
```

- [ ] **Step 2: rodar e ver falhar.** `sh plugins/butler/hooks/python.sh plugins/butler/hooks/tests/test_plugin_integrity.py` → `AssertionError: skills/fichar ainda é skill`.
- [ ] **Step 3: mover** com `git mv` (cria `skills/triagem/references/`). Nos dois arquivos:
  - tirar o frontmatter (`name`, `description`, `user-invocable`);
  - trocar "Esta skill não atende pelo nome: quem a chama é o `butler:triagem`…" por "Este roteiro roda dentro do pedido da triagem, depois do preâmbulo dela: mesmo token, sem `B inicio` nem `B fim` próprios.";
  - trocar cada `butler:fichar` e `butler:fundir` por "o roteiro de fichar" e "o roteiro de fundir" (`fichar.md` e `fundir.md`, nesta pasta);
  - o comportamento não muda: nenhuma regra dos dois arquivos é reescrita nesta tarefa.
- [ ] **Step 4: quem cita.** `grep -rnE "butler:(fichar|fundir)|skill .fichar." plugins/butler README.md CLAUDE.md docs/*.md` e trocar cada ocorrência (fora do `UPGRADING.md`):
  - `triagem/SKILL.md` passos 3 e 4: "chame a skill `butler:fichar`" → "siga `${CLAUDE_PLUGIN_ROOT}/skills/triagem/references/fichar.md`"; o mesmo para `fundir.md`;
  - `gerente/SKILL.md` §4 ("pela skill `butler:fichar`", "que a `butler:fichar` acabou de gravar") e §6 → "o fichar da triagem";
  - `garimpo/SKILL.md` (descrição e corpo), `ja_no_vault.py`, `regras.py`, `preparar/SKILL.md`, molde da nota de regras → "a triagem, ao fichar";
  - `README.md`: tirar as duas linhas da tabela e acrescentar à linha da `triagem` "(inclui fichar numa lista declarada e unir a uma nota existente)";
  - `CLAUDE.md`: tirar `fichar`, `fundir` da lista de rotinas com skill própria; na linha do gerente do mapa, nada muda; acrescentar ao fim da linha das rotinas: "; fichar e fundir, em [`skills/triagem/references/`](plugins/butler/skills/triagem/references/)";
  - `docs/arquitetura.md` e o `.diagrama.json`: tirar os dois nomes da lista de skills (o SVG não os traz; não precisa regerar).
- [ ] **Step 5: verificar.** Todos os testes → `ALL PASS`; `claude plugin validate plugins/butler` sem erro.
- [ ] **Step 6: commit.** `refactor(butler): fichar e fundir viram referências da triagem`

---

### Task 2: sai o fluxo do arquivo de atualização (R4)

**Decisão do dono antes de começar:** "O passo do arquivo `<nota> - atualização.md` sai da triagem (nunca foi usado), e o item 'Prompt para o ChatGPT e o Claude mobile' vai de 'Em espera' para 'Recusado'? **Recomendado: sim.**" Com o não, pule a tarefa inteira.

**Files:**
- Modify: `plugins/butler/skills/triagem/SKILL.md`, `plugins/butler/skills/triagem/references/fichar.md`, `plugins/butler/skills/gerente/SKILL.md` (§4), `plugins/butler/skills/consultar/SKILL.md`, `plugins/butler/skills/garimpo/SKILL.md` (ou onde o "Resumo do Inbox" estiver)
- Modify: `plugins/butler/skills/gerente/lib/conferencia.py` (docstring e a condição do `titulo_diferente`)
- Modify: `docs/roadmap.md`
- Test: `plugins/butler/skills/gerente/tests/test_revisao.py`

**Interfaces:** `conferir` passa a devolver `titulo_diferente` para uma nota com o campo `atualiza` cujo `title` não é o nome do arquivo. O modelo (`{{title}}`) continua de fora.

- [ ] **Step 1: teste que falha.** Em `test_revisao.py`, trocar `test_titulo_de_arquivo_de_atualizacao_e_de_modelo` por dois:

```python
def test_titulo_de_modelo_nao_e_achado():
    # só a nota Sistema/Modelos/Modelo de Nota.md, com title "{{title}}": sem `titulo_diferente`

def test_nota_com_campo_atualiza_nao_e_mais_excecao():
    # Inbox/Geladeira - atualização.md, title "Geladeira", extra 'atualiza: "[[Geladeira]]"\n'
    # assert "titulo_diferente" in [a["codigo"] for a in notas[0]["achados"]]
```

- [ ] **Step 2: rodar e ver falhar** em `test_nota_com_campo_atualiza_nao_e_mais_excecao`.
- [ ] **Step 3: `conferencia.py`.** Tirar `and not campos.get("atualiza")` da condição e a menção ao arquivo de atualização do comentário e da docstring.
- [ ] **Step 4: texto.** `grep -rnE "de atualização|atualiza:" plugins/butler --include=*.md` (fora do `UPGRADING.md` e da skill `atualizar`):
  - `triagem/SKILL.md`: sai o passo 2 inteiro; sai "a regra dos arquivos de atualização" do Preparar; saem as menções nos passos de Novidades e do `B ponto`. Renumere os passos e as referências cruzadas entre eles.
  - `gerente/SKILL.md` §4, parada 2: "Duas notas são apagadas sem parada…" → "Uma nota é apagada sem parada, porque o conteúdo dela já está no destino: a nota do Inbox que a triagem acabou de fichar." Na regra do "Não informado": tirar o exemplo "(um arquivo de atualização escrito por outra IA, por exemplo)" e deixar "(uma nota vinda de outra IA, por exemplo)".
  - `references/fichar.md`: tirar a comparação com o arquivo de atualização no passo de apagar.
  - `consultar/SKILL.md` passo 2: tirar a frase do arquivo de atualização.
  - "Resumo do Inbox": tirar "e de atualização (`atualiza:` no frontmatter)".
- [ ] **Step 5: roadmap.** Mover "Prompt para o ChatGPT e o Claude mobile" para **Recusado**: "o fluxo do arquivo de atualização saiu da triagem sem nenhum uso; uma nota vinda de outra IA entra pelo Inbox como nota comum, com as paradas do gerente."
- [ ] **Step 6: verificar.** Todos os testes → `ALL PASS`.
- [ ] **Step 7: commit.** `feat(butler): triagem sem o fluxo do arquivo de atualização`

Nota para o "Ao atualizar" (Tarefa 6): vault cujo `CLAUDE.md` ainda descreve o arquivo de atualização deve tirar a regra; enquanto ela estiver lá, vale o vault, mas sem o roteiro do plugin, e um arquivo desses no Inbox para pelo achado `titulo_diferente`.

---

### Task 3: preferências de condução na nota de regras (M2)

**Files:**
- Create: `plugins/butler/skills/gerente/tests/test_preferencias.py`
- Modify: `plugins/butler/skills/gerente/lib/regras.py`
- Modify: `plugins/butler/skills/preparar/templates/Regras do Butler.md`, `plugins/butler/skills/preparar/SKILL.md` (passo 2.2)
- Modify: `plugins/butler/skills/gerente/SKILL.md` (§1 e §7, ou o arquivo para onde o §7 foi)

**Interfaces:**
- `Regras.preferencias: list[str]`: o texto de cada item de `## Preferências` (título comparado sem acento e sem maiúsculas, como os outros), na ordem da nota, sem exigir trecho em código. Item dentro de bloco de código não conta (regra que já existe).
- `Regras.como_dict()` ganha `"preferencias"`; chega ao modelo por `B situacao` (`regras.preferencias`).
- O script só repassa. Quem interpreta a preferência é a skill.

- [ ] **Step 1: teste que falha.** `test_preferencias.py`, no estilo de `test_fichar.py` (`from apoio import REGRAS, Ambiente, rodar_testes`):

```python
PREFERENCIAS = """## Preferências

- triagem: plano com o índice antes do título
- mostrar a árvore completa, sem cortar pastas

"""

def test_situacao_traz_as_preferencias():
    # REGRAS.replace("## Caminhos", PREFERENCIAS + "## Caminhos"); amb.preparar()
    # regras["preferencias"] == ["triagem: plano com o índice antes do título",
    #                            "mostrar a árvore completa, sem cortar pastas"]

def test_nota_de_regras_antiga_sem_a_secao():
    # Ambiente() padrão: amb.rodar("situacao")["regras"]["preferencias"] == []

def test_item_em_bloco_de_codigo_nao_e_preferencia():
    # "## Preferências\n\n```\n- exemplo\n```\n\n" → []

def test_molde_nasce_sem_preferencia():
    # Regras(texto do molde em skills/preparar/templates/Regras do Butler.md).preferencias == []
    # e "## Preferências" está no molde
```

  O último importa `lib.regras` direto (`sys.path` como em `test_revisao.py`, que já importa da pasta do gerente).
- [ ] **Step 2: rodar e ver falhar** com `KeyError: 'preferencias'`.
- [ ] **Step 3: `regras.py`.** `self.preferencias = []` no `__init__`; no laço, **antes** do `if not codigos: continue` (preferência é prosa, sem código):

```python
            if secao == "preferencias":
                self.preferencias.append(corpo.strip())
                continue
```

  `"preferencias": self.preferencias` no `como_dict()`. Docstring, um item: "`## Preferências`: cada item é uma frase, `- <preferência>`, sobre como o Butler conduz e mostra as coisas neste vault (o formato de um plano, o que não precisa ser perguntado de novo). O script só repassa, em `preferencias`; a skill lê. Uma preferência nunca dispensa uma parada."
- [ ] **Step 4: molde.** Depois de `## Exceções aprendidas`, sem nenhum item:

```markdown
## Preferências

Como você quer que o Butler conduza e mostre as coisas neste vault: o formato de um plano, o que ele não precisa perguntar de novo, o jeito de uma rotina. Uma frase por linha. O Butler propõe a linha quando você pede um jeito diferente e só grava com o seu sim. Uma preferência nunca dispensa uma parada.
```

  Em `preparar/SKILL.md`, passo 2.2, uma linha: "**Preferências:** a seção nasce vazia; quem a preenche é o 'Aprender com o uso' do gerente."
- [ ] **Step 5: gerente.**
  - §1: "…as exceções aprendidas, as preferências e as liberações." e uma frase: "As `## Preferências` valem para todo pedido: siga-as ao conduzir e ao mostrar."
  - §7, item novo, antes de "Nenhuma exceção dispensa…":
    > Jeito de conduzir ou de mostrar que o usuário pedir para as próximas vezes ("quero o plano assim", "não precisa perguntar isso de novo", "mostra sempre a árvore completa"): proponha a linha exata e grave em `## Preferências` depois do sim (crie a seção se a nota de regras não a tiver). Nunca na memória do Claude, que é de uma conta e de uma máquina: o que vale para o vault mora no vault. Se o pedido for uma regra do vault (pasta, frontmatter), ela é do `CLAUDE.md`, também com o sim. Preferência muda o jeito, nunca dispensa uma parada da seção 4.
- [ ] **Step 6: verificar.** `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_preferencias.py` → `ALL PASS`; depois todos.
- [ ] **Step 7: commit.** `feat(butler): preferências de condução na nota de regras`

---

### Task 4: pedido explícito de apagar e de desfazer segue sem pergunta (S10)

**Decisão do dono antes de começar:** "Três mudanças de parada, todas para pedido que nomeia o alvo: (a) 'apaga a nota X' apaga sem 'confirma?'; (b) 'desfaz a última triagem' aplica sem 'aplico?' quando não há conflito; (c) linha do registro de links sai quando você pedir pela linha. **Recomendado: sim para as três.**" Com o não para uma delas, não edite o passo correspondente.

Não há teste automático: é texto que só um modelo segue. A conferência é a leitura no Step 4 e o ensaio da Tarefa 5.

**Files:**
- Modify: `plugins/butler/skills/gerente/references/remover.md` (passos 3 e 5)
- Modify: `plugins/butler/skills/gerente/references/desfazer.md` ("Desfazer um pedido" e "Voltar uma nota a uma data")
- Modify: `plugins/butler/skills/gerente/SKILL.md` (§4, "Pedido explícito já é o aval")

- [ ] **Step 1: `remover.md` passo 3**, no lugar de "Mostre sempre…":
  > **Pedido que nomeia o alvo** ("apaga a nota X", com uma nota só batendo com o nome) já é o aval: remova a nota e os links para ela, e liste no resumo o que saiu, nota por nota. **Mostre a lista antes e espere o sim** quando mais de uma nota bate com o nome; quando o alvo não é uma nota inteira e você teve de decidir o que é menção a ele; ou quando há menção que é dado (uma linha, uma seção) em outra nota que o pedido não citou, e aí a pergunta é só sobre essas menções.
- [ ] **Step 2: `remover.md` passo 5**, acrescentar ao fim: "Pedido que nomeia as linhas ('apaga também as linhas do registro desses links') é o aval para tirá-las: tire, e diga no resumo quais saíram e que esses links voltam a contar como nunca garimpados."
- [ ] **Step 3: `desfazer.md`.**
  - "Desfazer um pedido", passo 3: "Um pedido só bate com o que o usuário nomeou ('desfaz a última triagem') e o plano não traz `conflito` nem `nome_ocupado`: siga para o passo 4 e diga no resumo, em linguagem de gente, o que voltou. Dúvida entre dois pedidos: mostre os dois e pergunte. Com conflito, aplique o que não tem conflito e trate cada arquivo pulado pela seção 'Conflito'."
  - "Voltar uma nota a uma data", passo 2: "Sem `mudancas_posteriores`, siga. Com elas, mostre as duas versões e o que se perderia de cada mudança posterior, e espere o sim."
- [ ] **Step 4: gerente §4.** Em "Pedido explícito já é o aval", acrescentar aos exemplos `"apaga a nota X"` e `"desfaz a última triagem"`. Releia `remover.md`, `desfazer.md` e o §4 juntos: nenhum dos três manda perguntar onde outro manda seguir. A linha do §7 "Nenhuma exceção dispensa a parada para apagar nota" continua: ela fala de exceção aprendida, não de pedido explícito.
- [ ] **Step 5: verificar.** Todos os testes → `ALL PASS` (`test_caminhos_citados_existem` cobre as referências).
- [ ] **Step 6: commit.** `feat(butler): apagar e desfazer por pedido explícito seguem sem pergunta`

---

### Task 5: triagem com plano por grupo e "ok" do dono (M1)

**Decisão do dono antes de começar**, três perguntas:
1. "O modo padrão da triagem passa a ser: plano por grupo de até 10, aplica com o seu 'ok' e já mostra o grupo seguinte, até você mandar parar? Triar direto, sem plano, só quando você pedir no pedido ou gravar em `## Preferências`. **Recomendado: sim.**"
2. "Um 'ok' puro aplica só o que o plano marca com ✅. Descarte recomendado, união de notas e item com ❓ só entram quando você os cita ('ok, descarta 4 e 7', 'descarta as recomendadas', 'une a 5'). **Recomendado: sim** (é o seu pedido de que recomendação nunca conte como aprovação)."
3. "O formato do plano abaixo (Step 2) é o que você quer fixar? **Recomendado: sim**; mudança futura de formato vai para `## Preferências` (Tarefa 3)."

Não há teste automático: nenhum script enxerga o "ok" da conversa. A conferência é o ensaio do Step 6.

**Files:**
- Modify: `plugins/butler/skills/triagem/SKILL.md` (descrição, seções novas "Modo" e "Plano", "Fim")
- Modify: `plugins/butler/skills/triagem/references/fundir.md` ("Quando entra")
- Modify: `plugins/butler/skills/gerente/SKILL.md` (§2, linha do Lote; §4, parágrafo novo)
- Modify: `docs/como-e-um-pedido.md` (seções 3 a 6), `README.md` (linha da `triagem`)

- [ ] **Step 1: gerente §4**, parágrafo novo depois de "Pedido explícito já é o aval":
  > **Recomendação sua nunca é aval.** O "o que você faria" de uma pergunta, a proposta de uma dúvida e a recomendação de um plano só se aplicam depois de o usuário responder àquele item. Um "ok" aprova o que o plano mostrou como decidido, não o que ele mostrou como recomendação ou dúvida. Silêncio, mudança de assunto e a sua própria confiança na recomendação não aprovam nada. "Pode seguir as suas recomendações", dito pelo usuário, aprova.

  §2, linha do Lote: o exemplo "triar o Inbox" sai (fica o inventário) e a célula ganha "A triagem tem o próprio modo, com plano: veja a skill dela."
- [ ] **Step 2: `triagem/SKILL.md`.** Descrição nova (mais de 80 caracteres, exigência do teste de integridade): "Tria o Inbox de um vault do Butler pelas regras do CLAUDE.md: mostra o plano em grupos de até 10 notas, aplica com o ok do usuário e segue para o grupo seguinte. Use quando o usuário pedir "tria o Inbox", "faz a triagem", "organiza o que chegou", ou chamar `/butler:triagem`."

  A abertura deixa de dizer "Um Lote do `butler:gerente`". Entre "Preparar" e "Nota por nota", as duas seções:

  ```markdown
  ## Modo

  - **Com plano (padrão):** você mostra o plano de um grupo, espera a resposta e só então altera o vault.
  - **Direto:** só quando o pedido disser ("tria sozinho", "sem confirmar", "pode seguir direto") ou quando uma linha de `## Preferências` da nota de regras disser. Aí é um Lote do gerente: pule a seção "Plano", rode o preâmbulo uma vez e siga "Nota por nota" com a lista inteira, com as dúvidas juntas no fim.

  ## Plano

  O plano só lê: não rode o preâmbulo antes dele, para a trava não ficar presa enquanto você espera a resposta.

  1. Ordene a lista pelo caminho e numere as notas de 1 a N, uma vez só: o número de uma nota não muda entre os grupos.
  2. Pegue as próximas notas, até 10. De cada uma: `B conferir "<nota>"`, leia a nota inteira e decida o que os passos de "Nota por nota" fariam com ela, sem fazer.
  3. Mostre o grupo, sempre nesta forma:

     **Grupo <g> de <G>** (notas <a> a <b> de <N>)

     ### <n> - <Título da nota>
     - **Status:** <emoji> <o que acontece> — <o porquê, em poucas palavras>
     - **Resumo:** <uma frase>
     - **Destino:** `<pasta>/<nota>.md` (ou a lista em que vira linha, ou a nota a que se uniria)

     **Recomendação de descarte:** <n>, <n> — <o porquê de cada uma>. É só recomendação: descarto apenas as que você citar.

     Responda **ok** para aplicar o que está com ✅, ou diga o que muda.

     O status é um destes três: ✅ segue (mover, ou fichar numa lista declarada); ❓ precisa de você (destino ou dono incerto, nome já ocupado no destino, pasta que o `CLAUDE.md` não prevê, unir com a nota relacionada, achado estranho da conferência), com a pergunta e o que você faria; 🗑️ descarte recomendado (veredito "não" do garimpo). Sem nota para descartar, a linha da recomendação não aparece.
  4. Leia a resposta pelo que ela cita:
     - "ok": só as ✅, como mostradas;
     - "ok, menos a 3", "a 3 vai para <pasta>": o plano com essa troca;
     - "descarta 4 e 7", "descarta as recomendadas", "une a 5", a resposta a uma ❓: só essas, e só por terem sido citadas (gerente, seção 4: recomendação sua nunca é aval);
     - nota que a resposta não cobre continua no Inbox.
  5. Aplique o grupo como um pedido próprio: preâmbulo do gerente com o rótulo "triagem do Inbox, grupo <g>", os passos de "Nota por nota" para as notas aprovadas (relendo cada uma: se mudou desde o plano e isso muda a decisão, ela fica no Inbox com a dúvida), `B duvida` para cada ❓ que ficou sem resposta, resumo e `B fim` como na seção "Fim". O "Como desfazer" do resumo diz o rótulo do grupo.
  6. Na mesma resposta, mostre o plano do grupo seguinte, sem perguntar se continua. Pare quando a lista acabar ou o usuário mandar parar, e diga quantas notas ficaram sem triar.
  7. Se o plano mostrado não estiver mais na conversa (depois de uma compactação), mostre o grupo de novo antes de aplicar qualquer resposta.
  ```

  Em "Nota por nota": a frase de abertura vira "Para cada nota aprovada no plano (no modo direto, para cada nota da lista), sem parar entre elas:". O passo do veredito ❌ ganha: "No modo com plano, ela aparece na recomendação de descarte do grupo." Em "Fim": "No modo com plano, as perguntas do grupo já foram feitas no plano: o resumo só lista o que ficou esperando."
- [ ] **Step 3: `references/fundir.md`**, em "Quando entra": "No modo com plano, **Propor** é a linha ❓ da nota no plano do grupo (sem `B duvida`), e **Aplicar** roda no pedido do próprio grupo quando o usuário citar a nota ('une a 5'). Sem resposta, a nota fica no Inbox e a dúvida é anotada com `B duvida`. No modo direto, vale o que segue."
- [ ] **Step 4: `docs/como-e-um-pedido.md`.** Seções 3 a 6 passam a contar o caminho novo, apontando para a skill: o pedido, o plano do primeiro grupo (um exemplo curto com uma ✅, uma ❓ e uma recomendação de descarte, com nomes genéricos), o "ok", o preâmbulo e a aplicação do grupo, o resumo com o rótulo do grupo e o plano seguinte. A seção das dúvidas no fim vira uma frase sobre o modo direto.
- [ ] **Step 5: `README.md`**, linha da `triagem`: "Tria o Inbox pelas regras do vault: plano por grupo de até 10 notas, aplicado com o seu ok (inclui fichar numa lista declarada e unir a uma nota existente)".
- [ ] **Step 6: ensaio num vault de teste** (pasta temporária fora do repositório, nunca o vault real): um vault com `CLAUDE.md` mínimo, nota de regras do molde e 12 notas no Inbox (uma com veredito "não" do garimpo, uma com `relacionada`, uma de destino incerto), preparado com `butler:preparar`; abrir com `claude --plugin-dir plugins/butler` e conferir, na ordem:
  1. "tria o Inbox" mostra o grupo 1 de 2 no formato do Step 2 e **nenhum arquivo muda** (`B pedidos` não ganha pedido; `B situacao` sem trava);
  2. "ok" move só as ✅; a ❌, a `relacionada` e a incerta continuam no Inbox; o grupo 2 aparece sem pergunta;
  3. "descarta as recomendadas" apaga a ❌;
  4. "para" encerra e diz quantas ficaram;
  5. "desfaz a última triagem" aplica sem perguntar (Tarefa 4) e volta só o último grupo;
  6. "apaga a nota <título>" apaga sem "confirma?" (Tarefa 4);
  7. "quero o resumo do plano antes do status, sempre" propõe a linha em `## Preferências` e grava com o sim; nada vai para a memória (Tarefa 3);
  8. "tria o Inbox sem confirmar" roda direto, com as dúvidas no fim.

  Registre na descrição do PR o que cada item deu. Item que falhar volta ao texto da skill, não vira regra a mais.
- [ ] **Step 7: verificar.** Todos os testes → `ALL PASS`; `claude plugin validate plugins/butler`.
- [ ] **Step 8: commit.** `feat(butler): triagem com plano por grupo e ok do dono`

---

### Task 6: versão e histórico

**Files:**
- Modify: `plugins/butler/.claude-plugin/plugin.json` (`version`: a próxima minor em relação à `main` no momento do release)
- Modify: `plugins/butler/UPGRADING.md` (seção nova no topo)
- Modify: `docs/roadmap.md` (conferir que a Tarefa 2 já moveu o item do prompt; nenhum outro item do roadmap é entregue por este plano)

- [ ] **Step 1: `UPGRADING.md`**, seção `## <próxima minor> — triagem com plano e aprovação do dono`, com o PR e os itens:
  - **`triagem`:** plano por grupo de até 10 no formato fixo, aplicado com o "ok"; cada grupo é um pedido, com desfazer próprio; modo direto por pedido ou por preferência.
  - **`gerente`:** recomendação nunca é aval; "apaga a nota X" e "desfaz…" entram nos exemplos de pedido explícito; "Aprender com o uso" grava preferência de condução em `## Preferências`, nunca na memória.
  - **`remover` e `desfazer`:** seguem sem perguntar quando o pedido nomeia o alvo e não há conflito; linha do registro sai a pedido.
  - **`lib/regras.py`:** seção `## Preferências`, repassada em `regras.preferencias` do `B situacao`.
  - **`fichar` e `fundir`:** deixam de ser skills e viram referências da triagem, com o mesmo comportamento.
  - **Arquivo de atualização:** o passo sai da triagem; a conferência deixa de calar `titulo_diferente` para nota com o campo `atualiza`.

  **Ao atualizar:**
  - A triagem passa a esperar o seu "ok" a cada grupo. Quem a roda sem ninguém para responder (um serviço, um agendador) pede "tria o Inbox sem confirmar" ou grava essa preferência em `## Preferências`.
  - A nota de regras antiga continua valendo como está. A seção `## Preferências` é criada na primeira preferência que você aprovar; preferência do vault que tenha ido para a memória do Claude pode ser passada para lá a pedido.
  - Se o `CLAUDE.md` do seu vault descreve o arquivo `<nota> - atualização.md`, tire essa regra (pelo `butler:gerente`). Um arquivo desses que ainda esteja no Inbox passa a parar na conferência.
  - Quem chamava `/butler:fichar` ou `/butler:fundir` por fora: elas não existem mais; a porta é a `/butler:triagem`.
- [ ] **Step 2: versão** em `plugin.json`.
- [ ] **Step 3: verificar.** Todos os testes → `ALL PASS` (`test_versao_tem_secao_no_historico` exige a seção com "**Ao atualizar:**"); `claude plugin validate plugins/butler` e `claude plugin validate .`.
- [ ] **Step 4: commit.** `chore(butler): versão <próxima minor>`. PR para a `main`; merge só com pedido do dono.
