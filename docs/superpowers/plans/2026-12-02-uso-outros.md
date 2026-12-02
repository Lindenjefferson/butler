# Revisão pelo uso, tema "outros" — plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** entregar os itens R3, R5, M16, N1, N5 e N6 da revisão pelo uso: tirar o que ficou sem leitor (a skill `ideia-para-inbox` e os restos do painel), consertar a atualização em dois escopos e a leitura de atalho do Google, e acrescentar o inventário das ferramentas do Claude Code, o diário com negações e erros de uso, e o molde de dossiê.

**Architecture:** duas mudanças de código com teste (`lib/diario.py` + `butler.py` + `hooks/sessao.py` para o N5; `lib/regras.py` + `butler.py fim` + `lib/estado.py` para o R5), um script novo com teste na `programas` (N1), um molde novo no `preparar` (N6) e o resto é texto de skill e de documento. Nenhum formato gravado muda de versão: `estado.json` continua `versao: 1` e a nota de regras antiga continua legível.

**Tech Stack:** Python 3 da biblioteca padrão (sem pytest: cada arquivo de teste roda sozinho e imprime `ALL PASS`), Markdown de skill do Claude Code.

**Spec:** [`docs/superpowers/specs/2026-12-02-revisao-do-uso.md`](../specs/2026-12-02-revisao-do-uso.md), linhas R3, R5, M16, N1, N5 e N6.

## Global Constraints

- Branch `feat/uso-outros` a partir da `main`. Nunca `git commit --no-verify`. Merge, push e instalação só com pedido explícito do dono.
- Teste primeiro no `butler.py`, na `lib/`, nos hooks e nos scripts de skill: o teste novo falha antes da mudança.
- Nada de um vault específico em `plugins/butler/` (nem caminho, nem nome de pessoa, nem regra; o exemplo de dossiê é "uma obra, um processo"). O `test_plugin_integrity.py` confere.
- O diário nunca guarda o valor de um argumento nem a mensagem de erro: só o nome do subcomando, o nome das opções e um tipo. Um rótulo pode trazer dado sensível.
- O inventário do Claude Code nunca devolve nada da configuração de um MCP além do nome (o `env` e os cabeçalhos guardam tokens).
- Um `estado.json` e uma nota de regras de versões anteriores continuam legíveis. `estado.VERSAO` fica 1.
- Fonte única: comportamento no arquivo do componente; README e `CLAUDE.md` ganham no máximo uma linha com link.
- Português do Brasil, UTF-8, LF, sem datas no texto. Enxugar o que ficar obsoleto no arquivo tocado.
- Rodar tudo antes de cada commit:
  `for t in plugins/butler/hooks/tests/test_*.py plugins/butler/skills/*/tests/test_*.py; do sh plugins/butler/hooks/python.sh "$t"; done` (cada um imprime `ALL PASS`) e `claude plugin validate plugins/butler`.

## Review Focus

1. **Dado sensível no diário (Task 1):** o evento `erro_de_uso` só tem `comando`, `tipo` e `opcoes`. O teste passa um rótulo com cara de CNPJ e confere que ele não aparece.
2. **Erro de uso fora de um vault (Task 1):** não cria pasta de estado nem grava nada. O `--help` continua saindo com 0.
3. **A guarda nunca impede uma escrita por erro dela (Task 1):** o registro no diário fica dentro do `try` que já existe; `diario.registrar` já engole erro de disco.
4. **Token de MCP na saída do inventário (Task 4):** o teste põe um segredo no `env` de um servidor e confere que a saída não o traz.
5. **Compatibilidade (Task 6):** nota de regras com a seção `## Escritas toleradas do painel` continua lida (a seção é ignorada); `estado.json` antigo com `garimpo` e `colhidos` continua lido pelo `situacao` e pelo `fim`; um resumo do `fim` que ainda traga esses campos é aceito e eles são descartados. `garimpo` e `colhidos` sempre foram opcionais em `ultimo_pedido`, por isso a `versao` não sobe.
6. **Arquivos que outros planos desta rodada também tocam:** `butler.py` `main` (plano `mecanica`, S2), `gerente/SKILL.md` §6 e §7 (`mecanica`, S11), `garimpo/SKILL.md` passo 9 (`garimpo`), `pendencias/SKILL.md` (`pendencias`, M7), `fichar/SKILL.md` e `triagem/SKILL.md` (`triagem`, R6). Cada tarefa abaixo diz a linha exata; se o outro plano já entrou, aplique a mesma edição onde o texto foi parar.

## Itens descartados na conferência

Nenhum. Os seis itens foram conferidos no código e valem:

- **R3:** `ideia-para-inbox` só é citada no próprio arquivo, no `README.md`, no `CLAUDE.md` e em `docs/arquitetura.md`. Nenhuma outra skill a chama.
- **R5:** `garimpo` e `colhidos` são copiados pelo `cmd_fim` e ninguém no plugin os lê (`situacao` lê só `perguntas`); `Regras.toleradas` só é repassada pelo `como_dict`.
- **M16:** `claude plugin list --json` devolve uma entrada por escopo para o mesmo `id` (conferido nesta máquina), e o passo 2 da `atualizar` fala de "a entrada".
- **N1:** a `programas` só conhece o winget.
- **N5:** a guarda não grava nada ao negar; um erro do `argparse` sai pelo stderr, sem JSON e sem rastro.
- **N6:** `preparar/templates/` só tem a nota de regras e a de pendências.

---

### Task 1: diário com negações da guarda e erros de uso, e a contagem por tipo (N5)

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/diario.py`
- Modify: `plugins/butler/skills/gerente/butler.py` (`main`, `cmd_diario`, docstring do subcomando `diario`)
- Modify: `plugins/butler/hooks/sessao.py` (`_conferir_escrita`, docstring)
- Modify: `plugins/butler/skills/gerente/SKILL.md` (uma linha em "Aprender com o uso")
- Modify: `CLAUDE.md` (a linha do diário no mapa)
- Test: `plugins/butler/skills/gerente/tests/test_diario.py`, `plugins/butler/hooks/tests/test_guarda.py`

**Interfaces:**
- `diario.resumo(pasta) -> {"eventos": int, "desde": str | None, "ate": str | None, "por_tipo": {evento: int}, "detalhes": {"guarda_negou": {motivo: int}, "erro_de_uso": {comando: int}}}`. Conta o arquivo inteiro, não os últimos 50. `detalhes` só traz as chaves que tiverem evento; `comando` ausente conta como `"?"`.
- `butler.py diario --resumo` imprime `diario.resumo(...)`. Sem `--resumo`, nada muda.
- Eventos novos no `diario.jsonl`:
  - `{"quando", "evento": "guarda_negou", "motivo": "sem_pedido" | "outra_sessao", "sessao", "ferramenta", "arquivo"}` (`arquivo` relativo ao vault, com `/`);
  - `{"quando", "evento": "erro_de_uso", "comando": <subcomando ou null>, "tipo": "argumentos" | "execucao", "opcoes": ["--token", ...]}`.
- Um erro de argumentos passa a sair como os outros: JSON `{"ok": false, "erro": "<mensagem do argparse>"}` no stdout e saída 2.

- [ ] **Step 1: Testes que falham, em `test_diario.py`**

```python
def test_erro_de_argumentos_sai_em_json_e_entra_no_diario():
    amb = Ambiente()
    try:
        amb.preparar()
        resposta = amb.rodar("fim", esperado=2)  # falta --token
        assert resposta["ok"] is False and resposta["erro"]
        ultimo = amb.rodar("diario")["eventos"][-1]
        assert (ultimo["evento"], ultimo["comando"], ultimo["tipo"]) == ("erro_de_uso", "fim", "argumentos")
    finally:
        amb.fechar()


def test_erro_de_uso_nunca_guarda_valor_de_argumento():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.rodar("inicio", "--rotulo", "nota 11.222.333/0001-81", "--nao-existe", "x", esperado=2)
        ultimo = amb.rodar("diario")["eventos"][-1]
        assert ultimo["opcoes"] == ["--nao-existe", "--rotulo"], ultimo
        assert "11.222" not in json.dumps(ultimo)
    finally:
        amb.fechar()


def test_erro_de_execucao_entra_no_diario():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("triagem", sessao="s")["token"]
        amb.rodar("fim", "--token", token, "--resumo", "nao-existe.json", esperado=2)
        ultimo = amb.rodar("diario")["eventos"][-1]
        assert (ultimo["evento"], ultimo["comando"], ultimo["tipo"]) == ("erro_de_uso", "fim", "execucao")
    finally:
        amb.fechar()


def test_erro_de_uso_fora_de_um_vault_nao_grava_nada():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.rodar("fim", esperado=2, cwd=amb.raiz)
        assert amb.rodar("diario")["eventos"] == []
    finally:
        amb.fechar()


def test_resumo_conta_o_diario_inteiro_por_tipo():
    amb = Ambiente()
    try:
        amb.preparar()
        for _ in range(3):
            amb.rodar("fim", esperado=2)
        amb.rodar("ponto", esperado=2)
        token = amb.inicio("triagem", sessao="s")["token"]
        amb.rodar("fim", "--token", token)
        resumo = amb.rodar("diario", "--resumo")
        assert resumo["por_tipo"] == {"erro_de_uso": 4, "inicio": 1, "fim": 1}, resumo
        assert resumo["detalhes"] == {"erro_de_uso": {"fim": 3, "ponto": 1}}, resumo
        assert resumo["eventos"] == 6 and resumo["desde"] <= resumo["ate"]
    finally:
        amb.fechar()
```

Acrescente `import json` no topo e as cinco funções ao final (o `rodar_testes(globals())` já as acha). Confira no `apoio.py` se `amb.raiz` é a pasta acima do vault, sem nota de regras; é o que `test_guarda.py` usa.

- [ ] **Step 2: Testes que falham, em `test_guarda.py`**

```python
def test_negacao_entra_no_diario_com_o_motivo():
    amb = Ambiente()
    try:
        amb.preparar()
        guarda(amb, "Write", {"file_path": amb.caminho("Inbox/Nova.md"), "content": nota("Nova")})
        amb.inicio("anota", sessao="outra")
        guarda(amb, "Write", {"file_path": amb.caminho("Inbox/Nova.md"), "content": nota("Nova")})
        negadas = [e for e in amb.rodar("diario")["eventos"] if e["evento"] == "guarda_negou"]
        assert [e["motivo"] for e in negadas] == ["sem_pedido", "outra_sessao"], negadas
        assert negadas[0]["arquivo"] == "Inbox/Nova.md" and negadas[0]["ferramenta"] == "Write"
    finally:
        amb.fechar()


def test_escrita_que_segue_nao_entra_no_diario():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.inicio("anota", sessao="sessao-teste")
        guarda(amb, "Write", {"file_path": amb.caminho("Inbox/Nova.md"), "content": nota("Nova")})
        assert [e["evento"] for e in amb.rodar("diario")["eventos"]] == ["inicio"]
    finally:
        amb.fechar()
```

- [ ] **Step 3: Rodar e ver falhar**

Run: `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_diario.py; sh plugins/butler/hooks/python.sh plugins/butler/hooks/tests/test_guarda.py`
Expected: `AssertionError` nos sete testes novos (o primeiro com "saída não é JSON").

- [ ] **Step 4: Implementar**

`lib/diario.py`:
- `ler(pasta, limite=50)`: `limite=None` devolve tudo.
- `resumo(pasta)`: um `collections.Counter` por `evento`; para `guarda_negou` conta por `motivo`, para `erro_de_uso` por `comando or "?"`; `desde` e `ate` são o `quando` do primeiro e do último evento.
- Docstring: os dois eventos novos entram na lista, e "ou um painel" sai da última frase.

`butler.py`:
- Um parser que não imprime no stderr nem sai sozinho (os subparsers herdam a classe):

```python
class ErroDeUso(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ErroDeUso(message)
```

- `_anotar_erro_de_uso(argv, comando, tipo)`: acha o vault por `config.achar_vault(<valor depois de --vault, se houver, senão os.getcwd()>)`; sem vault, não faz nada; com vault, `diario.registrar(config.pasta_de_estado(vault), quando=trava.agora(), evento="erro_de_uso", comando=comando, tipo=tipo, opcoes=sorted({a for a in argv if re.fullmatch(r"--[a-z-]+", a)}))`.
- `main`: `argv = sys.argv[1:] if argv is None else list(argv)`; `parser = _Parser(...)`; `parse_args` dentro de um `try` que, em `ErroDeUso`, anota com `tipo="argumentos"` e `comando` igual ao primeiro item de `argv` que estiver em `sub.choices` (ou `None`), e devolve `saida({"ok": False, "erro": str(erro)}, USO)`. O `try` que já existe guarda o código numa variável; se ela for `USO`, anota com `tipo="execucao"` e `comando=args.comando`, e devolve o código.
- `cmd_diario`: com `args.resumo`, `saida(diario.resumo(ctx.pasta_estado))`. `p.add_argument("--resumo", action="store_true")`.
- Docstring do topo: em `diario [--limite N] [--resumo]`, uma frase para o `--resumo` e os dois eventos novos; na linha das saídas, "2 erro de uso (também o de argumentos, em JSON)".

`hooks/sessao.py`, em `_conferir_escrita`: nas duas saídas com `deny`, antes do `return`, `diario.registrar(config.pasta_de_estado(vault), quando=trava.agora(), evento="guarda_negou", motivo=<"sem_pedido" | "outra_sessao">, sessao=sessao, ferramenta=ferramenta, arquivo=os.path.relpath(absoluto, vault).replace(os.sep, "/"))`. Importe `diario` junto de `config` e `trava`. Docstring: uma frase dizendo que cada negação fica no diário (ver `lib/diario.py`).

- [ ] **Step 5: Rodar e ver passar**

Run: os dois arquivos do Step 3, depois o comando de todos os testes.
Expected: `ALL PASS` em cada arquivo.

- [ ] **Step 6: Texto**

- `gerente/SKILL.md`, no fim de "## 7. Aprender com o uso" (se o plano `mecanica` já levou a seção para `references/`, a linha vai junto):
  `- "O que dá para melhorar pelo nosso uso?", "baseado no uso de hoje…": é leitura, sem preâmbulo. Rode `B diario --resumo` e `B pedidos` e responda com o que se repetiu (negações da guarda, erros de uso por comando, `fim` recusado). Não implemente nada: mudar o plugin é pedido à parte, fora do vault.`
- `CLAUDE.md`, linha do mapa: "O que não virou nota (trava ocupada, abandonada por prazo, `fim` recusado por `sem_ponto`, negação da guarda, erro de uso do script)".

- [ ] **Step 7: Commit**

```bash
git add plugins/butler/skills/gerente plugins/butler/hooks CLAUDE.md
git commit -m "feat(butler): diário guarda negações da guarda e erros de uso, com contagem por tipo"
```

---

### Task 2: `atualizar` confere todos os escopos; atalho do Google não é o documento (M16)

Só texto: não há o que um script confira aqui sem rodar o `claude`.

**Files:**
- Modify: `plugins/butler/skills/atualizar/SKILL.md` (passos 2, 3 e 7)
- Modify: `plugins/butler/skills/preparar/SKILL.md` (seção 2b, passo 3)
- Modify: `plugins/butler/skills/gerente/references/registrar.md` (passo 2)
- Modify: `CLAUDE.md` ("Versão e release", uma linha)

- [ ] **Step 1: `atualizar/SKILL.md`**

Passos 2 e 3 passam a dizer:

```markdown
2. **Versões.** `claude plugin list --json` traz uma entrada `butler@<marketplace>` por escopo em que o plugin está instalado (`user`, `project`, `local`), cada uma com a sua `version`. Liste todas. A versão antiga, para as notas do passo 4, é a menor delas.
3. **Buscar.** `claude plugin marketplace update <marketplace>`, depois `claude plugin update butler@<marketplace> --scope <escopo>` para cada entrada. Rode `claude plugin list --json` de novo e confira que todas ficaram na mesma versão; a que não ficou, diga qual e o erro. Se nada mudou em nenhuma, diga que já está na mais nova e pare.
```

Passo 7: "Resuma: de qual versão para qual em cada escopo, …".

- [ ] **Step 2: `preparar/SKILL.md`, 2b, fim do passo 3 ("Mapear")**

Acrescente: "Arquivo `.gdoc`, `.gsheet` ou `.gslides` é um atalho do Google, não o documento: conte-o como item e não o abra como arquivo (dá erro). O conteúdo só se lê pelo conector do Google Drive da sessão; sem conector, diga que não deu para ler."

- [ ] **Step 3: `registrar.md`, passo 2**

Fica: "Leia o documento. Ele conta como fonte confirmada. Um atalho do Google (`.gdoc`, `.gsheet`) não é o documento: leia pelo conector do Drive ou peça o PDF." (É onde um documento é lido fora do `preparar`; os erros do uso real vieram daí.)

- [ ] **Step 4: `CLAUDE.md` do repositório, "Versão e release"**

Na última linha: "Merge e instalação do plugin atualizado só com pedido explícito do dono; a instalação é pela skill `butler:atualizar`, que aplica o **Ao atualizar**, não por `claude plugin install` à mão."

- [ ] **Step 5: Verificar e commit**

Run: `sh plugins/butler/hooks/python.sh plugins/butler/hooks/tests/test_plugin_integrity.py && claude plugin validate plugins/butler`
Expected: `ALL PASS` e a validação sem erro.

```bash
git add plugins/butler/skills/atualizar plugins/butler/skills/preparar plugins/butler/skills/gerente/references/registrar.md CLAUDE.md
git commit -m "fix(butler): atualizar confere todos os escopos; atalho do Google não é lido como arquivo"
```

---

### Task 3: molde de dossiê oferecido pelo `preparar` (N6)

**Files:**
- Create: `plugins/butler/skills/preparar/templates/Modelo de Dossiê.md`
- Modify: `plugins/butler/skills/preparar/SKILL.md` (seções 3 e 4)
- Modify: `plugins/butler/hooks/tests/test_plugin_integrity.py`

**Interfaces:**
- O molde tem, nesta ordem, `## Status`, `## O que falta`, `## Decisões`, `## Documentos`, `## Veja também`.
- A regra de uso ("o acréscimo atualiza o Status") mora no `CLAUDE.md` do vault, proposta pelo `preparar` com o texto exato. Nenhuma outra skill muda: o gerente já lê o `CLAUDE.md` a cada pedido.

- [ ] **Step 1: Teste que falha, em `test_plugin_integrity.py`** (depois de `test_caminhos_citados_existem`; inclua a chamada no bloco do fim do arquivo, do jeito que os outros testes estão lá)

```python
def test_molde_de_dossie_tem_as_secoes_na_ordem():
    texto = _ler(os.path.join(PLUGIN, "skills", "preparar", "templates", "Modelo de Dossiê.md"))
    secoes = re.findall(r"^## (.+)$", texto, re.M)
    assert secoes == ["Status", "O que falta", "Decisões", "Documentos", "Veja também"], secoes
    assert "Modelo de Dossiê.md" in _ler(os.path.join(PLUGIN, "skills", "preparar", "SKILL.md"))
```

Run: `sh plugins/butler/hooks/python.sh plugins/butler/hooks/tests/test_plugin_integrity.py`
Expected: falha com `FileNotFoundError` (ou `OSError`) no molde.

- [ ] **Step 2: Criar o molde**

```markdown
---
title: <assunto>
type: <o tipo que o CLAUDE.md do vault usa para este caso>
tags: [<tags do vault>]
created: AAAA-MM-DD
updated: AAAA-MM-DD
source: <de onde vêm os dados>
---

# <assunto>

## Status

<Uma ou duas frases: onde o assunto está hoje e o próximo marco. Reescrito a cada novidade; o que estava aqui fica no histórico.>

## O que falta

- <próximo passo, quem faz e o prazo, se houver>

## Decisões

- AAAA-MM-DD — <o que foi decidido e por quê>

## Documentos

- <nome do documento> — <link, ou o caminho na nuvem>

## Veja também

- [[<nota índice>]]
```

- [ ] **Step 3: `preparar/SKILL.md`**

Seção 3, item novo no fim da lista:

```markdown
- **Molde de dossiê,** para assunto da vida real que se arrasta (uma obra, um processo, uma compra grande) e hoje vira uma nota que só cresce: ofereça copiar `${CLAUDE_PLUGIN_ROOT}/skills/preparar/templates/Modelo de Dossiê.md` para onde o vault guarda os modelos (o `CLAUDE.md` diz; sem lugar definido, pergunte) e acrescentar ao `CLAUDE.md` esta regra: "Nota no molde de dossiê: cada novidade reescreve o `## Status` e ajusta `## O que falta`; decisão entra datada em `## Decisões`; documento entra em `## Documentos` com o link. Nada é empilhado no fim da nota." O molde e a regra ficam no vault, e o usuário os edita à vontade. Passar uma nota que já existe para o molde é uma Reforma à parte, pedida pelo usuário.
```

Seção 4, item novo antes do último: "- **O molde de dossiê,** se o vault ainda não tem um: ofereça, como na seção 3."

- [ ] **Step 4: Rodar e ver passar, e commit**

Run: `sh plugins/butler/hooks/python.sh plugins/butler/hooks/tests/test_plugin_integrity.py`
Expected: `ALL PASS`.

```bash
git add plugins/butler/skills/preparar plugins/butler/hooks/tests/test_plugin_integrity.py
git commit -m "feat(butler): preparar oferece o molde de dossiê"
```

---

### Task 4: inventário das ferramentas do Claude Code na `programas` (N1)

**Files:**
- Create: `plugins/butler/skills/programas/inventario_claude.py`
- Create: `plugins/butler/skills/programas/tests/test_inventario_claude.py`
- Modify: `plugins/butler/skills/programas/SKILL.md`
- Modify: `plugins/butler/skills/gerente/SKILL.md` (§11, a menção à `programas`)
- Modify: `README.md` (a linha da `programas` na tabela)

**Interfaces:**
- `python inventario_claude.py <arquivo com a saída de "claude plugin list --json"> [--config PASTA]`. `--config` vale `CLAUDE_CONFIG_DIR` ou `~/.claude`. Só lê. Imprime:

```json
{"plugins": [{"id": "x@mercado", "instalacoes": [{"versao": "1.0.1", "escopo": "user", "ativo": true}],
              "skills": ["a", "b"], "mcps": ["servidor"]}],
 "skills_soltas": ["minha-skill"],
 "mcps": ["outro-servidor"]}
```

- `inventario(plugins, pasta_config) -> dict` (a função que o teste chama; `plugins` é a lista já lida do JSON):
  - `plugins`: uma entrada por `id`, em ordem alfabética, com todas as instalações; `skills` são as subpastas de `<installPath>/skills` que têm `SKILL.md`; `mcps` são as chaves de `mcpServers` do `<installPath>/.mcp.json` (ou as chaves da raiz, quando o arquivo não tem `mcpServers`) e do `mcpServers` do `plugin.json`, quando for um objeto. Usa o `installPath` da versão mais alta.
  - `skills_soltas`: subpastas de `<pasta_config>/skills` com `SKILL.md`.
  - `mcps`: chaves de `mcpServers` do primeiro que existir entre `<pasta_config>/.claude.json` e `~/.claude.json`.
  - Pasta ou arquivo que não existe ou não dá para ler vira lista vazia. Só nomes saem; nenhum valor da configuração de um MCP.

- [ ] **Step 1: Teste que falha**

`test_inventario_claude.py`, no estilo de `test_comparar_winget.py` (`sys.path.insert` da pasta da skill, `tempfile.TemporaryDirectory`, chamadas no `if __name__` e `print("ALL PASS")`):

```python
def _plugin(pasta, nome, versao, skills=(), mcp=None):
    raiz = os.path.join(pasta, "cache", nome, versao)
    for skill in skills:
        os.makedirs(os.path.join(raiz, "skills", skill))
        open(os.path.join(raiz, "skills", skill, "SKILL.md"), "w").close()
    os.makedirs(raiz, exist_ok=True)
    if mcp is not None:
        with open(os.path.join(raiz, ".mcp.json"), "w", encoding="utf-8") as arquivo:
            json.dump(mcp, arquivo)
    return raiz


def test_plugin_em_dois_escopos_vira_uma_entrada():
    with tempfile.TemporaryDirectory() as pasta:
        velho = _plugin(pasta, "x", "1.0.0", skills=["a"])
        novo = _plugin(pasta, "x", "1.0.1", skills=["a", "b"], mcp={"mcpServers": {"servidor": {"command": "x"}}})
        lista = [{"id": "x@m", "version": "1.0.0", "scope": "project", "enabled": True, "installPath": velho},
                 {"id": "x@m", "version": "1.0.1", "scope": "user", "enabled": True, "installPath": novo}]
        resultado = inventario(lista, os.path.join(pasta, "config"))
        assert len(resultado["plugins"]) == 1
        plugin = resultado["plugins"][0]
        assert [i["versao"] for i in plugin["instalacoes"]] == ["1.0.0", "1.0.1"]
        assert plugin["skills"] == ["a", "b"] and plugin["mcps"] == ["servidor"]


def test_skills_soltas_e_mcps_do_usuario_so_pelo_nome():
    with tempfile.TemporaryDirectory() as pasta:
        config = os.path.join(pasta, "config")
        os.makedirs(os.path.join(config, "skills", "minha-skill"))
        open(os.path.join(config, "skills", "minha-skill", "SKILL.md"), "w").close()
        os.makedirs(os.path.join(config, "skills", "sem-skill-md"))
        with open(os.path.join(config, ".claude.json"), "w", encoding="utf-8") as arquivo:
            json.dump({"mcpServers": {"outro": {"command": "npx", "env": {"TOKEN": "segredo-123"}}}}, arquivo)
        resultado = inventario([], config)
        assert resultado["skills_soltas"] == ["minha-skill"] and resultado["mcps"] == ["outro"]
        assert "segredo-123" not in json.dumps(resultado)


def test_pasta_que_nao_existe_nao_quebra():
    with tempfile.TemporaryDirectory() as pasta:
        lista = [{"id": "y@m", "version": "2", "scope": "user", "enabled": False,
                  "installPath": os.path.join(pasta, "sumiu")}]
        resultado = inventario(lista, os.path.join(pasta, "nada"))
        assert resultado["plugins"][0]["skills"] == [] and resultado["plugins"][0]["mcps"] == []
        assert resultado["skills_soltas"] == []
```

No terceiro teste não confira `resultado["mcps"]`: sem `.claude.json` na pasta de configuração, o script cai no `~/.claude.json` da máquina de quem roda.

Run: `sh plugins/butler/hooks/python.sh plugins/butler/skills/programas/tests/test_inventario_claude.py`
Expected: `ModuleNotFoundError: No module named 'inventario_claude'`.

- [ ] **Step 2: Implementar `inventario_claude.py`**

Docstring no estilo do `comparar_winget.py` (uso, o que imprime, "só lê", "só nomes"). O `__main__` lê o arquivo com `utf-8-sig`, chama `inventario` e imprime o JSON com `ensure_ascii=False, indent=2`. Versão mais alta: comparação por tupla de inteiros das partes numéricas da `version`.

- [ ] **Step 3: Rodar e ver passar**

Run: o mesmo do Step 1. Expected: `ALL PASS`.
Depois, uma vez à mão nesta máquina: `claude plugin list --json > <arquivo temporário>` e o script sobre ele; confira que o `.claude.json` foi achado (o `mcps` vem preenchido se a conta tem MCP de usuário) e que nenhum token aparece.

- [ ] **Step 4: `programas/SKILL.md`**

- `description`: "Atualiza dois inventários da máquina em que a sessão está, num vault do Butler: o de programas (a nota e o JSON do winget, no Windows) e o das ferramentas do Claude Code (plugins, skills e MCPs). Use quando o usuário pedir "atualiza os programas", "o que mudou nos programas instalados", "atualiza o inventário do Claude Code", "lista as skills e plugins instalados", "quais MCPs eu tenho?", ou depois de instalar ou desinstalar um programa, um plugin ou uma skill."
- Título `# Inventários da máquina`. A frase "Só existe no Windows, porque depende do `winget`" passa para o começo da parte dos programas; as seções "Antes", "Levantar", "Aplicar" e "Resumo" de hoje ficam debaixo de `## Programas (winget)`, sem mudar o conteúdo.
- Seção nova:

```markdown
## Ferramentas do Claude Code

Vale em qualquer sistema. Um Lote do gerente, como o de programas.

1. A regra da nota (onde fica, o formato da linha) é a do `CLAUDE.md` do vault. Sem regra, pergunte uma vez onde a nota fica, use o formato abaixo e proponha gravar a regra no `CLAUDE.md`, com o sim.
2. `claude plugin list --json > <arquivo temporário>`, fora do vault. Depois `sh "${CLAUDE_PLUGIN_ROOT}/hooks/python.sh" "${CLAUDE_PLUGIN_ROOT}/skills/programas/inventario_claude.py" "<arquivo temporário>"`, que devolve `plugins` (com as instalações por escopo, as skills e os MCPs de cada um), `skills_soltas` e `mcps`.
3. O script só vê o que está em arquivo. `claude mcp list` mostra também os conectores da conta e os MCPs do projeto: acrescente os nomes que faltarem, marcados como conector ou projeto. Só o nome: nunca copie comando, URL com chave, `env` ou cabeçalho.
4. Compare com a nota. Item novo entra direto. Item que saiu (desinstalado) ou versão trocada: se a nota for protegida, mostre as diferenças juntas e aplique com o sim; se não for, aplique e liste no resumo.
5. Atualize o `updated` e o `source`, `B ponto` com a nota, e o resumo no formato do gerente: o que entrou, o que saiu, as versões trocadas e o plugin instalado em mais de um escopo com versões diferentes.

Formato sem regra no vault, uma linha por item, em ordem alfabética:

    ## Plugins
    - `<id>` — <versão> (<escopo>) — skills: <a, b> — MCP: <x>
    ## Skills soltas
    - `<nome>`
    ## MCPs
    - `<nome>` — <usuário, projeto ou conector>
```

- [ ] **Step 5: As duas linhas de fora**

- `gerente/SKILL.md` §11: "`butler:programas` (inventário de programas da máquina e das ferramentas do Claude Code)".
- `README.md`, tabela: "Atualiza o inventário de programas da máquina (com o JSON do winget) e o das ferramentas do Claude Code".

- [ ] **Step 6: Verificar e commit**

Run: todos os testes e `claude plugin validate plugins/butler`. Expected: `ALL PASS` em cada arquivo, validação sem erro.

```bash
git add plugins/butler/skills/programas plugins/butler/skills/gerente/SKILL.md README.md
git commit -m "feat(butler): programas inventaria plugins, skills e MCPs do Claude Code"
```

---

### Task 5: remover a skill `ideia-para-inbox` (R3)

**Decisão do dono antes de começar:** "A skill `ideia-para-inbox` foi feita para um bot que não saiu do papel e nunca foi chamada. Remover agora (recomendado), deixando no roadmap, em Em espera, a captura por bot com o sinal 'existir um canal de fora em uso'? Ou manter?" O plano segue com **remover**. Com "manter", pule esta tarefa e tire as linhas dela da Task 7.

O que a skill fazia para o dono na conversa ("ideia: …, só guarda") já é a Captura rápida do gerente (§10): nada a acrescentar lá.

**Files:**
- Delete: `plugins/butler/skills/ideia-para-inbox/` (a pasta)
- Modify: `README.md` (tira a linha da tabela)
- Modify: `CLAUDE.md` (tira `ideia-para-inbox` da lista de skills do mapa)
- Modify: `docs/arquitetura.md` (tira `ideia-para-inbox` da lista da linha 9)
- Modify: `docs/roadmap.md`

- [ ] **Step 1: Remover**

```bash
git rm -r plugins/butler/skills/ideia-para-inbox
```

E as três edições de uma palavra ou linha acima.

- [ ] **Step 2: Roadmap**

Em "Em espera", item novo, junto do que já fala de canal de fora:
"- **Captura de ideia por um bot** (a skill `ideia-para-inbox`, removida por falta de uso): gravar no Inbox uma ideia vinda de um serviço, com o token do gerente. Depende da decisão de política de "pedido explícito sem canal nem identidade" (Não triadas). Volta quando o dono tiver um canal de fora em uso. O texto da skill está no histórico do git. Esforço: P."

- [ ] **Step 3: Verificar**

Run: `grep -rn "ideia-para-inbox" . --include="*.md" --include="*.py" --include="*.json" | grep -v "^./docs/superpowers/" | grep -v "^./docs/roadmap.md" | grep -v UPGRADING.md`
Expected: nenhuma linha.
Run: todos os testes e `claude plugin validate plugins/butler`. Expected: `ALL PASS`, validação sem erro.

- [ ] **Step 4: Commit**

```bash
git add -A plugins/butler/skills/ideia-para-inbox README.md CLAUDE.md docs/arquitetura.md docs/roadmap.md
git commit -m "feat(butler): remove a skill ideia-para-inbox, sem uso"
```

---

### Task 6: tirar os restos do painel (R5)

**Decisão do dono antes de começar**, três perguntas, cada uma com a opção recomendada:

1. "O painel foi abandonado. Tiro do plugin o que só ele usava: a seção `## Escritas toleradas do painel` da nota de regras, os campos `garimpo` e `colhidos` do `fim` e as menções ao painel nas skills? **Recomendado: sim.**"
2. "Nas pendências, tiro os marcadores que só o painel lia, `(até …)`, `(lembrar …)` e `(trava)`, e fico com `(depois de: …)`, `(de: <projeto>)` e `(desde …)`? **Recomendado: sim.** Linha antiga com um desses continua valendo como texto." (Se o plano `pendencias` trouxer prazo de volta no M7, vale o que ele disser.)
3. "Fica o que serve a qualquer serviço de fora, não só ao painel: o `estado.json`, o `B diario`, o `BUTLER_SO_LEITURA` e chamar as skills pelo nome. **Recomendado: fica.**"

O plano segue com as três recomendadas. Com "não" na 1, pule a tarefa inteira; com "não" na 2, pule só o Step 6.

**Files:**
- Modify: `plugins/butler/skills/gerente/lib/regras.py`, `lib/estado.py`, `lib/diario.py` (só docstring, se a Task 1 não tirou), `lib/config.py`, `lib/trava.py` (docstrings), `butler.py` (`cmd_fim` e docstring)
- Modify: `plugins/butler/hooks/sessao.py` (docstring)
- Modify: `plugins/butler/skills/preparar/SKILL.md`, `plugins/butler/skills/preparar/templates/Regras do Butler.md`
- Modify: `plugins/butler/skills/{gerente,garimpo,triagem,fichar,pendencias,consultar,ideia,projeto,programas}/SKILL.md`, `plugins/butler/skills/gerente/references/arquivar.md`
- Modify: `README.md`, `CLAUDE.md`, `docs/como-e-um-pedido.md`, `docs/arquitetura.md`, `docs/roadmap.md`
- Test: `plugins/butler/skills/gerente/tests/test_trava.py`, `test_fichar.py`, `test_fim_e_duvidas.py`

**Interfaces:**
- `Regras` perde `toleradas`; `como_dict()` (e o `regras` do `situacao`) perde a chave `toleradas`.
- `fim`: `ultimo_pedido` leva só `id`, `rotulo`, `inicio`, `fim` e `notas`. `garimpo` e `colhidos` num resumo são aceitos e descartados.

- [ ] **Step 1: Testes que falham**

Em `test_trava.py`, `test_fim_solta_a_trava_e_grava_o_resumo_no_estado`: o resumo continua mandando `garimpo`; troque a asserção `estado["ultimo_pedido"]["garimpo"][0]["veredito"] == "✅"` por:

```python
        assert sorted(estado["ultimo_pedido"]) == ["fim", "id", "inicio", "notas", "rotulo"]
```

Em `test_fichar.py`: renomeie o teste para `test_pedido_que_mexe_numa_lista_e_o_desfazer_mantem_edicao_posterior`, tire `colhidos` do resumo e a asserção sobre ele, e ajuste a docstring (a parte do desfazer fica igual).

Em `test_fim_e_duvidas.py`, dois testes novos:

```python
def test_estado_antigo_com_campos_do_painel_continua_legivel():
    amb = Ambiente()
    try:
        amb.preparar()
        caminho = os.path.join(amb.historico, "estado.json")
        antigo = amb.estado()
        antigo["ultimo_pedido"] = {"id": "p1", "rotulo": "garimpo", "garimpo": [{"url": "https://example.com/a"}],
                                   "colhidos": [{"url": "https://example.com/b"}]}
        antigo["perguntas"] = [{"pergunta": "de quem é?", "nota": None}]
        with open(caminho, "w", encoding="utf-8") as arquivo:
            json.dump(antigo, arquivo)
        assert amb.rodar("situacao")["perguntas"][0]["pergunta"] == "de quem é?"
        amb.rodar("fim", "--token", amb.inicio("outro")["token"])
        estado = amb.estado()
        assert estado["versao"] == 1 and estado["perguntas"][0]["pergunta"] == "de quem é?"
        assert "garimpo" not in estado["ultimo_pedido"]
    finally:
        amb.fechar()


def test_nota_de_regras_com_a_secao_do_painel_continua_lida():
    amb = Ambiente()
    try:
        regras = amb.ler("Sistema/Regras do Butler.md")
        amb.escrever("Sistema/Regras do Butler.md", regras + "\n## Escritas toleradas do painel\n\n"
                     "- `Inbox/` — criar uma nota nova\n\n## Notas protegidas\n\n- `Casa/Cofre.md` — teste\n")
        amb.preparar()
        lidas = amb.rodar("situacao")["regras"]
        assert "toleradas" not in lidas and "Casa/Cofre.md" in lidas["protegidas"]
    finally:
        amb.fechar()
```

Confira os imports do arquivo (`json`, `os`) e como o `apoio.py` grava a nota de regras e o `estado.json` (`amb.historico` é a pasta de estado depois do `preparar`).

Run: os três arquivos. Expected: falha em `test_fim_solta_…` (a chave `garimpo` ainda está em `ultimo_pedido`) e em `test_nota_de_regras_…` (`toleradas` ainda está no dicionário). `test_estado_antigo_…` e o `test_fichar.py` já passam hoje: ficam como trava de compatibilidade, e têm de continuar passando depois do Step 2.

- [ ] **Step 2: Código**

- `butler.py`, `cmd_fim`: o laço `for campo in ("notas", "garimpo", "colhidos")` vira só `notas`.
- `lib/regras.py`: sai `self.toleradas`, o `elif secao == "escritas toleradas do painel"`, a chave em `como_dict` e a linha da docstring. Em "Listas para fichar", "(ex.: o painel)" sai da frase da chave `colheita`.

Run: os três arquivos de teste. Expected: `ALL PASS`.

- [ ] **Step 3: Docstrings**

- `lib/estado.py`: primeira linha "O `estado.json`: o que o `situacao` e um leitor de fora veem do vault sem ler o terminal."; saem `garimpo` e `colhidos` do formato; depois da regra da `versao`, uma frase: "`garimpo` e `colhidos`, que só o painel lia, deixaram de ser gravados em `ultimo_pedido`; eram opcionais, e um arquivo antigo que os tenha continua lido."
- `butler.py`: no `fim`, "(campos `notas`, `perguntas`, …)"; no `aviso`, "(uma consulta por um serviço de fora, por exemplo)"; no rodapé, "estado.py (o formato do estado.json)".
- `hooks/sessao.py`: a última frase da guarda fica "Só as ferramentas do Claude passam por aqui: escritas pelo Bash (o `butler.py`, um `mv`), não."
- `lib/config.py` linha 10, `lib/trava.py` linhas 20, 66 e 89, `lib/diario.py`: "o painel" vira "um leitor de fora", ou a frase sai quando só falava dele.

- [ ] **Step 4: Nota de regras e `preparar`**

- `templates/Regras do Butler.md`: sai a seção `## Escritas toleradas do painel` inteira.
- `preparar/SKILL.md`: sai o item "Escritas toleradas do painel" do passo 2.2. Na seção 4, item novo: "- **A seção `## Escritas toleradas do painel`** de uma nota de regras antiga: não é mais lida. Ofereça tirá-la, com o sim, numa Reforma pequena."

- [ ] **Step 5: Skills**

- `gerente/SKILL.md`:
  - linha 21: sai "as escritas toleradas do painel,";
  - linha 47: "venha da conversa ou do nome de uma skill (`/butler:triagem`, …)";
  - linha 92: sai a frase "Um clique num botão do painel … do mesmo jeito.";
  - linha 131: do "O `garimpo` acrescenta `garimpo`…" até o fim fica "No resumo vão só caminhos, títulos e decisões: nunca conteúdo de nota nem dado sensível. Se `estado_gravado` vier `false`, diga em uma linha que as perguntas pendentes não ficaram gravadas."
- `garimpo/SKILL.md`, passo 9: "`B fim --token <token> --resumo -`, com o JSON do gerente (`notas`, uma por nota criada, e `perguntas`)." Saem a lista `garimpo` do exemplo e a frase do `veredito`.
- `triagem/SKILL.md`, "Fim", passo 1: "Resumo no formato do gerente e `B fim`, com `notas` (cada nota movida, com `de` e `para`) e `perguntas` (…)."
- `fichar/SKILL.md` linha 16: sai "(um painel externo, por exemplo)". Se o plano `triagem` já moveu o arquivo para `triagem/references/`, a edição vai lá.
- `consultar/SKILL.md` linha 21: "Chamada por um serviço de fora, esta skill roda em `claude -p` na pasta do vault, sem gravar sessão; com `BUTLER_SO_LEITURA=1`, o aviso do início da sessão não grava nada."
- `description` de `consultar`, `ideia`, `projeto`, `programas` e `triagem`: sai o trecho ", ou quando o painel chamar `/butler:<skill> …`".
- `ideia/SKILL.md`: sai a linha 36 ("No painel, os botões de estágio…") e o parágrafo da linha 45 ("Pelo painel, a promoção vem…"); confira se a frase seguinte ainda se sustenta sozinha.
- `gerente/references/arquivar.md`: na linha 3 sai ", ou o botão "Arquivar" do painel"; o passo 4 sai, e os seguintes são renumerados.

- [ ] **Step 6: Pendências** (pergunta 2)

`pendencias/SKILL.md`:
- linha 8: "Só esta skill mexe nela.";
- linha 20: "Marcadores no fim, entre parênteses, nesta ordem: `(depois de: …)` (dependência), `(de: <projeto>)` (recado de outro projeto) e, por último e sempre, `(desde AAAA-MM-DD)` (a data em que entrou). Os dois primeiros são opcionais. Um prazo vai no texto do item.";
- "Consultar": "responda agrupado por assunto, com a dependência quando houver";
- sai a linha 40 ("O clique "feito" no painel…").

- [ ] **Step 7: Documentos e roadmap**

- `README.md`: a seção "## Painel" vira "## Uso por um serviço de fora", com o mesmo parágrafo sem a palavra painel ("Um serviço de fora pode ler o `estado.json`…, ler `B diario`… e chamar as skills pelo nome…").
- `CLAUDE.md` do repositório, mapa: "Formato do `estado.json`" (sem "(lido pelo painel)").
- `docs/como-e-um-pedido.md` linha 27: "para que outra sessão não escreva no vault ao mesmo tempo".
- `docs/arquitetura.md` linha 9: sai ", nem o `painel`, que só lê o `estado.json` por fora do plugin".
- `docs/roadmap.md`: sai "Painel mostra propostas pendentes do `explorar`" de Não triadas e sai "Guarda liberar as escritas toleradas do painel" de Recusado; entra em Recusado uma linha só: "- **Painel externo** (ler as propostas do `explorar`; liberar na guarda as escritas toleradas dele): o dono deixou o painel e ficou só no terminal, e o que só o painel usava saiu do plugin. Liberar escrita sem pedido na guarda continua recusado por si só."

- [ ] **Step 8: Verificar**

Run: `grep -rni "painel\|tolerad\|colhidos" plugins/butler README.md CLAUDE.md docs/como-e-um-pedido.md docs/arquitetura.md --include="*.md" --include="*.py" | grep -v UPGRADING.md | grep -v "/tests/"`
Expected: nenhuma linha.
Run: todos os testes e `claude plugin validate plugins/butler`. Expected: `ALL PASS` em cada arquivo, validação sem erro.

- [ ] **Step 9: Commit**

```bash
git add plugins/butler README.md CLAUDE.md docs
git commit -m "feat(butler): tira os restos do painel (escritas toleradas, campos do fim, marcadores sem leitor)"
```

---

### Task 7: versão, histórico e roadmap

**Files:**
- Modify: `plugins/butler/.claude-plugin/plugin.json`
- Modify: `plugins/butler/UPGRADING.md`
- Modify: `docs/roadmap.md` (conferência)

- [ ] **Step 1: Versão**

`version` sobe para a **próxima minor** a partir da que estiver na `main` na hora (há comportamento novo, e nenhum formato deixou de ser legível). Se outro plano desta rodada estiver na mesma release, os itens abaixo entram na seção dele.

- [ ] **Step 2: Seção no `UPGRADING.md`**, no topo, com o número da versão no título e o PR:

```markdown
## <próxima minor> — revisão pelo uso: o que sobrou sem leitor sai, inventário do Claude Code, diário mais completo

- **Removida a skill `ideia-para-inbox`:** nunca foi chamada; a captura por bot foi para "Em espera" no roadmap.
- **Restos do painel:** a seção `## Escritas toleradas do painel` não é mais lida; o `fim` não grava mais `garimpo` nem `colhidos`; as pendências perdem os marcadores `(até …)`, `(lembrar …)` e `(trava)`.
- **`programas`:** inventaria também os plugins, as skills e os MCPs do Claude Code (`inventario_claude.py`), só pelo nome.
- **Diário:** guarda cada negação da guarda e cada erro de uso do `butler.py` (sem o valor de nenhum argumento); `B diario --resumo` conta por tipo. Erro de argumentos passa a sair em JSON, com saída 2.
- **`preparar`:** oferece o molde de dossiê (Status, O que falta, Decisões, Documentos); atalho `.gdoc` não é aberto como arquivo.
- **`atualizar`:** atualiza e confere todos os escopos em que o plugin está instalado.

**Ao atualizar:** nada deixa de ser legível. Quem chamava `/butler:ideia-para-inbox` de um serviço passa a pedir "anota isso: …" (a captura rápida do gerente). A seção `## Escritas toleradas do painel` da nota de regras pode sair (o `butler:preparar`, rodado de novo, oferece); se ficar, é ignorada. Linha de pendência com `(até …)`, `(lembrar …)` ou `(trava)` continua valendo como texto. Um leitor de fora do `estado.json` deixa de receber `ultimo_pedido.garimpo` e `ultimo_pedido.colhidos`; a `versao` continua 1. Para receber a oferta do molde de dossiê, rode o `butler:preparar` de novo.
```

Tire as linhas de R3 ou de R5 se o dono tiver dito "manter".

- [ ] **Step 3: Roadmap**

Confira que as Tasks 5 e 6 deixaram: em Não triadas, nada sobre o painel; em Em espera, a captura por bot; em Recusado, a linha "Painel externo". Nenhum outro item do roadmap foi entregue por este plano.

- [ ] **Step 4: Verificar tudo**

Run: `for t in plugins/butler/hooks/tests/test_*.py plugins/butler/skills/*/tests/test_*.py; do sh plugins/butler/hooks/python.sh "$t"; done && claude plugin validate plugins/butler && claude plugin validate .`
Expected: `ALL PASS` em cada arquivo (o `test_versao_tem_secao_no_historico` confere a seção e o **Ao atualizar**) e as duas validações sem erro.

- [ ] **Step 5: Commit**

```bash
git add plugins/butler/.claude-plugin/plugin.json plugins/butler/UPGRADING.md docs/roadmap.md
git commit -m "chore(butler): versão <próxima minor>"
```

O PR, o merge e a instalação ficam para o pedido explícito do dono.

## Fora deste plano

- Filtro por data no `diario --resumo` ("o uso de hoje"): a spec pede só a contagem por tipo. Se a retrospectiva por dia fizer falta, o `pedidos --desde` do plano `pendencias` (M14) mostra o caminho.
- O campo `notas` do resumo do `fim` também não tem leitor dentro do plugin; a spec nomeia só `garimpo` e `colhidos`, e o plano `mecanica` (S1) mexe no mesmo `fim`.
- "Candidato testado vira adotado" (passar uma ferramenta da lista de candidatos para a de adotadas): apareceu nos achados ao lado do N1, mas não está na lista consolidada.
