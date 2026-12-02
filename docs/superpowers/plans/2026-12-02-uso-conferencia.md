# Revisão do uso — conferência, links, renomear, árvore e revisão — plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** o script passa a dizer o que uma mudança deixou quebrado (apagar, fundir, mexer no Obsidian), o `renomear` termina o serviço (título, H1, pasta, subpasta vazia do Inbox), a conferência ganha quatro checagens que faltavam, e a árvore e o `CLAUDE.md` do vault deixam de ser conferidos à mão.

**Architecture:** tudo é checagem do `butler.py`, com teste. Uma função nova na `lib/conferencia.py` (`links_quebrados`, com o filtro `quebrados_por`) serve o `apagar`, o `fim`, as mudanças de fora e a linha do aviso. O `renomear` ganha o título e a pasta dentro de `lib/operacoes.py`. As skills perdem os passos que o script passa a fazer e ganham uma linha apontando para o campo novo.

**Tech Stack:** Python 3 da biblioteca padrão; testes sem pytest (`apoio.Ambiente`, `rodar_testes`), cada arquivo imprime `ALL PASS`.

**Spec:** [`docs/superpowers/specs/2026-12-02-revisao-do-uso.md`](../specs/2026-12-02-revisao-do-uso.md), itens M3, M4, M5, M9, M11, M15, N2, N3, N4.

## Global Constraints

- A conferência só lê e relata: nenhuma checagem nova corrige nada. As duas escritas novas são do `renomear` (o `title` e o H1 da própria nota renomeada, só quando são exatamente o nome antigo) e a retirada de subpasta **vazia** do Inbox.
- Todo achado novo tem `codigo` estável e passa por `calado()` (exceção aprendida).
- Nenhum campo novo quebra quem lê os antigos: os JSON só ganham chaves. Um `estado.json` sem as chaves novas de `avisos` continua legível (`.get`).
- O script nunca imprime o valor de um dado sensível; os campos novos trazem só caminho de nota, alvo de link e número de linha.
- Teste primeiro: cada teste novo falha antes da mudança. Rodar a suíte inteira antes de cada commit:
  `for t in plugins/butler/hooks/tests/test_*.py plugins/butler/skills/*/tests/test_*.py; do sh plugins/butler/hooks/python.sh "$t"; done` (todo arquivo termina em `ALL PASS`) e `claude plugin validate plugins/butler`.
- Fonte única: o comportamento vai para a docstring do arquivo (`butler.py`, `lib/conferencia.py`, `lib/operacoes.py`) na mesma tarefa que o muda; as skills ganham uma linha.
- Nada de um vault específico em `plugins/butler/` (nem nos testes: nomes de nota inventados). Português do Brasil, UTF-8, LF, sem datas no texto.
- Versão: **próxima minor**. Nunca `git commit --no-verify`. Merge e instalação só com pedido do dono.
- Branch: `feat/uso-conferencia`, a partir da `main`.

## Review Focus

1. **`renomear` trocando título que não era o nome antigo** (título com `:` ou outro caractere que o Windows proíbe no nome): só troca com igualdade exata; o teste da Task 5 cobre o caso que fica como está.
2. **`title` novo que o YAML lê errado** (`Nota #1` vira `Nota`): a Task 5 põe aspas quando o nome novo precisa.
3. **Subpasta do Inbox tirada com arquivo dentro, ou o próprio Inbox tirado:** só `os.rmdir` (falha em pasta não vazia), nunca acima da pasta do Inbox (Task 7).
4. **`renomear` de pasta deixando o histórico com nota sumida** quando um arquivo do destino é recusado (binário, dado sensível): a saída do caminho antigo só é gravada junto com a entrada do novo (Task 6).
5. **`fim` e `apagar` avisam, nunca recusam:** os campos novos não mudam código de saída nem parada.
6. **Aviso do início mais lento:** a varredura de links das mudanças de fora só roda quando há mudança de fora (Task 4); a contagem da Task 10 roda em toda sessão e só entra depois da medição.
7. **`updated_parado` com alarme falso:** só acusa nota que difere do último ponto com o `updated` igual ao dele e diferente de hoje (Task 2).
8. **Ruído do `claude_md`:** trecho em código que é exemplo ou marcador (`<nota>`, `*.md`, `sim/não`) não entra (Task 8).

## Itens descartados na conferência

Nenhum: os nove itens foram conferidos no código da 0.12.1 e valem. Três vêm com o recorte ajustado pelo que o código mostrou:

- **M9, `source` trocado:** o script não sabe qual link era o certo. O que ele confere é o sintoma que apareceu no vault: duas notas com o mesmo link em `source`, que hoje só o `revisar` acusa (`possiveis_duplicatas`). Passa a ser achado do toque (`source_repetido`). Conferir o `source` contra o `resultado.json` do lote é do plano `garimpo`, não deste.
- **M9, `updated` parado:** comparar com a data do arquivo no disco acusaria toda nota que o `renomear`, o desfazer ou o sincronizador regravou. A checagem compara com o último ponto e por isso só pega a nota mudada e ainda sem ponto, que é a hora em que dá para corrigir. As notas que já estão paradas no histórico não aparecem; acertá-las é um pedido à parte no vault.
- **M9, trilha de garimpo:** o script acusa os rótulos que o próprio `garimpo` escreve ("Vale investigar?", "Confiança geral", as etiquetas, "na data da pesquisa"). Parágrafo que narra o vídeo e "(não confirmado)" solto continuam com a `redigir`.

**Fora deste plano, para o dono saber:** o item "Achados da revisão como checagens uniformes" (Em espera) volta "quando entrar o próximo achado da revisão", e a Task 8 acrescenta um. O plano não faz essa reorganização (nenhum item a pede); o sinal fica registrado no roadmap pela Task 12.

**Dependência entre planos:** se o plano `mecanica` (S3, o `ponto` roda a conferência) entrar antes, o `ponto` chama `conferencia.conferir(..., antes=<versão do último ponto, lida antes de gravar>)` para o `updated_parado` da Task 2 valer nele. Se entrar depois, é ele que passa o `antes`.

---

### Task 1: três checagens no toque — YAML com escape inválido, `source` repetido, trilha de garimpo (M9)

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/notas.py` (`frontmatter`)
- Modify: `plugins/butler/skills/gerente/lib/conferencia.py` (docstring, `conferir`, `_duplicatas`, `revisar`)
- Modify: `plugins/butler/skills/gerente/butler.py` (`cmd_conferir`)
- Modify: `plugins/butler/skills/gerente/references/revisar.md` (lista de códigos do passo 1)
- Test: `plugins/butler/skills/gerente/tests/test_conferencia.py`

**Interfaces:**
- `notas.frontmatter(texto)` devolve erro `linha N do frontmatter: \X não é escape válido entre aspas duplas (use aspas simples)` quando um valor começa com `"` e tem `\` seguido de caractere fora de ``0abtnvfre "/\N_LPxuU``. O achado continua `frontmatter_invalido`.
- `conferencia.fontes(vault, lista)` → `{url em minúsculas sem / final: [notas]}`, só `source` que começa com `http`. Sai de dentro do `_duplicatas`, que passa a usá-la.
- `conferencia.conferir(vault, relativo, regras, nomes=None, bases=None, fontes=None)`: `fontes=None` é calculado só se a nota tiver `source` http.
- Achado `source_repetido`: `{"codigo", "mensagem", "outras": [notas]}`.
- Achado `trilha_de_garimpo`: `{"codigo", "mensagem", "linha": N}` (a primeira linha que casa), só em `.md` fora da pasta do Inbox, fora de código. Padrão (sem diferenciar maiúsculas): `vale investigar\?|confiança geral|confiança\W{0,4}(alta|média|baixa)\b|só a fonte original diz|não verificado|na data da pesquisa`.

- [ ] **Step 1: Escrever os testes que falham** (em `test_conferencia.py`)

```python
def test_escape_invalido_entre_aspas_duplas_e_frontmatter_invalido():
    amb = Ambiente()
    try:
        amb.escrever("Inbox/Caminho.md", nota("Caminho", extra='origem: "C:\\Tools\\x"\n'))
        assert achados(amb, "Inbox/Caminho.md") == ["frontmatter_invalido"]
        amb.escrever("Inbox/Simples.md", nota("Simples", extra="origem: 'C:\\Tools\\x'\n"))
        amb.escrever("Inbox/Valido.md", nota("Valido", extra='origem: "a\\nb \\"c\\" C:\\\\Tools"\n'))
        assert achados(amb, "Inbox/Simples.md") == [] and achados(amb, "Inbox/Valido.md") == []
    finally:
        amb.fechar()


def test_source_repetido_em_outra_nota():
    amb = Ambiente()
    try:
        fonte = "source: teste\n"
        amb.escrever("Inbox/A.md", nota("A").replace(fonte, "source: https://exemplo.com/p/ABC/\n"))
        amb.escrever("Inbox/B.md", nota("B").replace(fonte, "source: https://exemplo.com/p/abc\n"))
        amb.escrever("Inbox/C.md", nota("C").replace(fonte, "source: https://exemplo.com/p/XYZ\n"))
        resposta = amb.rodar("conferir", "Inbox/A.md", "Inbox/C.md")["notas"]
        assert [(a["codigo"], a["outras"]) for a in resposta[0]["achados"]] == [("source_repetido", ["Inbox/B.md"])]
        assert resposta[1]["achados"] == []
    finally:
        amb.fechar()


def test_trilha_de_garimpo_so_fora_do_inbox_e_a_excecao_cala():
    amb = Ambiente()
    try:
        corpo = "Texto.\n\n`Vale investigar?` num exemplo\n\n**Confiança geral:** média"
        amb.escrever("Inbox/Garimpada.md", nota("Garimpada", corpo))
        amb.escrever("Casa/Triada.md", nota("Triada", corpo))
        amb.escrever("Casa/Limpa.md", nota("Limpa", "A confiança do time subiu."))
        assert achados(amb, "Inbox/Garimpada.md") == [] and achados(amb, "Casa/Limpa.md") == []
        achado = amb.rodar("conferir", "Casa/Triada.md")["notas"][0]["achados"]
        assert [a["codigo"] for a in achado] == ["trilha_de_garimpo"]
        assert amb.ler("Casa/Triada.md").splitlines()[achado[0]["linha"] - 1].startswith("**Confiança geral")
        amb.escrever("Sistema/Regras do Butler.md", REGRAS.replace(
            "## Liberações", "- `Casa/Triada.md` `trilha_de_garimpo` — citação\n\n## Liberações"))
        assert achados(amb, "Casa/Triada.md") == []
    finally:
        amb.fechar()
```

(`REGRAS` vem de `apoio`; acrescente ao `import` do arquivo se faltar.)

- [ ] **Step 2: Rodar e ver falhar**

Run: `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_conferencia.py`
Expected: `FAIL` nos três testes novos, os antigos `ok`.

- [ ] **Step 3: Implementar**
  - `notas.frontmatter`: antes do `strip("\"'")`, se `valor.strip()` começa com `"`: tirar primeiro as barras em par (`resto = valor.replace("\\\\", "")`, para a segunda barra de `C:\\Tools` não contar como escape de `T`) e, se `re.search(r'\\(?![0abtnvfre "/N_LPxuU])', resto)`, devolver `(campos, erro)`.
  - `conferencia.fontes` extraída do laço do `_duplicatas` (mesma normalização: `rstrip("/").lower()`); `_duplicatas(vault, lista, fontes)` e `revisar` calculam uma vez e repassam ao `conferir`.
  - `conferir`: depois do `titulo_diferente`, o `source_repetido` (outras notas com a mesma fonte, menos a própria); depois do `sem_veja_tambem`, a `trilha_de_garimpo` quando o caminho não começa com `<inbox>/` (`regras.caminho("inbox")`, padrão `Inbox`), usando `notas.em_codigo` para pular código.
  - `cmd_conferir`: calcular `fontes` uma vez e repassar.
  - Docstring da `conferencia.py`: três itens novos na lista de `conferir` (o `frontmatter_invalido` ganha "ou tem escape inválido entre aspas duplas"). `references/revisar.md`, passo 1: acrescentar `source_repetido` e `trilha_de_garimpo` à lista de códigos de `notas`.

- [ ] **Step 4: Rodar a suíte inteira**

Run: o laço de testes das Global Constraints.
Expected: `ALL PASS` em todos os arquivos.

- [ ] **Step 5: Commit**

```bash
git add plugins/butler/skills/gerente
git commit -m "feat(butler): conferência acusa escape inválido no YAML, source repetido e trilha de garimpo"
```

---

### Task 2: `updated_parado` — a nota mudou desde o último ponto e o `updated` não (M9)

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/conferencia.py` (docstring, `conferir`)
- Modify: `plugins/butler/skills/gerente/butler.py` (`cmd_conferir`)
- Modify: `plugins/butler/skills/gerente/references/revisar.md` (lista de códigos)
- Test: `plugins/butler/skills/gerente/tests/test_conferencia.py`

**Interfaces:**
- `conferir(..., antes=None)`: `antes` é o conteúdo (bytes) da nota no último ponto, ou `None`. Achado `updated_parado` quando: a nota tem `updated`; `antes` existe e difere do arquivo; o `updated` do `antes` é igual ao atual; e o valor não é a data de hoje (`datetime.date.today().isoformat()`).
- `cmd_conferir` passa `antes=ctx.hist.conteudo("HEAD", caminho)` quando `ctx.git_ok`; o `revisar` não passa (`# shortcut: a revisão não acusa updated_parado; passar o HEAD de cada nota se o dono pedir`).

- [ ] **Step 1: Escrever o teste que falha** (acrescente `import datetime` ao arquivo se faltar)

```python
def test_updated_parado_so_quando_a_nota_mudou_desde_o_ultimo_ponto():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Fogão.md", nota("Fogão", "- 4 bocas"))
        amb.preparar()
        assert achados(amb, "Casa/Fogão.md") == []  # igual ao último ponto
        amb.escrever("Casa/Fogão.md", nota("Fogão", "- 5 bocas"))
        assert achados(amb, "Casa/Fogão.md") == ["updated_parado"]
        hoje = datetime.date.today().isoformat()
        amb.escrever("Casa/Fogão.md", nota("Fogão", "- 5 bocas").replace("updated: 2026-01-01", f"updated: {hoje}"))
        assert achados(amb, "Casa/Fogão.md") == []
        amb.escrever("Casa/Nova.md", nota("Nova"))  # o histórico não a tem
        assert achados(amb, "Casa/Nova.md") == []
    finally:
        amb.fechar()
```

- [ ] **Step 2: Rodar e ver falhar** — `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_conferencia.py` → `FAIL test_updated_parado_so_quando_a_nota_mudou_desde_o_ultimo_ponto`.
- [ ] **Step 3: Implementar** como nas Interfaces; docstring da `conferencia.py` ganha o item e diz que ele depende do histórico; `revisar.md` não lista o código (a revisão não o devolve).
- [ ] **Step 4: Rodar a suíte inteira** → `ALL PASS`.
- [ ] **Step 5: Commit** — `git commit -m "feat(butler): conferência acusa updated parado em nota mudada desde o último ponto"`

---

### Task 3: `apagar` diz quem apontava para a nota e o `fim` avisa link quebrado novo (M3)

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/conferencia.py` (duas funções novas, docstring)
- Modify: `plugins/butler/skills/gerente/butler.py` (docstring de `apagar` e `fim`, `cmd_apagar`, `cmd_fim`)
- Modify: `plugins/butler/skills/gerente/SKILL.md` (seção 6, itens "Apagar uma nota" e "Resumo")
- Modify: `plugins/butler/skills/gerente/references/remover.md` (passos 2 e 6)
- Test: `plugins/butler/skills/gerente/tests/test_apagar.py`, `plugins/butler/skills/gerente/tests/test_fim_e_duvidas.py`

**Interfaces:**

```python
def links_quebrados(vault, regras, lista=None):
    """Todo wikilink do vault que não aponta para nada: [{"arquivo", "alvo"}], sem as notas em que uma exceção
    aprendida cala o `link_quebrado`. O `CLAUDE.md` não é nota."""

def quebrados_por(vault, regras, tocados=(), removidos=()):
    """Os links quebrados que uma mudança deixou: os das notas `tocados` e os que apontavam para um dos `removidos`."""
    sumidos = notas.indice(removidos)
    return [q for q in links_quebrados(vault, regras)
            if q["arquivo"] in tocados or notas.link_existe(q["alvo"], sumidos)]
```

- `apagar` devolve `apontam: [{"arquivo", "alvo"}]` = `quebrados_por(removidos=apagados)`, calculado depois de apagar (link para nota homônima que continua existindo não entra).
- `fim` devolve `links_quebrados_novos`: com `ctx.git_ok`, os arquivos dos pontos do pedido (`operacoes.commits_do_pedido` + `hist.arquivos_do_commit`), separados em os que existem (`tocados`) e os que não existem (`removidos`); sem histórico, `[]`. Não muda o código de saída.

- [ ] **Step 1: Escrever os testes que falham**

Em `test_apagar.py`:

```python
def test_apagar_devolve_quem_apontava_para_a_nota():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Velha.md", nota("Velha"))
        amb.escrever("Casa/Cita.md", nota("Cita", "Ver [[Velha|a velha]] e [[Geladeira]].", links=("Velha", "Início")))
        amb.preparar()
        token = amb.inicio("remove")["token"]
        resposta = amb.rodar("apagar", "--token", token, "--rotulo", "remove", "--fora-do-inbox", "Casa/Velha.md")
        assert resposta["apontam"] == [{"arquivo": "Casa/Cita.md", "alvo": "Velha"}]
        fim = amb.rodar("fim", "--token", token)
        assert fim["ok"] and fim["links_quebrados_novos"] == [{"arquivo": "Casa/Cita.md", "alvo": "Velha"}]
    finally:
        amb.fechar()
```

Em `test_fim_e_duvidas.py`:

```python
def test_fim_avisa_so_o_link_quebrado_que_o_pedido_deixou():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Antiga.md", nota("Antiga", links=("Nunca existiu",)))  # já estava quebrado: não é do pedido
        amb.preparar()
        token = amb.inicio("anota")["token"]
        amb.escrever("Casa/Nova.md", nota("Nova", links=("Errado", "Início")))
        amb.rodar("ponto", "--token", token, "--rotulo", "anota: Nova", "Casa/Nova.md")
        assert amb.rodar("fim", "--token", token)["links_quebrados_novos"] == [{"arquivo": "Casa/Nova.md", "alvo": "Errado"}]
        token = amb.inicio("outro")["token"]
        assert amb.rodar("fim", "--token", token)["links_quebrados_novos"] == []
    finally:
        amb.fechar()
```

- [ ] **Step 2: Rodar e ver falhar** — os dois arquivos; `FAIL` com `KeyError: 'apontam'` e `KeyError: 'links_quebrados_novos'`.
- [ ] **Step 3: Implementar** as duas funções, o campo do `apagar` e o do `fim`. Docstring do `butler.py`: uma frase em `apagar` ("`apontam` lista os links que ficaram apontando para o que saiu") e uma em `fim` ("`links_quebrados_novos`: os que o pedido deixou; só avisa").
- [ ] **Step 4: Texto das skills** (o que só o modelo decide)
  - `gerente/SKILL.md`, "Apagar uma nota": acrescentar "`apontam` traz cada nota com link para a que saiu: tire esses links no mesmo pedido, como menção (`references/remover.md`, passo 6), e inclua essas notas no `B ponto`. Em nota protegida ou registro vale a regra da nota: a linha fica e o texto deixa de apontar."
  - `gerente/SKILL.md`, "Resumo": acrescentar "`links_quebrados_novos` do `fim` não vazio: diga quais são e ofereça consertar; consertar é um pedido novo."
  - `remover.md`: no passo 2, "para uma nota inteira, o `apontam` do `B apagar` é a lista dos links"; o passo 6 passa a começar por "Cada item de `apontam` sai junto (é uma menção)". O resto do passo fica.
- [ ] **Step 5: Rodar a suíte inteira** → `ALL PASS`.
- [ ] **Step 6: Commit** — `git commit -m "fix(butler): apagar devolve quem apontava e o fim avisa link quebrado novo"`

---

### Task 4: mudanças de fora dizem o que quebraram (M4)

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/operacoes.py` (docstring de "Mudanças de fora", `registrar_fora`)
- Modify: `plugins/butler/skills/gerente/butler.py` (`AVISOS`, `_linha_aviso`, docstring de `inicio`)
- Modify: `plugins/butler/skills/gerente/SKILL.md` (seção 3, item 5)
- Test: `plugins/butler/skills/gerente/tests/test_conferencia.py`

**Interfaces:**
- `registrar_fora` devolve mais duas listas de aviso, calculadas só quando `itens` não é vazio:
  - `links_quebrados: [{"arquivo", "alvo"}]` = `conferencia.quebrados_por(tocados=<novos e alterados>, removidos=<apagados>)`;
  - `titulos_diferentes: [arquivo]` = os novos e alterados `.md` com achado `titulo_diferente` em `conferencia.conferir`.
- `AVISOS` ganha `"links_quebrados"` e `"titulos_diferentes"` (é o que leva o aviso do início da sessão até o primeiro `inicio`).
- `_linha_aviso` ganha os pares `("links_quebrados", "link quebrado por fora")` e `("titulos_diferentes", "título diferente do nome")`. Nenhuma mudança em `hooks/sessao.py`: a linha vem do `aviso`.

- [ ] **Step 1: Escrever o teste que falha**

```python
def test_mudancas_de_fora_dizem_o_que_quebraram():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Fogão.md", nota("Fogão"))
        amb.preparar()
        amb.apagar("Inventários/Geladeira.md")  # o índice aponta para ela
        os.replace(amb.caminho("Casa/Fogão.md"), amb.caminho("Casa/Cooktop.md"))  # renomeada no Obsidian
        resposta = amb.rodar("aviso")
        assert "link quebrado por fora: Início.md" in resposta["linha"]
        assert "título diferente do nome: Casa/Cooktop.md" in resposta["linha"]
        fora = amb.inicio()["mudancas_de_fora"]  # o aviso já gravou o ponto: o inicio repete o que ele achou
        assert fora["links_quebrados"] == [{"arquivo": "Início.md", "alvo": "Geladeira"}]
        assert fora["titulos_diferentes"] == ["Casa/Cooktop.md"]
    finally:
        amb.fechar()
```

- [ ] **Step 2: Rodar e ver falhar** — `FAIL test_mudancas_de_fora_dizem_o_que_quebraram`.
- [ ] **Step 3: Implementar.** Em `operacoes.py`, `from . import conferencia` (não há ciclo: `conferencia` não importa `operacoes`). `test_inicio_mantem_os_avisos_que_o_aviso_gravou` (`test_revisao.py`) já cobre o transporte pelo `estado.json`.
- [ ] **Step 4: Texto.** `gerente/SKILL.md`, seção 3, item 5, duas linhas:
  - "`links_quebrados`: link que ficou sem destino por uma mudança de fora (nota apagada ou renomeada no Obsidian). Diga quais e ofereça consertar neste pedido; não conserte sem o sim."
  - "`titulos_diferentes`: nota renomeada por fora com o `title` antigo. Acertar o `title` e o H1 segue sem perguntar quando a nota não é protegida."
- [ ] **Step 5: Rodar a suíte inteira** → `ALL PASS`.
- [ ] **Step 6: Commit** — `git commit -m "feat(butler): mudanças de fora listam link quebrado e título diferente do nome"`

---

### Task 5: `renomear` acerta o `title` e o H1 (M5)

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/operacoes.py` (docstring de "Renomear", `renomear`)
- Modify: `plugins/butler/skills/gerente/butler.py` (docstring e resposta de `renomear`)
- Modify: `plugins/butler/skills/gerente/SKILL.md` (seção 6, "Renomear ou mover uma nota")
- Test: `plugins/butler/skills/gerente/tests/test_desfazer.py`

**Interfaces:**
- `operacoes.renomear(vault, de, para)` devolve um quarto valor, `titulo` (bool): trocou `title` e/ou H1.
- Vale só quando o nome sem `.md` muda (mover de pasta não toca em nada) e a nota é UTF-8:
  - `title` do frontmatter (só dentro do bloco `---`), quando o valor, tiradas as aspas, é **exatamente** o nome antigo; as aspas que havia ficam. Sem aspas e com o nome novo casando `^[\[{&*!|>'"%@`-]| #|: `, o valor novo vai entre aspas duplas.
  - o primeiro `# <nome antigo>` fora de código vira `# <nome novo>`.
- Resposta do `renomear`: `titulo_atualizado: true|false`. O texto novo entra no mesmo ponto (o `para` já está na lista).

- [ ] **Step 1: Escrever os testes que falham**

```python
def test_renomear_acerta_title_e_h1_iguais_ao_nome_antigo():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Dois pontos.md", nota("Dois: pontos"))  # o title não é o nome: fica
        amb.escrever("Casa/Fogão.md", nota("Fogão", "```\n# Fogão\n```"))
        amb.preparar()
        token = amb.inicio("renomeia")["token"]
        resposta = amb.rodar("renomear", "--token", token, "Casa/Fogão.md", "Casa/Cooktop #1.md")
        texto = amb.ler("Casa/Cooktop #1.md")
        assert resposta["titulo_atualizado"] is True
        assert 'title: "Cooktop #1"\n' in texto and "\n# Cooktop #1\n" in texto
        assert "```\n# Fogão\n```" in texto  # dentro de código fica
        assert amb.git("status", "--porcelain").strip() == ""  # tudo no ponto do renomear
        resposta = amb.rodar("renomear", "--token", token, "Casa/Dois pontos.md", "Casa/Pontos.md")
        assert resposta["titulo_atualizado"] is False and "title: Dois: pontos\n" in amb.ler("Casa/Pontos.md")
        resposta = amb.rodar("renomear", "--token", token, "Casa/Pontos.md", "Inbox/Pontos.md")  # só mudou de pasta
        assert resposta["titulo_atualizado"] is False
    finally:
        amb.fechar()
```

- [ ] **Step 2: Rodar e ver falhar** — `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_desfazer.py` → `FAIL` com `KeyError: 'titulo_atualizado'`.
- [ ] **Step 3: Implementar.** No laço que já lê todas as notas, guardar o texto da nota `de`; depois do laço, aplicar a troca sobre `novos.get(para, <texto de de>)` e gravar em `novos[para]` se mudou. `cmd_renomear` desempacota o quarto valor. Conferir os outros chamadores de `operacoes.renomear` (`grep -rn "operacoes.renomear\|\.renomear(" plugins/butler`) e acertá-los.
- [ ] **Step 4: Texto.** `gerente/SKILL.md`, "Renomear ou mover uma nota": trocar "Ele não mexe no conteúdo da nota: se o nome mudou, atualize o título no frontmatter, a nota índice e…" por "Se o nome mudou, ele acerta o `title` e o H1 que eram o nome antigo (`titulo_atualizado`); um título diferente do nome fica como estava, para você decidir. A nota índice e, se a nota é destino de uma linha do registro de links, o destino da linha continuam com você; grave-os com `B ponto`."
- [ ] **Step 5: Rodar a suíte inteira** → `ALL PASS` (se um teste antigo de `renomear` comparar o texto inteiro da nota renomeada, acerte a expectativa para o título novo).
- [ ] **Step 6: Commit** — `git commit -m "feat(butler): renomear acerta o title e o H1 que eram o nome antigo"`

---

### Task 6: `renomear` aceita pasta (M5)

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/operacoes.py` (docstring, função nova `renomear_pasta`)
- Modify: `plugins/butler/skills/gerente/butler.py` (docstring de `renomear`, `cmd_renomear`)
- Modify: `plugins/butler/skills/gerente/SKILL.md` (mesma linha da Task 5: uma frase)
- Test: `plugins/butler/skills/gerente/tests/test_desfazer.py`

**Interfaces:**

```python
def renomear_pasta(vault, de, para):
    """Move a pasta inteira e reescreve os wikilinks com caminho (`[[de/Nota]]` vira `[[para/Nota]]`). Link só com
    o nome continua valendo, porque os nomes não mudam. Recusa quando `para` já existe ou fica dentro de `de`.
    Devolve (movidos, tocadas, ilegiveis): `movidos` é a lista de (caminho antigo, caminho novo) de cada arquivo."""
```

- Como o `renomear` de nota: lê tudo e calcula os textos novos antes de mover; `os.rename` da pasta (um passo só); depois grava os textos, com o caminho das notas de dentro já no lugar novo.
- `cmd_renomear`: `DE` que é pasta vai por aqui. Ponto único, rótulo `renomeia a pasta <de> para <para>`, com os caminhos antigos, os novos e as notas tocadas; um arquivo novo recusado pelo filtro (binário, dado sensível) tira o caminho antigo dele da gravação, como já é feito para uma nota.
- Resposta: `de`, `para`, `movidos: [{"de", "para"}]`, `links_atualizados`, `links_nao_conferidos`, `ponto`, `recusados`, `historico_ok`, `links_markdown`.
- Fora do escopo: fundir uma pasta em outra que já existe (recusa com "`<para>` já existe").

- [ ] **Step 1: Escrever o teste que falha**

```python
def test_renomear_pasta_leva_as_notas_e_os_links_com_caminho():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Cozinha/Fogão.md", nota("Fogão"))
        amb.escrever("Casa/Cita.md", nota("Cita", "[[Casa/Cozinha/Fogão|o fogão]] e [[Fogão]]"))
        amb.preparar()
        inicio = amb.inicio("reforma")
        amb.rodar("renomear", "--token", inicio["token"], "Casa", "Inventários", esperado=2)  # já existe
        resposta = amb.rodar("renomear", "--token", inicio["token"], "Casa", "Lar")
        assert {"de": "Casa/Cozinha/Fogão.md", "para": "Lar/Cozinha/Fogão.md"} in resposta["movidos"]
        assert resposta["links_atualizados"] == ["Lar/Cita.md"]
        assert "[[Lar/Cozinha/Fogão|o fogão]] e [[Fogão]]" in amb.ler("Lar/Cita.md")
        assert not amb.existe("Casa") and amb.git("status", "--porcelain").strip() == ""
        amb.rodar("fim", "--token", inicio["token"])
        token = amb.inicio("desfaz")["token"]
        amb.rodar("desfazer", "--token", token, "--pedido", inicio["pedido"], "--aplicar")
        assert amb.existe("Casa/Cozinha/Fogão.md") and not amb.existe("Lar/Cita.md")
    finally:
        amb.fechar()
```

- [ ] **Step 2: Rodar e ver falhar** — `FAIL` (hoje `Casa não existe`, saída 2 na segunda chamada).
- [ ] **Step 3: Implementar** como nas Interfaces. `SKILL.md`: acrescentar à linha do renomear "`<de>` pode ser uma pasta: move tudo de uma vez (`movidos`) e recusa se o destino já existe. Caminho de pasta citado em texto (no `CLAUDE.md`, na nota de regras) não é link: acerte à mão; o `revisar` acusa o que sobrar."
- [ ] **Step 4: Rodar a suíte inteira** → `ALL PASS`.
- [ ] **Step 5: Commit** — `git commit -m "feat(butler): renomear aceita pasta"`

---

### Task 7: subpasta vazia do Inbox sai junto com a última nota (M15)

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/operacoes.py` (função nova; trocar o comentário "a pasta de origem fica, mesmo vazia" do `renomear`)
- Modify: `plugins/butler/skills/gerente/butler.py` (docstring de `renomear` e `apagar`, `cmd_renomear`, `cmd_apagar`)
- Modify: `plugins/butler/skills/triagem/SKILL.md` (passo 9), `plugins/butler/skills/gerente/SKILL.md` (frase "A pasta de origem fica, mesmo vazia")
- Test: `plugins/butler/skills/gerente/tests/test_apagar.py`

**Interfaces:**

```python
def tirar_vazias_do_inbox(vault, pasta, inbox):
    """Tira `pasta` (relativa) e as de cima enquanto estiverem vazias e abaixo do Inbox; nunca o Inbox. Só `os.rmdir`:
    pasta com qualquer arquivo, ou presa pelo sincronizador, fica. Devolve as que saíram."""
```

- `renomear` (nota) e `apagar` chamam com a pasta de origem de cada arquivo e devolvem `pastas_removidas: [..]`.
- Pasta vazia fora do Inbox continua como está: tirá-la é decisão do `CLAUDE.md` do vault.

- [ ] **Step 1: Escrever o teste que falha**

```python
def test_subpasta_vazia_do_inbox_sai_com_a_ultima_nota():
    amb = Ambiente()
    try:
        amb.escrever("Inbox/Lazer/Filme.md", nota("Filme"))
        amb.escrever("Inbox/Casa/Obra/Tinta.md", nota("Tinta"))
        amb.escrever("Inbox/Casa/Piso.md", nota("Piso"))
        amb.escrever("Sala/Única.md", nota("Única"))
        amb.preparar()
        inicio = amb.inicio("triagem")
        token = inicio["token"]
        resposta = amb.rodar("renomear", "--token", token, "Inbox/Lazer/Filme.md", "Sala/Filme.md")
        assert resposta["pastas_removidas"] == ["Inbox/Lazer"] and amb.existe("Inbox")
        resposta = amb.rodar("apagar", "--token", token, "--rotulo", "x", "Inbox/Casa/Obra/Tinta.md")
        assert resposta["pastas_removidas"] == ["Inbox/Casa/Obra"] and amb.existe("Inbox/Casa/Piso.md")
        amb.rodar("renomear", "--token", token, "Sala/Única.md", "Inbox/Única.md")
        amb.rodar("renomear", "--token", token, "Sala/Filme.md", "Inbox/Filme.md")
        assert amb.existe("Sala")  # fora do Inbox a pasta vazia fica
        amb.rodar("fim", "--token", token)
        token = amb.inicio("desfaz")["token"]
        amb.rodar("desfazer", "--token", token, "--pedido", inicio["pedido"], "--aplicar")
        assert amb.existe("Inbox/Lazer/Filme.md") and amb.existe("Inbox/Casa/Obra/Tinta.md")
    finally:
        amb.fechar()
```

- [ ] **Step 2: Rodar e ver falhar** — `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_apagar.py` → `FAIL` com `KeyError: 'pastas_removidas'`.
- [ ] **Step 3: Implementar.** `test_renomear_e_desfazer_nao_apagam_o_inbox` (`test_revisao_final.py`) continua valendo: é a garantia de que o Inbox fica.
- [ ] **Step 4: Texto.**
  - `triagem/SKILL.md`, passo 9, vira: "Pasta que ficou vazia depois de mover: sai, se o `CLAUDE.md` mandar. Subpasta do Inbox que ficou vazia já saiu pelo `renomear` ou pelo `apagar` (`pastas_removidas`); se sobrou alguma (arquivo preso pelo sincronizador), diga no resumo."
  - `gerente/SKILL.md`: "A pasta de origem fica, mesmo vazia: se o `CLAUDE.md` mandar tirar pasta vazia, tire-a (nunca o Inbox)" vira "Subpasta do Inbox que ficou vazia sai sozinha (`pastas_removidas`). Fora do Inbox a pasta de origem fica: se o `CLAUDE.md` mandar tirar pasta vazia, tire-a".
  - Docstring do `butler.py`: em `apagar`, "A pasta fica, mesmo vazia" vira "Subpasta do Inbox que ficou vazia sai junto (`pastas_removidas`); as outras ficam."; a mesma frase em `renomear`.
- [ ] **Step 5: Rodar a suíte inteira** → `ALL PASS`.
- [ ] **Step 6: Commit** — `git commit -m "fix(butler): subpasta vazia do Inbox sai com a última nota"`

---

### Task 8: `revisar` confere o `CLAUDE.md` do vault contra a árvore (M11)

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/conferencia.py` (docstring de `revisar`, função nova, `revisar`)
- Modify: `plugins/butler/skills/gerente/butler.py` (docstring de `revisar`)
- Modify: `plugins/butler/skills/gerente/references/revisar.md` (passo 1 ganha o campo; o item "pastas fora do previsto" do passo 2 sai)
- Test: `plugins/butler/skills/gerente/tests/test_revisar_estrutura.py`

**Interfaces:**
- `revisar` devolve `claude_md`: `None` sem `CLAUDE.md` na raiz, ou `{"pastas_nao_citadas": [...], "caminhos_inexistentes": [...]}`.
- `pastas_nao_citadas`: cada pasta da `arvore` (menos a raiz, o Inbox e o que fica abaixo dele) cujo caminho inteiro e cujo último nome não aparecem no texto do `CLAUDE.md` (sem diferenciar maiúsculas). Calável com o código `pasta_nao_citada` (o glob casa o caminho da pasta).
- `caminhos_inexistentes`: os wikilinks do `CLAUDE.md` sem destino (como `[[alvo]]`) e os trechos entre crases, fora de bloco cercado, que parecem caminho e não existem. Parece caminho: termina em extensão (`\.[A-Za-z0-9]{2,5}$`), ou tem `/` e o primeiro pedaço é uma pasta de primeiro nível do vault. Não entra: trecho com `<`, `>`, `*`, `{`, `}` ou `|`, e o que começa com `http`, `~`, `/`, `.`, `-` ou letra de unidade (`C:`). Existe: `notas.grafia_no_disco` acha o caminho (arquivo ou pasta), ou, sem `/`, algum arquivo do vault tem esse nome. Calável com `caminho_inexistente` (o glob casa o texto citado).

- [ ] **Step 1: Escrever o teste que falha**

```python
def test_revisar_confere_o_claude_md_contra_a_arvore():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Cozinha/Fogão.md", nota("Fogão"))
        amb.escrever("Inbox/Lote/Nova.md", nota("Nova"))
        amb.escrever("CLAUDE.md", "# Regras\n\nPastas: `Veículo/`, `Inventários`, `Sistema` e `Casa`. Chega em `Inbox`.\n\n"
                     "Ver `Casa/Forno.md`, `Lista velha.json`, `Geladeira.md`, `Sistema/Regras do Butler.md`, "
                     "[[Sumiu]] e [[Início]].\n\nExemplos: `<nota> - cópia.md`, `Anexos/*.png`, `sim/não`, `type: x`.\n\n"
                     "```\n`Casa/Em bloco.md`\n```\n")
        relatorio = amb.rodar("revisar")["claude_md"]
        assert relatorio["pastas_nao_citadas"] == ["Casa/Cozinha"]
        assert relatorio["caminhos_inexistentes"] == ["Casa/Forno.md", "Lista velha.json", "[[Sumiu]]"]
        amb.escrever("Sistema/Regras do Butler.md", REGRAS.replace(
            "## Liberações", "- `Casa/Cozinha` `pasta_nao_citada` — detalhe\n\n## Liberações"))
        assert amb.rodar("revisar")["claude_md"]["pastas_nao_citadas"] == []
        amb.apagar("CLAUDE.md")
        assert amb.rodar("revisar")["claude_md"] is None
    finally:
        amb.fechar()
```

(Ordem de `caminhos_inexistentes`: os trechos em código na ordem do texto, depois os wikilinks. `REGRAS` entra no `import` de `apoio`.)

- [ ] **Step 2: Rodar e ver falhar** — `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_revisar_estrutura.py` → `FAIL` com `KeyError: 'claude_md'`.
- [ ] **Step 3: Implementar** `conferencia.claude_md(vault, regras, lista, arvore)` e a chave no `revisar`.
- [ ] **Step 4: Texto.** `revisar.md`: no passo 1, "`claude_md`: `pastas_nao_citadas` (pasta que existe e o `CLAUDE.md` não cita) e `caminhos_inexistentes` (nota, arquivo ou pasta que ele cita e não existe). Um exemplo de nome escrito no `CLAUDE.md` pode aparecer aqui: descarte, ou cale com uma exceção aprendida." No passo 2, apagar o item "**pastas fora do previsto**". No passo 3, acrescentar à lista do que "pararia": "acertar o `CLAUDE.md` (mostre o trecho proposto antes)".
- [ ] **Step 5: Rodar a suíte inteira** → `ALL PASS`.
- [ ] **Step 6: Commit** — `git commit -m "feat(butler): revisar confere o CLAUDE.md do vault contra a árvore"`

---

### Task 9: `butler.py arvore [pasta]` (N2)

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/notas.py` (`arvore`)
- Modify: `plugins/butler/skills/gerente/butler.py` (docstring, `cmd_arvore`, parser)
- Modify: `plugins/butler/skills/gerente/references/revisar.md` (passo 3), `plugins/butler/skills/consultar/SKILL.md` (uma linha)
- Test: `plugins/butler/skills/gerente/tests/test_revisar_estrutura.py`

**Interfaces:**
- `notas.arvore(vault, pasta="", nomes=False)`: como hoje, a partir de `pasta`; com `nomes=True` cada item ganha `nomes` (as notas sem `.md`, em ordem alfabética). O `revisar` continua chamando sem argumentos.
- `butler.py arvore [PASTA] [--notas]`: só lê, sem trava. Devolve `{"ok", "pasta", "arvore": [{"pasta", "notas"[, "nomes"]}], "total": <soma>, "texto": "<bloco pronto>"}`. `texto`: uma pasta por linha, com dois espaços de recuo por nível, `Nome/ (N)`; com `--notas`, as notas embaixo da pasta, sem `.md`. Pasta que não existe ou sai do vault (`..`): saída 2 com `erro`.

- [ ] **Step 1: Escrever o teste que falha**

```python
def test_arvore_de_uma_pasta_com_contagem_e_nomes():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Cozinha/Fogão.md", nota("Fogão"))
        amb.escrever("Casa/Cozinha/Air fryer.md", nota("Air fryer"))
        amb.escrever("Casa/Sala.md", nota("Sala"))
        resposta = amb.rodar("arvore", "Casa", "--notas")
        assert resposta["total"] == 3
        assert resposta["arvore"] == [{"pasta": "Casa", "notas": 1, "nomes": ["Sala"]},
                                      {"pasta": "Casa/Cozinha", "notas": 2, "nomes": ["Air fryer", "Fogão"]}]
        assert resposta["texto"] == "Casa/ (1)\n  Sala\n  Cozinha/ (2)\n    Air fryer\n    Fogão"
        inteira = amb.rodar("arvore")
        assert "nomes" not in inteira["arvore"][0] and "Inventários/ (1)" in inteira["texto"]
        assert ".obsidian" not in inteira["texto"]
        amb.rodar("arvore", "Não existe", esperado=2)
        amb.rodar("arvore", "..", esperado=2)
    finally:
        amb.fechar()
```

- [ ] **Step 2: Rodar e ver falhar** — `FAIL` (o argparse sai com 2 em `arvore`, o teste espera 0).
- [ ] **Step 3: Implementar.** Na árvore do vault inteiro, a raiz não tem linha própria no `texto` (as pastas de primeiro nível ficam sem recuo; com `--notas`, as notas da raiz vêm primeiro).
- [ ] **Step 4: Texto.**
  - `revisar.md`, passo 3: "**Pedido foi a árvore**" passa a dizer: "rode `B arvore --notas` (ou `B arvore \"<pasta>\"`, sem `--notas` para só a contagem) e mostre o `texto` num bloco de código; não rode a revisão inteira nem monte a árvore à mão." O resto do passo fica para o pedido de saúde.
  - `consultar/SKILL.md`: uma linha, no formato que a skill já usa para comandos: "árvore ou contagem de notas por pasta: `butler.py arvore [pasta] [--notas]`; mostre o `texto`."
  - Docstring do `butler.py`: o subcomando `arvore`, depois de `revisar`.
- [ ] **Step 5: Rodar a suíte inteira** → `ALL PASS`.
- [ ] **Step 6: Commit** — `git commit -m "feat(butler): subcomando arvore, com contagem por pasta e nomes"`

---

### Task 10: links quebrados na linha do aviso do início (N3)

**Decisão do dono antes de começar:** "O aviso do início da sessão passa a dizer quantos links quebrados o vault tem?" Opções:
- **(a, recomendada)** contar os links quebrados de agora, sem guardar nada: `3 links quebrados em 2 notas (diga "revisa")`. Some quando são consertados ou calados por exceção aprendida. Conta só link quebrado, que foi o que cresceu sem a revisão; os outros achados (`sem_veja_tambem`) fariam a linha ficar para sempre.
- (b) "N achados novos desde a última revisão", com a contagem da última revisão guardada no `estado.json`. Mais estado, e a diferença de contagem esconde troca (dois consertados, dois novos dá zero).
- (c) não fazer: o item vai para "Recusado" no roadmap, com o motivo.

O plano segue com (a). Com (c), pule a tarefa e ajuste a Task 12.

**Files:**
- Modify: `plugins/butler/skills/gerente/butler.py` (`_linha_aviso`, docstring de `aviso`)
- Modify: `plugins/butler/hooks/sessao.py` (docstring: uma frase sobre a contagem)
- Test: `plugins/butler/skills/gerente/tests/test_conferencia.py`, `plugins/butler/hooks/tests/test_sessao.py`

**Interfaces:**
- `_linha_aviso` acrescenta, antes de "histórico ok", `N link(s) quebrado(s) em M nota(s) (diga "revisa")` quando `conferencia.links_quebrados(ctx.vault, ctx.regras)` não é vazio. Qualquer `OSError` na varredura: a parte não entra (o aviso nunca falha por ela).
- Vale também com `BUTLER_SO_LEITURA=1` (só lê).

- [ ] **Step 1: Medir antes de escrever.** Num vault sintético de 500 notas (script descartável no diretório temporário, usando `apoio.Ambiente`, 3 links por nota), medir `aviso` três vezes e anotar a mediana:

```python
# medir_aviso.py — rode com: sh plugins/butler/hooks/python.sh medir_aviso.py <caminho de skills/gerente/tests>
import sys, time
sys.path.insert(0, sys.argv[1])
from apoio import Ambiente, nota
amb = Ambiente()
for i in range(500):
    amb.escrever(f"Notas/N{i}.md", nota(f"N{i}", links=(f"N{(i + 1) % 500}", "Início", "Sumiu" if i % 50 == 0 else "Geladeira")))
amb.preparar()
tempos = []
for _ in range(3):
    t = time.perf_counter(); amb.rodar("aviso"); tempos.append(time.perf_counter() - t)
print(sorted(tempos)[1]); amb.fechar()
```

- [ ] **Step 2: Escrever os testes que falham**

Em `test_conferencia.py`:

```python
def test_aviso_conta_os_links_quebrados():
    amb = Ambiente()
    try:
        amb.preparar()
        assert "quebrado" not in amb.rodar("aviso")["linha"]
        amb.escrever("Casa/A.md", nota("A", links=("Sumiu", "Outro sumido")))
        amb.escrever("Casa/B.md", nota("B", links=("Sumiu",)))
        linha = amb.rodar("aviso", BUTLER_SO_LEITURA="1")["linha"]
        assert '3 links quebrados em 2 notas (diga "revisa")' in linha
    finally:
        amb.fechar()
```

Em `test_sessao.py`, dentro de `test_no_vault_da_o_aviso_e_a_regra_de_entrada`, escrever antes do `hook` uma nota com um link sem destino e conferir `'1 link quebrado em 1 nota' in saida["systemMessage"]`.

- [ ] **Step 3: Rodar e ver falhar**, implementar, rodar de novo.
- [ ] **Step 4: Medir depois**, com o mesmo script. **Se a mediana subir mais de 0,3 s, pare e leve os dois números ao dono** (o aviso já precisou ficar mais rápido uma vez); não entregue a tarefa sem essa resposta. Os dois números vão para a descrição do PR.
- [ ] **Step 5: Rodar a suíte inteira** → `ALL PASS`.
- [ ] **Step 6: Commit** — `git commit -m "feat(butler): aviso do início conta os links quebrados do vault"`

---

### Task 11: nota índice gerada — decisão do dono, sem código (N4)

**Decisão do dono antes de começar:** "A nota índice passa a ser gerada, e de que jeito?" O sinal do item em espera apareceu: o índice é o arquivo mais tocado do vault e ainda assim tem link quebrado. Esta tarefa só leva as duas opções ao dono; a implementação vira um plano próprio depois da resposta.

- **Opção A — Base do Obsidian (recomendada).** O `preparar` oferece um arquivo `.base` com a visão de todas as notas por pasta e `type`, e a nota índice vira uma página curta, escrita à mão, com o que o dono quer em destaque. O plugin deixa de escrever no índice a cada triagem. O que muda: a triagem, o `fichar`, o `arquivar` e o gerente perdem o passo "acrescente à nota índice"; o `fora_do_indice` do `revisar` deixa de valer para vault com Base. Custo: M. Risco: a Base só aparece dentro do Obsidian (quem lê o vault por fora, inclusive o Claude, não a vê como lista); o agrupamento é o que as propriedades das notas permitem.
- **Opção B — lista gerada pelo script.** `butler.py indice --token T` reescreve, na nota índice, só o trecho entre dois marcadores, com as notas agrupadas por pasta; o resto da nota é do dono. As skills trocam "acrescente à nota índice" por uma chamada no fim do pedido. Custo: M. Risco: os marcadores são uma marca do plugin dentro de uma nota (encosta em "nunca deixar marca de alteração nas notas"); a ordem e o agrupamento passam a ser os do script, e o formato do índice é de cada vault.
- **Não fazer:** as Tasks 3 e 4 já tiram a causa dos links quebrados do índice; o item volta para "Em espera" com um sinal novo ("o índice desanda mesmo com o `apontam` e o aviso de link quebrado").

- [ ] **Step 1:** levar a pergunta e as três saídas ao dono, com a recomendação (A) e a ressalva de que a Task 3 e a Task 4 podem bastar.
- [ ] **Step 2:** registrar a resposta no roadmap (Task 12): Backlog com a opção escolhida, ou Em espera com o sinal novo.

---

### Task 12: documentação, roadmap e versão

**Files:**
- Modify: `plugins/butler/.claude-plugin/plugin.json` (`version`: próxima minor)
- Modify: `plugins/butler/UPGRADING.md` (seção nova no topo)
- Modify: `docs/roadmap.md`
- Modify: `README.md` (linha do `butler.py`: acrescentar "árvore" à lista do que ele faz)

- [ ] **Step 1: `UPGRADING.md`.** Seção `## <próxima minor> — conferência, links e renomear, pela revisão do uso`, com um item por entrega (M3, M4, M5 título e pasta, M9 quatro achados, M11, M15, N2, N3) e o PR sem link. **Ao atualizar:**
  - a conferência pode acusar notas que antes passavam (`trilha_de_garimpo`, `source_repetido`, `frontmatter_invalido` por escape, `updated_parado`): corrija a nota ou cale com uma exceção aprendida;
  - o `renomear` passa a mudar o `title` e o H1 quando eram o nome antigo; quem acertava os dois à mão depois dele não precisa mais;
  - subpasta vazia do Inbox passa a sair sozinha;
  - o `revisar` ganha `claude_md`; o `inicio` e o aviso ganham `links_quebrados` e `titulos_diferentes`; `apagar` ganha `apontam` e `pastas_removidas`; `fim` ganha `links_quebrados_novos`. Só chaves novas: `estado.json`, nota de regras e histórico antigos continuam legíveis.
- [ ] **Step 2: `docs/roadmap.md`.**
  - "Resumo da revisão no aviso do início da sessão": sai de "Em espera" (entregue pela Task 10); com a resposta (c), vai para "Recusado" com o motivo do dono.
  - "Nota índice gerada": sai de "Em espera" conforme a Task 11 (Backlog como melhoria, com a opção escolhida, ou de volta a "Em espera" com o sinal novo).
  - "Achados da revisão como checagens uniformes": acrescentar ao fim do item "O sinal apareceu (entrou o `claude_md`); espera a decisão do dono."
- [ ] **Step 3: `plugin.json`**: subir a `version` para a próxima minor (o `test_versao_tem_secao_no_historico` exige a seção do Step 1 com o mesmo número).
- [ ] **Step 4: Verificar tudo**

Run:
```bash
for t in plugins/butler/hooks/tests/test_*.py plugins/butler/skills/*/tests/test_*.py; do sh plugins/butler/hooks/python.sh "$t"; done
claude plugin validate plugins/butler
claude plugin validate .
```
Expected: `ALL PASS` em todos os arquivos e as duas validações sem erro.

- [ ] **Step 5: Commit** — `git commit -m "chore(butler): versão <próxima minor>"`. PR a partir de `feat/uso-conferencia`; merge e instalação só com pedido do dono.
