# Revisão do uso, tema mecânica — plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** o ciclo de um pedido custa menos chamadas e menos erros de uso: o `fim` fecha um Direto sozinho, o `ponto` já devolve a conferência, o `butler.py` aceita `--vault` em qualquer posição e o resumo em JSON direto, o rótulo não leva dado sensível ao histórico, e o texto do gerente fica menor.

**Architecture:** o que um script confere vai para o `butler.py` com teste (Tarefas 1 a 5); o texto do gerente só muda para acompanhar o script e para três regras de uma linha (Tarefa 6); o que é raro sai da `SKILL.md` para `references/` (Tarefa 7). Nenhum subcomando novo, nenhum campo novo no `estado.json`, nenhuma mudança em `lib/historico.py` nem em `lib/diario.py`.

**Tech Stack:** Python 3 da biblioteca padrão (`argparse`, `shlex`), Markdown das skills. Testes sem pytest: cada arquivo roda sozinho e imprime `ALL PASS`.

**Spec:** [`docs/superpowers/specs/2026-12-02-revisao-do-uso.md`](../specs/2026-12-02-revisao-do-uso.md), itens R2, S1, S2, S3, S11, S12, M6 e M10.

## Global Constraints

- Branch `feat/uso-mecanica` a partir da `main`. Um commit por tarefa. Nunca `git commit --no-verify`. Merge, push e instalação só com pedido explícito do dono.
- Teste primeiro nas Tarefas 1 a 5: o teste novo falha antes da mudança.
- Compatibilidade: `B ponto` seguido de `B fim`, `--resumo -` e `--resumo ARQ.json` continuam funcionando como hoje. As respostas só ganham campos; nenhum campo sai. Um `estado.json` e um histórico de versões anteriores continuam legíveis.
- O script nunca imprime o valor de um dado sensível: só o tipo.
- Nada de um vault específico em `plugins/butler/` (nome de pessoa, caminho, CNPJ real). Os testes usam o CNPJ de exemplo `11.222.333/0001-81` e o CPF de exemplo `529.982.247-25`.
- Fonte única: o que cada subcomando faz mora na docstring do `butler.py`; o que conta como dado sensível, na de `lib/sensivel.py`; o gerente diz só quando usar.
- Português do Brasil, UTF-8, LF. Sem datas no texto.
- Depois de cada tarefa:
  `for t in plugins/butler/hooks/tests/test_*.py plugins/butler/skills/*/tests/test_*.py; do sh plugins/butler/hooks/python.sh "$t"; done` (todo arquivo imprime `ALL PASS`) e `claude plugin validate plugins/butler`.

## Review Focus

1. **A parada 4 muda de hora** (Tarefa 3): o achado da conferência passa a chegar depois de a nota estar gravada, não antes. A spec não marcou S3 como **Dono**, mas isso mexe no momento de uma parada; por isso a tarefa abre com a decisão. Nota protegida não depende disso: ela é reconhecida pelas regras lidas no §1, antes do toque.
2. **`fim --arquivos` gravando o que não é do pedido** (Tarefa 4): ele grava só os arquivos listados, com o mesmo filtro do `ponto`, e a checagem de `sem_ponto` roda depois, igual a hoje. O `ponto_pronto` lista tudo o que está sem ponto, inclusive o que mudou por fora: o texto do erro e o do gerente precisam continuar dizendo para tirar dali o que o pedido não tocou.
3. **Rótulo recusado antes de qualquer gravação** (Tarefa 2): a checagem roda antes de pegar a trava e antes de escrever no diário. Confira que nenhum caminho (trava ocupada, retomada) grava o rótulo antes dela.
4. **CNPJ só no rótulo** (Tarefa 2): o caso real foi um CNPJ, que `lib/sensivel.py` não trata como dado sensível (o vault guarda CNPJ em nota de propósito). O plano barra CNPJ só no rótulo e não mexe no que entra no histórico pelas notas. Tratar CNPJ como dado sensível nas notas seria decisão do dono e não está aqui.
5. **`--vault` nos dois parsers** (Tarefa 1): o subparser não pode apagar com `None` o valor dado antes do subcomando; o teste cobre as três ordens.
6. **Texto que saiu do gerente** (Tarefa 7): as duas regras que protegem (nunca forçar a trava sem um sim; nunca alterar sozinho o `CLAUDE.md` nem a nota de regras) ficam na `SKILL.md`, não só na referência.

## Conferência dos itens no código atual

| Item | Conferido em | Resultado |
|---|---|---|
| R2 | `gerente/SKILL.md` §6: o resumo com "Como desfazer" é "de todo Lote e de toda Reforma"; "No Direto, uma linha." | Vale. O texto não proíbe a frase no Direto, e o modelo a põe em tudo. |
| S1 | `butler.py`, `cmd_fim`: não recebe arquivos; `_sem_ponto` devolve só a lista | Vale. |
| S2 | `butler.py`, `main`: `--vault` só existe em `novo()` (subparsers); `cmd_fim` lê `--resumo` como `-` ou caminho | Vale. |
| S3 | `gerente/SKILL.md` §5 passo 1 (`B conferir` antes de alterar); `cmd_ponto` não chama `lib/conferencia.py` | Vale. |
| S11 | `gerente/SKILL.md` tem 21.410 bytes; item "Enxugar a skill do gerente" em "Em espera" no roadmap | Vale. |
| S12 | `gerente/SKILL.md`: define `B` e nada diz sobre não mostrá-lo | Vale. |
| M6 | `hooks/sessao.py`, `ENTRADA_GERENTE`: manda "começar pela skill", não diz que correção depois do `fim` é pedido novo; o gerente §6 diz isso só para as respostas das perguntas | Vale. |
| M10 | `cmd_inicio`, `cmd_ponto`, `cmd_apagar`: o rótulo vai direto para a trava, o diário, o `estado.json` e o commit; `lib/sensivel.py` não tem CNPJ | Vale, com a ressalva do Review Focus 4. |

**Itens descartados na conferência:** nenhum.

## Coordenação com os outros planos

- **triagem (M2)** edita "Aprender com o uso". Depois da Tarefa 7 esse texto está em `skills/gerente/references/aprender.md`.
- **triagem (R6, M1, S10)** edita o gerente §2, §4 e §6. Este plano mexe no §3, §5, §6 (itens do ponto, do resumo e do `fim`) e §7. Quem vier depois aplica sobre o texto que achar.
- **conferencia (M3, M5)** mexe no `cmd_fim` (aviso de link quebrado novo), no `apagar` e no `renomear`. A Tarefa 4 extrai `_gravar_ponto`; o aviso do M3 entra depois dele, na mesma resposta.
- **conferencia (M9)** acrescenta achados em `lib/conferencia.py`: passam a sair sozinhos na `conferencia` do `ponto`, sem mudança aqui.
- **outros (N5)** grava erros de uso no diário. O rótulo recusado da Tarefa 2 é um candidato; este plano não o grava.
- **outros (R5)** tira `garimpo` e `colhidos` do `fim`. A Tarefa 4 não toca neles.
- `triagem`, `fichar`, `fundir`, `explorar` e `redigir` ainda mandam rodar `B conferir` antes de tocar. Continua válido (o subcomando fica); tirar essas linhas é de quem editar esses arquivos.

---

### Task 1: `--vault` em qualquer posição e `--resumo` com o JSON direto (S2)

**Files:**
- Modify: `plugins/butler/skills/gerente/butler.py` (`main`, `cmd_fim`, docstring)
- Modify: `plugins/butler/skills/gerente/SKILL.md` (§6, item "Fim")
- Test: `plugins/butler/skills/gerente/tests/test_revisao.py`, `plugins/butler/skills/gerente/tests/test_fim_e_duvidas.py`

**Interfaces:**
- `butler.py [--vault PASTA] <subcomando> [--vault PASTA] ...`: os dois valem; dado nos dois lugares, vale o do subcomando.
- `fim --resumo VALOR`: `-` lê o stdin; valor que começa com `{` (depois de tirar espaços) é o próprio JSON; qualquer outro é caminho de arquivo.

- [ ] **Step 1: testes que falham.**

Em `test_revisao.py`:

```python
def test_vault_vale_antes_e_depois_do_subcomando():
    amb = Ambiente()
    try:
        for args in (("--vault", amb.vault, "situacao"), ("situacao", "--vault", amb.vault),
                     ("--vault", amb.raiz, "situacao", "--vault", amb.vault)):
            resposta = amb.rodar(*args, cwd=amb.raiz)
            assert os.path.samefile(resposta["vault"], amb.vault), args
    finally:
        amb.fechar()
```

Em `test_fim_e_duvidas.py`:

```python
def test_resumo_aceita_o_json_direto():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        amb.rodar("fim", "--token", token, "--resumo", ' {"notas": [{"acao": "criada", "para": "Inbox/X.md"}]}')
        assert amb.estado()["ultimo_pedido"]["notas"] == [{"acao": "criada", "para": "Inbox/X.md"}]
    finally:
        amb.fechar()


def test_resumo_direto_ilegivel_nao_solta_a_trava():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        resposta = amb.rodar("fim", "--token", token, "--resumo", '{"notas": [', esperado=2)
        assert "resumo ilegível" in resposta["erro"]
        assert os.path.exists(os.path.join(amb.historico, "trava.json"))
    finally:
        amb.fechar()
```

- [ ] **Step 2: rodar e ver falhar.** `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_revisao.py` → o primeiro teste sai com 2 (erro de uso do argparse); `test_fim_e_duvidas.py` → "resumo ilegível: [Errno 2] No such file or directory" no primeiro teste novo (o segundo já passa: fica como proteção).
- [ ] **Step 3: implementar.**
  - `main`: `parser.add_argument("--vault")` no parser principal; em `novo()`, `p.add_argument("--vault", default=argparse.SUPPRESS)`, para o subparser não gravar `None` por cima.
  - `cmd_fim`: na leitura do resumo, `args.resumo.lstrip().startswith("{")` usa o próprio valor como texto; o resto fica igual.
  - Docstring: linha de uso (`python butler.py [--vault PASTA] <subcomando> [--vault PASTA] [opções]`) e a assinatura do `fim` (`--resumo ARQ.json | --resumo - | --resumo '{...}'`).
- [ ] **Step 4: gerente §6, item "Fim".** Trocar "`B fim --token <token> --resumo -`, com um JSON no stdin" por: "`B fim --token <token> --resumo '<JSON>'`, com o JSON entre aspas simples; se o texto tiver apóstrofo, `--resumo -` com o JSON no stdin". O exemplo de JSON fica.
- [ ] **Step 5: verificar.** Todos os testes → `ALL PASS`.
- [ ] **Step 6: commit.** `fix(butler): --vault antes do subcomando e --resumo com o JSON direto`

---

### Task 2: o rótulo não leva dado sensível (M10)

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/sensivel.py` (função nova, docstring)
- Modify: `plugins/butler/skills/gerente/butler.py` (`cmd_inicio`, `cmd_ponto`, `cmd_apagar`, docstring)
- Test: `plugins/butler/skills/gerente/tests/test_sensivel.py`

**Interfaces:**
- `sensivel.cnpj_valido(digitos) -> bool` (14 dígitos, dois verificadores, pesos `5,4,3,2,9,8,7,6,5,4,3,2` e `6,5,4,3,2,9,8,7,6,5,4,3,2`; resto menor que 2 dá dígito 0).
- `sensivel.no_rotulo(texto) -> list[str]`: os tipos achados no rótulo, sem repetir e sem valor: os de `achar(texto)` mais `cnpj` (`00.000.000/0000-00` ou 14 dígitos seguidos, com verificadores válidos). Sem liberações: um rótulo nunca precisa do valor.
- `butler.py`: `_rotulo_limpo(rotulo)` levanta `SystemExit(saida({"ok": False, "erro": "o rótulo traz dado sensível (<tipos>): escreva o rótulo sem o valor", "rotulo_recusado": [<tipos>]}, USO))`. Chamado na primeira linha útil de `cmd_inicio` (antes de `trava.pegar` e de qualquer `diario.registrar`), `cmd_ponto` e `cmd_apagar`, e na Tarefa 4 pelo `--rotulo` do `fim`. `renomear` e `desfazer` montam o rótulo sozinhos e não passam por ele.

- [ ] **Step 1: testes que falham.** Em `test_sensivel.py`:

```python
CNPJ = "11.222.333/0001-81"


def test_rotulo_acusa_o_tipo_sem_o_valor():
    assert sensivel.no_rotulo("registra a troca de óleo") == []
    assert sensivel.no_rotulo(f"condomínio: {CNPJ}") == ["cnpj"]
    assert sensivel.no_rotulo("condomínio 11222333000181") == ["cnpj"]
    assert sensivel.no_rotulo("nota 12.345.678/0001-00") == []  # verificadores errados
    assert sensivel.no_rotulo("cadastro do CPF 529.982.247-25") == ["cpf"]
    assert sensivel.no_rotulo("wifi, senha: hunter22") == ["senha"]


def test_cnpj_numa_nota_continua_entrando_no_historico():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio()["token"]
        amb.escrever("Casa/Condomínio.md", nota("Condomínio", f"CNPJ: {CNPJ}"))
        resposta = amb.rodar("ponto", "--token", token, "--rotulo", "x", "Casa/Condomínio.md")
        assert resposta["gravados"] == ["Casa/Condomínio.md"] and resposta["recusados"] == []
    finally:
        amb.fechar()


def test_rotulo_com_dado_sensivel_e_recusado_antes_de_gravar():
    amb = Ambiente()
    try:
        amb.preparar()
        sujo = f"anota o CNPJ {CNPJ}"
        resposta = amb.rodar("inicio", "--rotulo", sujo, "--sessao", "s", esperado=2)
        assert resposta["rotulo_recusado"] == ["cnpj"] and "11.222" not in json.dumps(resposta)
        assert not os.path.exists(os.path.join(amb.historico, "trava.json"))
        assert amb.rodar("diario")["eventos"] == []
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        assert amb.rodar("ponto", "--token", token, "--rotulo", sujo, "Inbox/X.md", esperado=2)["rotulo_recusado"]
        amb.rodar("ponto", "--token", token, "--rotulo", "anota: X", "Inbox/X.md")
        assert amb.rodar("apagar", "--token", token, "--rotulo", sujo, "Inbox/X.md", esperado=2)["rotulo_recusado"]
        assert amb.existe("Inbox/X.md")
        assert "11.222" not in amb.git("log", "--format=%B")
    finally:
        amb.fechar()
```

(acrescentar `import json` e `import os` no arquivo, se faltarem.)

- [ ] **Step 2: rodar e ver falhar.** `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_sensivel.py` → `AttributeError: module 'lib.sensivel' has no attribute 'no_rotulo'`; o teste da nota com CNPJ já passa (fica como proteção: o CNPJ não entra em `PADROES`).
- [ ] **Step 3: implementar** `cnpj_valido`, `no_rotulo` e `_rotulo_limpo`, com as três chamadas.
- [ ] **Step 4: docstrings.**
  - `lib/sensivel.py`: parágrafo novo "No rótulo de um pedido (`no_rotulo`)": o rótulo vai para o histórico, a trava, o diário e o `estado.json`, então passa pelos mesmos padrões e mais o CNPJ, que só é barrado ali; em nota, CNPJ continua fora da lista de propósito. Acrescentar "CNPJ (fora do rótulo)" na linha "Fica de fora de propósito".
  - `butler.py`: uma frase no cabeçalho dos códigos de saída: "`inicio`, `ponto`, `apagar` e `fim` recusam (saída 2, `rotulo_recusado` com os tipos) um `--rotulo` com dado sensível (ver lib/sensivel.py)".
- [ ] **Step 5: verificar.** Todos os testes → `ALL PASS`.
- [ ] **Step 6: commit.** `fix(butler): rótulo com dado sensível é recusado antes de gravar`

---

### Task 3: o `ponto` devolve a conferência das notas que grava (S3)

**Decisão do dono antes de começar:** "Hoje o gerente manda rodar `B conferir` antes de alterar cada nota, e isso foi seguido em cerca de 18% dos pedidos. A proposta é o `ponto` devolver os achados das notas que acabou de gravar: a pergunta 'era para ser assim?' (parada 4) passa a vir logo depois da gravação, com o desfazer à mão, em vez de antes. Nota protegida continua reconhecida antes do toque, pela nota de regras. Pode ser assim? **Recomendado: sim.**" Com um não, faça só os Steps 1 a 3 (o campo novo não atrapalha) e deixe o §5 do gerente como está.

**Files:**
- Modify: `plugins/butler/skills/gerente/butler.py` (`cmd_ponto`, `cmd_conferir`, docstring)
- Modify: `plugins/butler/skills/gerente/SKILL.md` (§5 e §6, item "`recusados` com dado sensível")
- Test: `plugins/butler/skills/gerente/tests/test_conferencia.py`

**Interfaces:**
- `_conferencia(ctx, caminhos) -> list[dict]`: o resultado de `conferencia.conferir` para cada caminho (monta `nomes` e `bases` uma vez). `cmd_conferir` passa a usá-la.
- Resposta do `ponto`: campo novo `conferencia`, com os resultados (`arquivo`, `protegida`, `rigida`, `achados`) só das notas gravadas que ainda existem no disco e têm algum achado. Arquivo apagado, recusado ou sem achado não aparece. As exceções aprendidas calam como no `conferir`.

- [ ] **Step 1: teste que falha.** Em `test_conferencia.py`:

```python
def test_ponto_devolve_a_conferencia_das_notas_gravadas():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Velha.md", nota("Velha"))
        amb.preparar()
        token = amb.inicio()["token"]
        amb.escrever("Casa/Boa.md", nota("Boa"))
        amb.escrever("Casa/Torta.md", nota("Torta", links=("Não Existe",)))
        amb.escrever("Início.md", amb.ler("Início.md") + "- [[Boa]]\n")  # sem_veja_tambem calado nas regras
        amb.apagar("Casa/Velha.md")
        resposta = amb.rodar("ponto", "--token", token, "--rotulo", "x", "Casa/Boa.md", "Casa/Torta.md",
                             "Início.md", "Casa/Velha.md")
        assert len(resposta["gravados"]) == 4
        assert [c["arquivo"] for c in resposta["conferencia"]] == ["Casa/Torta.md"]
        assert [a["codigo"] for a in resposta["conferencia"][0]["achados"]] == ["link_quebrado"]
    finally:
        amb.fechar()
```

- [ ] **Step 2: rodar e ver falhar.** `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_conferencia.py` → `KeyError: 'conferencia'`.
- [ ] **Step 3: implementar** `_conferencia`, o campo no `cmd_ponto` e o uso no `cmd_conferir`. Docstring do `ponto`: "Devolve em `conferencia` os achados das notas gravadas (ver lib/conferencia.py), só das que têm algum." A do `conferir` passa a dizer "a mesma conferência, sem gravar: para olhar uma nota antes de tocar".
- [ ] **Step 4: gerente §5.** Título "Conferir o que tocou" e corpo, nesta ordem (os itens 3 e 4 de hoje, sobre formato rígido e formato livre, ficam palavra por palavra):
  1. Antes de alterar: pela nota de regras (seção 1), saiba se a nota é protegida ou de formato rígido; na dúvida, `B conferir "<nota>"` diz, sem gravar.
  2. Formato rígido (texto de hoje).
  3. Formato livre (texto de hoje).
  4. Confira você mesmo o frontmatter contra a regra do `CLAUDE.md` (texto de hoje).
  5. Depois de gravar, o `ponto` devolve `conferencia`: vazia, siga calado; com achado, não corrija: pergunte se era para ser assim (parada 4), mesmo que o achado já existisse antes do seu toque. Num Lote, é uma dúvida (`B duvida`). Corrigir, só depois da resposta, num ponto novo.
  - O parágrafo final ("Antes de gravar, confira se a nota mudou desde que você a leu…") fica.
  - O item 6 de hoje (`dado_sensivel`) sai daqui e se junta ao item "`recusados` com dado sensível" do §6, que passa a dizer: é a parada 5; diga a nota, o tipo e a linha, nunca o valor, pergunte se é dado sensível de verdade (seção 7) e trate a nota como sem histórico até o usuário resolver.
  - `grep -rn "seção 5" plugins/butler/skills`: a citação da `fichar` ("como todo toque do gerente (seção 5 dele)") continua certa.
- [ ] **Step 5: verificar.** Todos os testes → `ALL PASS`.
- [ ] **Step 6: commit.** `feat(butler): ponto devolve a conferência das notas gravadas`

---

### Task 4: o `fim` grava o ponto de um Direto e devolve o `ponto` pronto quando recusa (S1)

**Files:**
- Modify: `plugins/butler/skills/gerente/butler.py` (`cmd_ponto`, `cmd_fim`, `main`, docstring)
- Modify: `plugins/butler/skills/gerente/SKILL.md` (§3 item 3, §6)
- Modify: `plugins/butler/skills/pendencias/SKILL.md`, `plugins/butler/skills/novidades/SKILL.md` (as linhas "`B ponto`, `B fim`" de um pedido de uma nota só)
- Test: `plugins/butler/skills/gerente/tests/test_fim_e_duvidas.py`

**Interfaces:**
- `fim --token T [--arquivos ARQ ...] [--rotulo R] [--resumo ...] [--sem-ponto-ok]`.
  - Com `--arquivos` e histórico ok: grava antes um ponto com esses arquivos, pelo mesmo caminho do `ponto` (filtro, rótulo do ponto `R` ou, sem `--rotulo`, o rótulo do pedido). A resposta ganha `ponto`, `gravados`, `recusados` e `conferencia`, também quando sai com 6.
  - Com `--arquivos` e sem histórico: ignora os arquivos (`ponto: null`) e fecha como hoje.
  - `--rotulo` passa por `_rotulo_limpo` (Tarefa 2).
  - A checagem de `sem_ponto` roda depois do ponto, igual a hoje: o que sobrou sem ponto (arquivo não listado, ou recusado por dado sensível) sai com 6 e a trava fica.
- Saída 6: campo novo `ponto_pronto`, uma linha de argumentos para colar depois do `B`: `ponto --token <token> --rotulo '<rótulo do pedido>' '<arquivo>' ...`, montada com `shlex.join` (aspas do POSIX, que é o shell em que o `B` roda).
- `_gravar_ponto(ctx, atual, arquivos, rotulo) -> dict` (`ponto`, `gravados`, `recusados`, `conferencia`), usado por `cmd_ponto` e `cmd_fim`. `ErroGit` continua virando saída 4, sem soltar a trava.

- [ ] **Step 1: testes que falham.** Em `test_fim_e_duvidas.py` (acrescentar `import shlex`):

```python
def test_fim_com_arquivos_grava_o_ponto_e_solta():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        resposta = amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md")
        assert resposta["ok"] and resposta["ponto"] and resposta["gravados"] == ["Inbox/X.md"]
        assert resposta["pontos"] == 1 and resposta["conferencia"] == [] and resposta["sem_ponto"] == []
        assert amb.git("log", "-1", "--format=%s").strip() == "[nota] anota"
        assert amb.inicio("outro", sessao="t")["retomada"] is False
    finally:
        amb.fechar()


def test_fim_com_rotulo_proprio_para_o_ponto():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md", "--rotulo", "anota: X")
        assert amb.git("log", "-1", "--format=%s").strip() == "[nota] anota: X"
    finally:
        amb.fechar()


def test_fim_com_arquivos_ainda_recusa_o_que_ficou_sem_ponto():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        amb.escrever("Casa/Copo d'água.md", nota("Copo d'água"))
        resposta = amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md", esperado=6)
        assert resposta["gravados"] == ["Inbox/X.md"]
        assert [i["arquivo"] for i in resposta["sem_ponto"]] == ["Casa/Copo d'água.md"]
        assert os.path.exists(os.path.join(amb.historico, "trava.json"))
        pronto = shlex.split(resposta["ponto_pronto"])
        assert pronto[:5] == ["ponto", "--token", token, "--rotulo", "anota"]
        assert amb.rodar(*pronto)["gravados"] == ["Casa/Copo d'água.md"]
        assert amb.rodar("fim", "--token", token)["ok"]
    finally:
        amb.fechar()


def test_fim_com_arquivo_sensivel_nao_grava_e_nao_solta():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X", "Senha: hunter22"))
        resposta = amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md", esperado=6)
        assert resposta["ponto"] is None and resposta["recusados"][0]["motivo"] == "dado sensível"
        assert amb.rodar("fim", "--token", token, "--sem-ponto-ok")["ok"]
    finally:
        amb.fechar()


def test_fim_com_arquivos_sem_historico_fecha_sem_ponto():
    amb = Ambiente()
    try:
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        resposta = amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md")
        assert resposta["ok"] and resposta["ponto"] is None
    finally:
        amb.fechar()


def test_fim_recusa_rotulo_com_dado_sensivel():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        resposta = amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md", "--rotulo",
                             "CNPJ 11.222.333/0001-81", esperado=2)
        assert resposta["rotulo_recusado"] == ["cnpj"]
        assert os.path.exists(os.path.join(amb.historico, "trava.json"))
    finally:
        amb.fechar()
```

- [ ] **Step 2: rodar e ver falhar.** `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_fim_e_duvidas.py` → os seis saem com 2 (`unrecognized arguments: --arquivos`).
- [ ] **Step 3: implementar.**
  - `main`: no parser do `fim`, `--arquivos` com `nargs="+"` e `--rotulo`.
  - Extrair `_gravar_ponto` do corpo do `cmd_ponto` (que passa a só chamá-la e somar `estado_gravado`).
  - `cmd_fim`: `_rotulo_limpo` se houver `--rotulo`; depois do `_token`, se `args.arquivos and ctx.ok`, `_gravar_ponto(...)`; os campos dela entram nas duas respostas (a de saída 6 e a final). Na saída 6, `ponto_pronto = shlex.join(["ponto", "--token", args.token, "--rotulo", atual["rotulo"], *[i["arquivo"] for i in sem_ponto]])`, e o `erro` passa a terminar com "…; `ponto_pronto` traz o comando com todos eles: tire o que o pedido não tocou".
  - O evento `fim_recusado_sem_ponto` do diário e o `test_diario.py` não mudam.
  - Docstring do `fim`: a assinatura nova, o parágrafo do ponto gravado antes e o `ponto_pronto`.
- [ ] **Step 4: gerente.**
  - §6, "Um ponto por nota concluída": trocar "Num Direto, um ponto só." por "Num Direto, não rode o `ponto`: os arquivos vão no `fim` (`--arquivos`), que grava o ponto e fecha numa chamada só. Num Lote e numa Reforma, o ponto de cada nota continua saindo na hora, para o progresso sobreviver a uma queda."
  - §6, "Fim": acrescentar depois do comando: "Num Direto: `B fim --token <token> --arquivos <arquivos> --resumo '<JSON>'`. A resposta traz o que o `ponto` traria (`recusados`, `conferencia`)."
  - §6, "Saída 6 do `fim`": trocar "grave com `B ponto` e rode o `fim` de novo" por "rode o `ponto_pronto` da resposta, tirando dele o que você não tocou, e o `fim` de novo". O resto do item fica.
  - §3 item 3: em "feche-o primeiro (`B ponto` do que ele deixou sem ponto, `B fim` com o token devolvido)" → "feche-o primeiro (`B fim --arquivos <o que ele deixou sem ponto>` com o token devolvido)".
- [ ] **Step 5: skills de uma nota só.** `grep -n "B ponto., .B fim" plugins/butler/skills/pendencias/SKILL.md plugins/butler/skills/novidades/SKILL.md`: em cada linha achada, "`B ponto`, `B fim`" → "`B fim --arquivos <nota>`". Se outro plano já reescreveu a linha, aplique sobre o texto novo. `preparar`, `redigir`, `garimpo` e `triagem` ficam como estão (mais de um arquivo ou mais de um ponto).
- [ ] **Step 6: verificar.** Todos os testes → `ALL PASS`.
- [ ] **Step 7: commit.** `feat(butler): fim grava o ponto do pedido direto e devolve o ponto pronto`

---

### Task 5: a guarda diz que correção depois do `fim` é pedido novo (M6)

**Files:**
- Modify: `plugins/butler/hooks/sessao.py` (`ENTRADA_GERENTE`)
- Test: `plugins/butler/hooks/tests/test_guarda.py`

- [ ] **Step 1: teste que falha.** Em `test_guarda.py`:

```python
def test_negacao_depois_do_fim_diz_que_e_pedido_novo():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="sessao-teste")["token"]
        amb.rodar("fim", "--token", token)
        saida = guarda(amb, "Edit", {"file_path": amb.caminho("Inventários/Geladeira.md"), "old_string": "a",
                                     "new_string": "b"})
        assert saida["permissionDecision"] == "deny"
        assert "pedido novo" in saida["permissionDecisionReason"]
        assert "inicio" in saida["permissionDecisionReason"]
    finally:
        amb.fechar()
```

- [ ] **Step 2: rodar e ver falhar.** `sh plugins/butler/hooks/python.sh plugins/butler/hooks/tests/test_guarda.py` → `AssertionError` em "pedido novo".
- [ ] **Step 3: implementar.** `ENTRADA_GERENTE` passa a: "Escrita no vault do Butler sem um pedido desta sessão em andamento. Correção ou acréscimo depois do `fim` é pedido novo: rode o preâmbulo da skill butler:gerente (`inicio --sessao <id desta sessão>`) antes de escrever." O `test_escrita_sem_pedido_e_negada` continua passando (a mensagem ainda cita `butler:gerente`). A docstring do hook não muda (já diz "nega e diz para começar pelo `butler:gerente`").
- [ ] **Step 4: verificar.** Todos os testes → `ALL PASS`.
- [ ] **Step 5: commit.** `fix(butler): guarda avisa que correção depois do fim é pedido novo`

---

### Task 6: três linhas no gerente (R2, S12, M6)

**Files:**
- Modify: `plugins/butler/skills/gerente/SKILL.md`

Só texto: não há o que um script confira na resposta ao usuário.

- [ ] **Step 1: S12.** Logo depois do parágrafo que define `B` ("rodado no Bash, com `--vault`…"), acrescentar: "`B` é um apelido só deste texto. Nas respostas ao usuário, nunca mostre `B …`, o caminho do script nem um subcomando: diga o que ele pode pedir em palavras (\"diga *revisa*\", \"diga *desfaz a última triagem*\")."
- [ ] **Step 2: R2.** No §6, item "Resumo", trocar "No Direto, uma linha." por "No Direto, uma linha com o que mudou, sem \"como desfazer\": o desfazer vale do mesmo jeito, só não é anunciado a cada pedido."
- [ ] **Step 3: M6.** No §6, item "Quando rodar o `fim`", acrescentar no fim: "Depois do `fim`, qualquer correção ou acréscimo (\"além disso\", \"na verdade\"), mesmo na mesma nota e na mesma conversa, é pedido novo: rode o `inicio` antes do primeiro Write ou Edit, senão a guarda nega a escrita."
- [ ] **Step 4: conferir que nada contradiz.** `grep -rn -i "para desfazer\|como desfazer" plugins/butler/skills docs/como-e-um-pedido.md README.md`: o que sobrar fala de Lote, de Reforma ou do roteiro de desfazer (`docs/como-e-um-pedido.md` §6 é uma triagem; fica).
- [ ] **Step 5: verificar.** Todos os testes → `ALL PASS`; `claude plugin validate plugins/butler`.
- [ ] **Step 6: commit.** `docs(butler): gerente sem comando interno na resposta e sem "como desfazer" no Direto`

---

### Task 7: o que é raro sai da `SKILL.md` do gerente (S11)

**Files:**
- Create: `plugins/butler/skills/gerente/references/aprender.md`
- Create: `plugins/butler/skills/gerente/references/trava-e-historico.md`
- Modify: `plugins/butler/skills/gerente/SKILL.md` (§3 itens 2, 3 e 4; §7)
- Modify: `CLAUDE.md` (linha do gerente no mapa)
- Modify: `docs/roadmap.md` (sai "Enxugar a skill do gerente" de "Em espera")

O texto movido vai palavra por palavra; nenhuma regra muda nesta tarefa.

- [ ] **Step 1: medir antes.** `wc -c plugins/butler/skills/gerente/SKILL.md` e anotar.
- [ ] **Step 2: `references/aprender.md`.** Título "Aprender com o uso" e os três primeiros itens do §7 de hoje ("Isso eu queria ter visto antes", "Isso não precisa perguntar", alarme falso de dado sensível e binário). No gerente, o §7 mantém o número e o título e fica com:
  - "Quando o usuário disser \"isso eu queria ter visto antes\", \"isso não precisa perguntar\", \"é assim mesmo\" ou que um alarme de dado sensível é falso, leia `${CLAUDE_PLUGIN_ROOT}/skills/gerente/references/aprender.md` antes de propor a regra."
  - os dois últimos itens de hoje, sem mudar ("Nenhuma exceção dispensa a parada…" e "Você nunca altera sozinho o `CLAUDE.md`…").
- [ ] **Step 3: `references/trava-e-historico.md`**, com três seções:
  - "Trava ocupada (saída 3)": o texto do item 2 do §3;
  - "Trabalho sem ponto numa retomada (`--continuando`)": a última frase do item 3 do §3 ("Se você escreveu uma nota e ainda não rodou o `B ponto` dela…");
  - "Vault sem histórico (`historico_ok: false`)": o texto do item 4 do §3.

  No gerente, os itens mantêm os números:
  - item 2: "**Saída 3, trava ocupada**, ou `trava_abandonada_por_prazo` preenchido: leia `${CLAUDE_PLUGIN_ROOT}/skills/gerente/references/trava-e-historico.md`. Nunca force a trava sem um sim do usuário.";
  - item 3: perde a última frase e ganha "Trabalho seu ainda sem ponto na hora de um `inicio` repetido: veja `--continuando` na mesma referência.";
  - item 4: "**`historico_ok: false`:** diga em uma linha, com o `motivo`, que o vault está sem histórico; até isso mudar, mostre antes de mover ou alterar várias notas, não grave pontos e não ofereça desfazer. O resto (o `preparar`, a nota de regras que sumiu) está na mesma referência."
- [ ] **Step 4: citações.** `grep -rn "seção 7\|seção 3\|preâmbulo" plugins/butler/skills --include=*.md | grep -i "item\|passo"`: nenhuma skill cita um item do §3 pelo número; os "(seção 7)" do próprio gerente continuam certos, porque o §7 fica e aponta para a referência.
- [ ] **Step 5: `CLAUDE.md`,** linha do gerente no mapa: "desfazer e as rotinas (revisar, registrar, remover, arquivar), em `references/`, um arquivo por rotina" → "desfazer, aprender com o uso, trava ocupada e vault sem histórico, e as rotinas (revisar, registrar, remover, arquivar), em `references/`, um arquivo por assunto".
- [ ] **Step 6: roadmap.** Tirar o item "Enxugar a skill do gerente" de "Em espera".
- [ ] **Step 7: verificar.** `wc -c plugins/butler/skills/gerente/SKILL.md` → abaixo de 19.500 bytes (eram 21.410 antes deste plano; as Tarefas 1 a 6 somam cerca de 900). Todos os testes → `ALL PASS` (`test_caminhos_citados_existem` confere os dois caminhos novos; `test_nada_de_um_vault_especifico_no_que_se_instala` e `test_sem_caractere_invisivel` leem os arquivos novos); `claude plugin validate plugins/butler`.
- [ ] **Step 8: commit.** `docs(butler): aprender com o uso e trava ocupada saem para references do gerente`

---

### Task 8: versão e histórico

**Files:**
- Modify: `plugins/butler/.claude-plugin/plugin.json` (`version`: a próxima minor em relação à `main` no momento do release)
- Modify: `plugins/butler/UPGRADING.md` (seção nova no topo)
- Modify: `docs/roadmap.md` (conferir que a Tarefa 7 já tirou o item; nenhum outro item do roadmap é entregue por este plano)

- [ ] **Step 1: `UPGRADING.md`,** seção `## <próxima minor> — ciclo do pedido mais curto`, com o PR e os itens:
  - **`fim`:** aceita `--arquivos` e `--rotulo` e grava o ponto antes de soltar a trava (um Direto fecha numa chamada); recusado por `sem_ponto`, devolve o `ponto_pronto`.
  - **`ponto`:** devolve em `conferencia` os achados das notas gravadas; o gerente deixa de mandar o `B conferir` antes de cada toque.
  - **Uso do script:** `--vault` vale antes ou depois do subcomando; `--resumo` aceita o JSON direto.
  - **Rótulo:** `inicio`, `ponto`, `apagar` e `fim` recusam um rótulo com dado sensível (os tipos de `lib/sensivel.py` e CNPJ), antes de gravar qualquer coisa.
  - **Guarda:** a negação diz que correção depois do `fim` é pedido novo.
  - **`gerente`:** sem "como desfazer" no Direto; o apelido `B` não aparece nas respostas; "Aprender com o uso", trava ocupada e vault sem histórico foram para `references/`.

  **Ao atualizar:** nada muda no vault, na nota de regras nem no `estado.json`. `B ponto` seguido de `B fim` continua funcionando. Quem chama o `butler.py` por fora (um serviço, um painel): as respostas do `ponto` e do `fim` ganharam campos, e um `--rotulo` com CPF, CNPJ, senha, cartão ou token passa a sair com 2 e `rotulo_recusado`: mande o rótulo sem o valor. Rótulo que já entrou no histórico com um dado desses continua lá.
- [ ] **Step 2: versão** em `plugin.json`.
- [ ] **Step 3: verificar.** Todos os testes → `ALL PASS` (`test_versao_tem_secao_no_historico` exige a seção com "**Ao atualizar:**"); `claude plugin validate plugins/butler` e `claude plugin validate .`.
- [ ] **Step 4: commit.** `chore(butler): versão <próxima minor>`. PR para a `main`; merge só com pedido do dono.
