# Revisão pelo uso, tema garimpo — plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** o garimpo, a fila e o registro de links param de perguntar o que o dono já respondeu, escrevem nota curta para conteúdo pessoal e leem carrossel pelo Chrome sem a pergunta de sempre.

**Architecture:** duas seções novas e opcionais na nota de regras (`## Pessoa padrão`, `## Fila`), lidas por `lib/regras.py` e expostas pelo `B situacao`; três checagens novas nos scripts do garimpo (`assistir.py` confere o navegador aberto e reconhece post sem vídeo sem depender de maiúsculas; `ja_no_vault.py` lê a coluna `Leitura` do registro e procura nomes de ferramenta); o resto é texto de skill enxugado (`garimpo`, `fila`, `consultar`, `gerente` em uma linha, `preparar`). Nada muda no `butler.py` nem nos hooks.

**Tech Stack:** Python 3 da biblioteca padrão (scripts e testes sem pytest, cada arquivo imprime `ALL PASS`) e Markdown das skills.

**Spec:** [`docs/superpowers/specs/2026-12-02-revisao-do-uso.md`](../specs/2026-12-02-revisao-do-uso.md), itens R1, S4, S5, S6, S7, S8, S9, M12 e M13.

## Global Constraints

- Branch `feat/uso-garimpo` a partir da `main`, entregue por PR. Nunca `git commit --no-verify`. Merge e instalação só com pedido explícito do dono.
- **A nota de regras de versões anteriores continua legível:** as duas seções novas são opcionais; sem elas, `pessoa_padrao` é `None` e `fila` é `{"tamanho_lote": None, "pular": []}`, e nenhuma chave antiga de `como_dict()` muda de nome ou de forma.
- **O registro de links de versões anteriores continua legível:** a coluna `Leitura` é opcional e entra no fim da tabela; `ja_no_vault.py` e `fila.py` seguem lendo um registro sem ela, e a saída do `ja_no_vault.py` sem `--nome` e sem a coluna é idêntica à de hoje.
- Teste primeiro para `lib/regras.py`, `assistir.py` e `ja_no_vault.py`: o teste novo falha antes da mudança. Nos testes de `skills/garimpo/tests/`, a função nova entra também na lista do `if __name__ == "__main__":` (ela é escrita à mão).
- Nada de um vault específico em `plugins/butler/` (nomes de pessoa, de coleção ou de ferramenta reais): os testes usam nomes inventados. O `test_plugin_integrity.py` confere.
- Fonte única: o comportamento mora na skill ou na docstring do componente; README e documentos ganham no máximo uma linha com link.
- Português do Brasil, UTF-8, LF. Sem datas no texto dos documentos.
- Enxugar ao tocar: o que ficar obsoleto no arquivo editado sai na mesma tarefa.
- Versão: a **próxima minor** (há comportamento novo). Outros planos da mesma revisão saem em sequência: use o número que estiver livre na hora.
- Arquivos que outros planos da revisão também tocam, para rebasear com cuidado: `gerente/SKILL.md` (plano `mecanica`; aqui só a parada 3 da seção 4), `lib/regras.py` e o molde da nota de regras (plano `triagem`, item M2, acrescenta outra seção), o passo 9 do `garimpo/SKILL.md` (plano `outros`, item R5, tira a lista `garimpo` do `fim`; este plano não mexe nele) e a `fichar` (plano `triagem`, item R6).

Comando de teste do repositório, citado abaixo como **suíte inteira**:

```bash
for t in plugins/butler/hooks/tests/test_*.py plugins/butler/skills/*/tests/test_*.py; do sh plugins/butler/hooks/python.sh "$t"; done
claude plugin validate plugins/butler
```

Esperado: `ALL PASS` em cada arquivo e a validação sem erro.

## Review Focus

1. **Nota de regras antiga:** sem `## Pessoa padrão` e sem `## Fila`, o `B situacao` responde como antes mais as duas chaves vazias (Task 1, `test_nota_de_regras_antiga_continua_lida`).
2. **Molde não preenchido não vira regra:** valor que começa com `<` (`<valor do campo de pessoa>`, `<coleção>`) é ignorado, senão um vault recém-preparado ganharia uma pessoa padrão de mentira (Task 1).
3. **Pessoa padrão não cala a dúvida de verdade:** conteúdo que indica outra pessoa continua parando; o `CLAUDE.md` do vault continua valendo em conflito (Task 2, texto).
4. **`sem_video` nunca vira `falhou`:** nem no script (comparação sem maiúsculas, Task 7) nem no registro (status `carrossel pendente`, Task 7).
5. **Saída do `ja_no_vault.py` compatível:** sem `--nome` e com registro sem a coluna, os três testes atuais passam sem mudar uma asserção (Tasks 5 e 6).
6. **Nome curto não casa com pedaço de palavra:** `--nome` compara por palavra inteira, sem acento e sem maiúsculas (Task 6).
7. **Nota curta ainda serve à triagem:** continua com `classificacao`, `source` e a linha `**Vale investigar?**`, que a triagem e o resumo do Inbox leem (Task 8).
8. **Itens do dono (S4 e S6):** as tarefas 2 e 7 só começam depois da resposta; com um "não", a tarefa encolhe como a própria tarefa diz.

## Conferência dos itens no código atual

Nenhum item foi descartado. Três já estão resolvidos pela metade, e o plano cobre só o que falta:

- **S7:** o `garimpo/SKILL.md` já diz que no conteúdo pessoal o "Aprofundamento fica curto ou some", mas o passo 5 ainda manda investigar "todo link, de qualquer classificação", e o molde ainda pede Resumo, Pontos principais e Detalhes práticos. Falta o formato curto e pular a pesquisa.
- **S9:** a `fila` já pergunta tamanho de lote e coleções a pular "uma vez por conversa"; o que falta é a resposta sobreviver à conversa. O `fila.py` já aceita `--tamanho-lote` e `--pular`: não muda.
- **M12:** o passo 0 do garimpo já manda procurar os nomes com `Grep`; é regra de texto que o modelo pula, e não distingue a linha `descartado` do registro. Vira checagem do `ja_no_vault.py`.

Itens sem checagem de script, e por quê: R1, S7 e S8 mudam só o que o modelo escreve ou onde o texto mora; não há o que um script confira sem inventar um limite de tamanho de nota.

---

### Task 1: seções `## Pessoa padrão` e `## Fila` na nota de regras (base de S4 e S9)

**Files:**
- Create: `plugins/butler/skills/gerente/tests/test_regras_padroes.py`
- Modify: `plugins/butler/skills/gerente/lib/regras.py` (docstring, `Regras.__init__`, `como_dict`)
- Modify: `plugins/butler/skills/preparar/templates/Regras do Butler.md` (duas seções antes de `## Modo sem supervisão`)
- Modify: `plugins/butler/skills/preparar/SKILL.md` (seção 2, passo 2: dois itens)

**Interfaces:**
- Formato na nota:
  - `## Pessoa padrão`: um item `` - `<valor>` — <explicação> ``. Vale o primeiro item com trecho em código.
  - `## Fila`: `` - tamanho do lote: `<N>` `` (inteiro maior que zero; outro valor conta como não declarado) e um item `` - pular: `<nome do bloco>` — <motivo> `` por bloco.
- Produces: `Regras.pessoa_padrao` (`str` ou `None`), `Regras.fila` (`{"tamanho_lote": int | None, "pular": [str]}`), e as chaves `pessoa_padrao` e `fila` em `como_dict()`, que o `B situacao` devolve em `regras`.

- [ ] **Passo 1: teste que falha.** Em `test_regras_padroes.py`, no estilo de `test_fichar.py` (`from apoio import REGRAS, Ambiente, rodar_testes`; a nota de regras montada com `REGRAS.replace("## Caminhos", <seções> + "## Caminhos")`; `amb.preparar()`; `amb.rodar("situacao")["regras"]`):
  - `test_situacao_traz_pessoa_padrao_e_fila`: com `## Pessoa padrão\n\n- \`fulano\` — quem usa o vault\n` e `## Fila\n\n- tamanho do lote: \`15\`\n- pular: \`Bloco A\` — não processar\n- Pular: \`Bloco B\`\n`, espera `regras["pessoa_padrao"] == "fulano"` e `regras["fila"] == {"tamanho_lote": 15, "pular": ["Bloco A", "Bloco B"]}`.
  - `test_nota_de_regras_antiga_continua_lida`: com o `REGRAS` do `apoio.py` sem mudança, espera `regras["pessoa_padrao"] is None`, `regras["fila"] == {"tamanho_lote": None, "pular": []}` e `regras["caminhos"]["indice"] == "Início.md"`.
  - `test_molde_nao_preenchido_e_valor_invalido_nao_valem`: com `` - `<valor do campo de pessoa>` ``, `` - tamanho do lote: `vinte` `` e `` - pular: `<coleção>` ``, espera `pessoa_padrao is None`, `tamanho_lote is None` e `pular == []`.
- [ ] **Passo 2: rodar e ver falhar.** `sh plugins/butler/hooks/python.sh plugins/butler/skills/gerente/tests/test_regras_padroes.py` → `KeyError: 'pessoa_padrao'`.
- [ ] **Passo 3: implementar em `regras.py`.** No `__init__`, `self.pessoa_padrao = None` e `self.fila = {"tamanho_lote": None, "pular": []}`. No laço, antes do bloco de `caminhos`, dois ramos que terminam em `continue`: `secao == "pessoa padrao"` (primeiro trecho em código que não começa com `<`) e `secao == "fila"` (o mesmo `par` de `Caminhos`, com o nome passado por `sem_acento`: `tamanho do lote` só com `isdigit()` e maior que zero; `pular` acrescenta à lista se não começar com `<`). `como_dict()` ganha as duas chaves. Na docstring do módulo, um item para cada seção, no formato dos outros.
- [ ] **Passo 4: rodar e ver passar.** O mesmo comando → `ALL PASS`. Rode também `test_fichar.py`, `test_nuvem.py` e `test_revisar_estrutura.py` (leem `situacao`) → `ALL PASS`.
- [ ] **Passo 5: molde.** No molde, antes de `## Modo sem supervisão`:
  - `## Pessoa padrão`, com uma frase ("De quem é uma nota nova quando o conteúdo não indica outra pessoa. Tire a seção se o vault não usa o campo de pessoa ou se você prefere ser perguntado.") e o item `` - `<valor do campo de pessoa>` — <quem é> ``.
  - `## Fila`, com uma frase ("O que a `butler:fila` não pergunta de novo. Tire a seção se não há fila de links.") e os itens `` - tamanho do lote: `<N>` `` e `` - pular: `<nome do bloco>` — <motivo> ``.
- [ ] **Passo 6: `preparar/SKILL.md`,** seção 2, passo 2, dois itens depois de "Listas para fichar": **Pessoa padrão** (se o `CLAUDE.md` do vault define o campo de pessoa, pergunte quem é o padrão; uma pessoa só usa o vault: é ela; sem o campo, tire a seção) e **Fila** (tire a seção; a `butler:fila` propõe as linhas no primeiro lote).
- [ ] **Passo 7: suíte inteira** → `ALL PASS`.
- [ ] **Passo 8: commit.** `git commit -m "feat(butler): pessoa padrão e fila na nota de regras"`

---

### Task 2: S4 — a pergunta do dono da nota só quando o conteúdo indicar outra pessoa

**Decisão do dono antes de começar:** "Uma nota nova pode nascer com a pessoa declarada em `## Pessoa padrão` da nota de regras, sem perguntar, ficando a pergunta só para quando o conteúdo indicar outra pessoa (o nome dela, um assunto que é só dela)?" **Recomendado: sim.** Sem a seção declarada, tudo fica como hoje. Com um "não", esta tarefa não é feita, e a Task 1 perde a seção `## Pessoa padrão` (parser, teste, molde e `preparar`).

**Files:**
- Modify: `plugins/butler/skills/gerente/SKILL.md` (seção 4, parada 3)
- Modify: `plugins/butler/skills/garimpo/SKILL.md` (passo 7, "Formato da nota": campo `pessoa` e item "Dono da nota")
- Modify: `plugins/butler/skills/fila/SKILL.md` (item "De quem são as notas")

**Interfaces:**
- Consumes: `regras.pessoa_padrao` do `B situacao` (Task 1).

- [ ] **Passo 1: gerente, parada 3.** Passa a ser: "**Dúvida de dono ou de destino:** pasta de destino incerta, ou o dono da nota (campo de pessoa, se o vault usa) ambíguo. Com `regras.pessoa_padrao` declarada, a nota nova nasce com ela sem perguntar; a parada fica para quando o conteúdo indicar outra pessoa." Uma frase a mais, nada além disso neste arquivo.
- [ ] **Passo 2: garimpo.** No passo 7, "pedir o dono da nota (...) se não estiver claro" vira "o dono da nota é `regras.pessoa_padrao`, se declarada (parada 3 do gerente)"; na lista de paradas do preâmbulo, "a do dono" vira "a do dono, quando não há pessoa padrão ou o conteúdo indica outra pessoa". Em "Formato da nota", o item "Dono da nota" passa a dizer o mesmo em uma linha e mantém "reaproveite a resposta que o usuário já deu na conversa".
- [ ] **Passo 3: fila.** O item "De quem são as notas" vira: com `regras.pessoa_padrao`, não pergunte; sem ela, pergunte uma vez no começo e ofereça gravar a seção (o texto exato da linha, só com o sim, como a seção 7 do gerente manda). O trecho sobre blocos de pessoas diferentes fica.
- [ ] **Passo 4: conferir num vault de teste.** Numa cópia de vault com `## Pessoa padrão` declarada, peça "anota que troquei a lâmpada da sala": a nota nasce com a pessoa, sem pergunta. Tire a seção e repita: a pergunta volta.
- [ ] **Passo 5: suíte inteira** → `ALL PASS`.
- [ ] **Passo 6: commit.** `git commit -m "feat(butler): nota nova nasce com a pessoa padrão do vault"`

---

### Task 3: S9 — a fila não pergunta de novo e abre um pedido por lote

**Files:**
- Modify: `plugins/butler/skills/fila/SKILL.md` (passo a passo inteiro)
- Modify: `plugins/butler/skills/garimpo/SKILL.md` (passo 7, uma frase)

**Interfaces:**
- Consumes: `regras.fila.tamanho_lote` e `regras.fila.pular` do `B situacao` (Task 1). O `fila.py` não muda.

- [ ] **Passo 1: tirar o preâmbulo próprio da fila.** O passo 1 ("Preâmbulo do gerente, rótulo `fila: continuar`") sai: achar o próximo lote só lê (o `fila.py` não altera nada). No lugar, uma frase no começo do passo a passo: "**Um pedido por lote.** A fila não abre pedido: cada lote é um pedido inteiro do `butler:garimpo`, do `B inicio` (rótulo `garimpo: fila — <bloco>`) ao `B fim`. Ao encadear o lote seguinte, ou ao voltar de uma compactação da conversa, o `fim` anterior já soltou a trava: rode `B inicio` de novo antes de gravar qualquer coisa, senão a guarda barra a escrita."
- [ ] **Passo 2: tamanho de lote e blocos a pular.** No passo do `fila.py`, o texto "pergunte a lista uma vez por conversa" e "Tamanho do lote: pergunte uma vez" vira: use `regras.fila.tamanho_lote` e um `--pular` para cada item de `regras.fila.pular`, sem perguntar. Sem a seção `## Fila`, pergunte as duas coisas juntas uma vez (sugestão de lote: 15 a 25) e, na mesma pergunta, ofereça gravar a resposta em `## Fila` da nota de regras, com as linhas exatas; com o sim, grave num pedido Direto do gerente antes do primeiro lote. Sem `tamanho do lote` declarado e sem resposta, vale o padrão do script (20).
- [ ] **Passo 3: triagem periódica sem pergunta de montagem.** No passo da triagem com escopo, "sugestão: 50, ou o que o usuário preferir — pergunte uma vez" vira o valor fixo "a cada 50 notas novas".
- [ ] **Passo 4: garimpo, passo 7.** Depois de "Antes da primeira escrita (...) rode o preâmbulo", uma frase: "Num lote encadeado pela `butler:fila`, cada lote tem o seu `inicio` e o seu `fim`."
- [ ] **Passo 5: enxugar.** A frase "(como o garimpo já faz)" e o que mais repetir o que as Tasks 2 e 3 mudaram saem. Renumere os passos e confira as referências cruzadas dentro do arquivo.
- [ ] **Passo 6: conferir num vault de teste.** Com uma nota de fila de 3 links em 2 blocos e `## Fila` declarada (`tamanho do lote: 2`, `pular` com um dos blocos), `fila.py` com os valores de `situacao` devolve o bloco certo; sem a seção, a skill pergunta e propõe as linhas.
- [ ] **Passo 7: suíte inteira** → `ALL PASS`.
- [ ] **Passo 8: commit.** `git commit -m "feat(butler): fila lê lote e blocos a pular da nota de regras"`

---

### Task 4: S5 — `assistir.py` confere se o navegador dos cookies está aberto

**Files:**
- Modify: `plugins/butler/skills/garimpo/tests/test_assistir.py`
- Modify: `plugins/butler/skills/garimpo/scripts/assistir.py`
- Modify: `plugins/butler/skills/garimpo/SKILL.md` ("Antes de começar", passo 1, passo 2)

**Interfaces:**
- Produces: `assistir.navegador_aberto(nome, executar=subprocess.run) -> bool` e a chave `navegador_aberto` no topo do `resultado.json`, ao lado de `saida` e `itens`. O script não para por isso: só informa.

- [ ] **Passo 1: teste que falha.** `test_navegador_aberto`, com `executar` falso (independe do sistema):
  - devolve `CompletedProcess(cmd, 0, "firefox.exe  1234 Console", "")` → `True`;
  - devolve `CompletedProcess(cmd, 1, "INFO: No tasks are running which match the specified criteria.", "")` → `False`;
  - levanta `OSError` → `False` (não dá para saber: não acusa).
- [ ] **Passo 2: rodar e ver falhar.** `sh plugins/butler/hooks/python.sh plugins/butler/skills/garimpo/tests/test_assistir.py` → `AttributeError: ... 'navegador_aberto'`.
- [ ] **Passo 3: implementar.**

  ```python
  def navegador_aberto(nome, executar=subprocess.run):
      """True se o navegador dos cookies tem processo aberto; False também quando não dá para saber."""
      cmd = (["tasklist", "/FI", "IMAGENAME eq %s.exe" % nome, "/NH"] if os.name == "nt" else ["pgrep", "-x", nome])
      try:
          r = executar(cmd, capture_output=True, text=True, timeout=10)
      except (OSError, subprocess.TimeoutExpired):
          return False
      # o tasklist sai com 0 mesmo sem achar nada: vale o nome na saída
      return r.returncode == 0 and (os.name != "nt" or nome.lower() in (r.stdout or "").lower())
  ```

  No `main()`, `aberto = navegador_aberto(a.navegador)` antes do laço, e o JSON final vira `{"saida": saida, "navegador_aberto": aberto, "itens": resultados}`. A docstring do módulo ganha uma frase.
- [ ] **Passo 4: rodar e ver passar** → `ALL PASS`.
- [ ] **Passo 5: skill.** Em "Antes de começar", o item do Instagram perde "Avise isso antes de rodar" e ganha: "Não pergunte se o Firefox está fechado: o `assistir.py` confere e devolve `navegador_aberto`. Só com `navegador_aberto: true` **e** um link do Instagram em `falhou`, peça para fechar o Firefox e rode de novo só os que falharam." No passo 1, `navegador_aberto` entra na descrição do `resultado.json`; no passo 2, o `falhou` aponta para essa regra.
- [ ] **Passo 6: suíte inteira** → `ALL PASS`.
- [ ] **Passo 7: commit.** `git commit -m "feat(butler): assistir confere o navegador aberto em vez de perguntar"`

---

### Task 5: M13 — o registro de links guarda como o link foi lido

**Files:**
- Modify: `plugins/butler/skills/garimpo/tests/test_ja_no_vault.py`
- Modify: `plugins/butler/skills/garimpo/scripts/ja_no_vault.py` (`registro()` e docstring)
- Modify: `plugins/butler/skills/garimpo/SKILL.md` (passo 0 e passo 7, item "Registro de links")
- Modify: `plugins/butler/skills/preparar/SKILL.md` (seção 3, item "Registro de links")

**Interfaces:**
- Coluna opcional `Leitura` na tabela do registro (o cabeçalho comparado sem acento e sem maiúsculas), em qualquer posição depois das três primeiras. Valor: `<tipo>, <meio>`, com tipo `reel` (tinha vídeo) ou `post` (sem vídeo) e meio `vídeo`, `chrome` ou `prints`; link ainda não lido fica só com o tipo (`post`).
- Produces: `registro()` devolve, por código, `{"status", "destino"}` e, quando a tabela tem a coluna e a célula não está vazia, também `"leitura"`.

- [ ] **Passo 1: teste que falha.** `test_registro_com_coluna_leitura`: registro com o cabeçalho `| Código | Status | Destino (nota) | Registrado em | Leitura |` e as linhas `| AbCdE12345x | no Inbox | Nota A | 2026-01-01 | post, chrome |` e `| FgHiJ67890y | triado | Nota B | 2026-01-01 |` (linha antiga, sem a célula). Espera `resultado[0]["registro"] == {"status": "no Inbox", "destino": "Nota A", "leitura": "post, chrome"}` e `resultado[1]["registro"] == {"status": "triado", "destino": "Nota B"}`.
- [ ] **Passo 2: rodar e ver falhar.** `sh plugins/butler/hooks/python.sh plugins/butler/skills/garimpo/tests/test_ja_no_vault.py` → `AssertionError` (falta `leitura`).
- [ ] **Passo 3: implementar.** Em `registro()`, a linha de cabeçalho (a que hoje é pulada por `celulas[1].lower() == "status"`) passa a guardar o índice da célula cujo texto sem acento e em minúsculas é `leitura`; nas linhas de dado, com o índice achado e a célula preenchida, a entrada ganha `leitura`. A docstring diz a coluna e os valores.
- [ ] **Passo 4: rodar e ver passar** → `ALL PASS`, com `test_registro_e_frontmatter` intacto (prova que o registro antigo responde igual). Rode `test_fila.py` → `ALL PASS` (o `fila.py` lê só a primeira coluna).
- [ ] **Passo 5: garimpo.** No passo 7, o item "Registro de links" ganha: "Se a tabela tem a coluna `Leitura`, preencha `<tipo>, <meio>` (`reel, vídeo`; `post, chrome`; `post, prints`; só `post` enquanto o carrossel está pendente) e atualize a célula quando um pendente for lido. Tabela sem a coluna: grave a linha como antes e diga uma vez, no resumo, que a coluna pode ser acrescentada." No passo 0, onde descreve o campo `registro`, cite `leitura`: é por ele que se responde "quais carrosséis já foram lidos, e como".
- [ ] **Passo 6: `preparar`,** seção 3, item "Registro de links": além dos status, propor a coluna `Leitura` no fim da tabela (muda só o cabeçalho e a linha separadora; as linhas antigas ficam como estão).
- [ ] **Passo 7: suíte inteira** → `ALL PASS`.
- [ ] **Passo 8: commit.** `git commit -m "feat(butler): coluna Leitura no registro de links"`

---

### Task 6: M12 — `ja_no_vault.py` procura o nome da ferramenta, inclusive no que foi descartado

**Files:**
- Modify: `plugins/butler/skills/garimpo/tests/test_ja_no_vault.py`
- Modify: `plugins/butler/skills/garimpo/scripts/ja_no_vault.py` (`main()`, função nova `por_nome`, docstring)
- Modify: `plugins/butler/skills/garimpo/SKILL.md` (passo 0, passo 5, "Onde cada nota vai" regra 1)

**Interfaces:**
- Uso: `ja_no_vault.py <vault> [--registro <nota>] [--lista <lista> ...] [--nome <nome> ...] [URL ...]`. Com `--nome`, as URLs passam a ser opcionais (pelo menos uma URL ou um nome).
- Produces: depois dos itens das URLs, um item por nome: `{"nome": <nome>, "notas": [<caminhos>], "registro": [{"codigo", "status", "destino"}], "descartado": <bool>}`.
  - `notas`: notas cujo nome de arquivo ou texto inteiro traz o nome como palavra inteira, sem contar acento nem maiúsculas; a nota do registro fica fora daqui.
  - `registro`: linhas do registro cujo destino traz o nome, do mesmo jeito.
  - `descartado`: alguma dessas linhas tem `descartad` no status ou no destino (a triagem grava `descartado` no status ou "descartada" no destino, conforme a nota do registro).

- [ ] **Passo 1: teste que falha.** `test_nome_de_ferramenta_no_vault_e_no_registro`: vault com `Ferramentas/Lista.md` (corpo: `- **Zetaflux**: editor de fluxos.`), `Outra.md` (corpo: `Zetafluxos não é a mesma coisa.`) e o registro com `| AbCdE12345x | descartado | Ômegatool (descartada) | 2026-01-01 |`. Roda com `--registro Sistema/Registro.md --nome Zetaflux --nome omegatool` e sem URL. Espera:
  - item de `Zetaflux`: `notas == ["Ferramentas/Lista.md"]` (palavra inteira: `Outra.md` fica fora), `registro == []`, `descartado is False`;
  - item de `omegatool`: `notas == []` (o registro não conta como nota), `registro == [{"codigo": "AbCdE12345x", "status": "descartado", "destino": "Ômegatool (descartada)"}]`, `descartado is True`.
- [ ] **Passo 2: rodar e ver falhar** → o script sai com a mensagem de uso (`CalledProcessError`).
- [ ] **Passo 3: implementar.** `--nome` lido como o `--lista`. Uma função `por_nome(vault, nomes, registrados, nota_registro)` com uma passada pelo vault (mesmo `os.walk` e `IGNORAR` do `indice`), normalizando com `unicodedata` (o script roda com `-I` e não importa a `lib/`) e casando por `(?<!\w)<nome>(?!\w)`. A mensagem de uso e a docstring ganham o `--nome`.
- [ ] **Passo 4: rodar e ver passar** → `ALL PASS`, com os testes antigos sem mudar asserção.
- [ ] **Passo 5: skill.** No passo 0, a frase final ("no passo 5, os nomes (...) `Grep` pelo nome exato") vira: "Depois de assistir, antes de investigar (passo 5), rode o mesmo script com um `--nome` para cada ferramenta ou repositório citado." No passo 5, um item novo no começo: "**Já passou pelo vault?** Nome com `descartado: true`: não recomende de novo; o 'Vale investigar?' diz 'já descartado antes' com o destino da linha, e a pesquisa daquele nome é pulada, salvo pedido. Nome com `notas`: a nota nova liga a existente (regras de 'Onde cada nota vai')." Em "Onde cada nota vai", a regra 1 aponta para o script em vez de repetir "busque os nomes exatos".
- [ ] **Passo 6: suíte inteira** → `ALL PASS`.
- [ ] **Passo 7: commit.** `git commit -m "feat(butler): garimpo confere o nome da ferramenta no vault e nos descartados"`

---

### Task 7: S6 — carrossel pelo Chrome por padrão, com prévia; `sem_video` nunca vira `falhou`

**Decisão do dono antes de começar:**
1. "Post sem vídeo (carrossel): leio pelo Claude in Chrome por padrão, sem perguntar 'prints ou Chrome?', conferindo antes se a extensão está conectada; mostro uma prévia de uma linha por post e leio inteiro só os que você mandar; prints ficam para quando o Chrome não estiver conectado?" **Recomendado: sim.**
2. "Com isso decidido, o item 'salvos do Instagram' sai do Backlog e vai para 'Em espera', com o sinal 'próxima exportação dos salvos'?" **Recomendado: sim** (a fila do dono acabou e não há exportação nova).

Com "não" na primeira, ficam só os passos 1 a 4 (o defeito do `sem_video`) e o passo 6 sem a troca do padrão. Com "não" na segunda, o item fica no Backlog, só sem a frase "falta uma decisão do dono".

**Files:**
- Modify: `plugins/butler/skills/garimpo/tests/test_assistir.py`
- Modify: `plugins/butler/skills/garimpo/scripts/assistir.py` (`processar`, `metadados`)
- Modify: `plugins/butler/skills/garimpo/SKILL.md` (descrição, passo 1b, passo 2, passo 7)
- Modify: `docs/superpowers/salvos-do-instagram.md`
- Modify: `docs/roadmap.md`

**Interfaces:**
- `status` do `resultado.json`: `sem_video` para todo post sem vídeo, com os marcadores comparados sem maiúsculas.
- Produces (se o passo 4 confirmar): `legenda` em cada item do `resultado.json`, até 300 caracteres da legenda do post, vazia quando o `yt-dlp` não a devolve.

- [ ] **Passo 1: teste que falha.** `test_sem_video_sem_depender_de_maiusculas`: `_processar("## Unavailable evidence\n\n- yt-dlp failed: no video formats found\n", codigo=1)` → `status == "sem_video"`. (No uso, quatro carrosséis ficaram como `falhou` com esse erro em minúsculas.)
- [ ] **Passo 2: rodar e ver falhar** → `AssertionError` com `status: falhou`.
- [ ] **Passo 3: implementar.** Em `processar`, a comparação com `SEM_VIDEO` passa a ser feita em minúsculas dos dois lados. Rodar → `ALL PASS`.
- [ ] **Passo 4: legenda para a prévia (com conferência antes).** Confira, com o dono logado no Firefox, num post real sem vídeo: `yt-dlp --dump-json --skip-download --no-playlist --ignore-no-formats-error --cookies-from-browser firefox <url>`. 
  - **Devolve JSON com `description`:** escreva `test_metadados_traz_a_legenda` (o `executar` falso devolve `INFO` mais `"description": "x" * 400`; espera `len(m["legenda"]) == 300` e `"--ignore-no-formats-error" in chamadas[0]`), veja falhar, acrescente a opção ao comando de `metadados`, o campo `legenda` ao que ela devolve e ao item de `processar` (`meta.get("legenda", "")`), e veja passar.
  - **Não devolve:** pule este passo; a prévia vem só do Chrome (passo 6) e o campo `legenda` não existe. Registre o resultado na descrição do PR.
- [ ] **Passo 5: suíte dos scripts** → `test_assistir.py` `ALL PASS`.
- [ ] **Passo 6: skill, passo 2, status `sem_video`.** Substitua o item inteiro por:
  - **Nunca é falha:** no registro, `carrossel pendente` (coluna `Leitura`: `post`), nunca `falhou`, e nada de "link corrompido".
  - **Prévia antes de ler:** uma linha por post (autor e do que se trata), tirada da `legenda` do `resultado.json` quando houver, ou só da legenda da página aberta no Chrome. Mostre as prévias e espere o dono dizer quais ler inteiros; os outros ficam `descartado` no registro, sem nota. Num lote, as prévias entram no plano, junto com as notas dos vídeos, que seguem normalmente.
  - **Ler pelo Claude in Chrome, sem perguntar o meio:** carregue as ferramentas `mcp__claude-in-chrome__*` com o ToolSearch, siga a skill `chrome-browser` e confira primeiro se a extensão responde (uma chamada de leitura, como listar as abas). Nunca faça login nem digite credenciais; tela de login: pare e avise.
  - **Plano B, prints:** extensão sem responder: diga isso em uma linha e peça os prints na ordem do carrossel, ou que o dono conecte a extensão. Sem nenhum dos dois, o link fica `carrossel pendente`.
  - Depois de lido, a coluna `Leitura` vira `post, chrome` ou `post, prints`.
  
  No passo 1b, a página que exige login ou JavaScript aponta para este item ("leia pelo Claude in Chrome, como no `sem_video`"), sem a palavra "ofereça". Na descrição da skill, "vira pedido de prints ou leitura pelo Claude in Chrome" vira "é lido pelo Claude in Chrome depois de uma prévia". No passo 7, a lista de paradas do garimpo ganha "a prévia do post sem vídeo".
- [ ] **Passo 7: `salvos-do-instagram.md`.** O item "Posts sem vídeo (carrosséis): pendente" vira uma linha: decidido, com link para o passo 2 do `garimpo/SKILL.md` (sem copiar o comportamento). O item "Dono da nota" aponta para `## Pessoa padrão` da nota de regras. O item "Volume e coleções" cita que blocos a pular ficam em `## Fila`.
- [ ] **Passo 8: roadmap.** No item "salvos do Instagram", sai "Ficou de fora da 0.1.0 porque falta uma decisão do dono: como ler os posts sem vídeo (carrosséis)". Com o sim da decisão 2, o item vai para "Em espera", com o sinal "volta na próxima exportação dos salvos" e sem o rótulo "Melhoria —" do Backlog.
- [ ] **Passo 9: conferir num vault de teste.** Com um `resultado.json` montado à mão com um item `sem_video`, o garimpo mostra a prévia, não pergunta "prints ou Chrome?" e grava `carrossel pendente` no registro.
- [ ] **Passo 10: suíte inteira** → `ALL PASS`.
- [ ] **Passo 11: commit.** `git commit -m "feat(butler): carrossel pelo Chrome com prévia; sem_video nunca vira falhou"`

---

### Task 8: R1 e S7 — sai a nota índice do garimpo; conteúdo pessoal nasce numa nota curta

**Files:**
- Modify: `plugins/butler/skills/garimpo/SKILL.md` (descrição, passos 5, 6, 7, 8 e 11, "Um link ou vários", "Formato da nota")

**Interfaces:**
- **Nota completa** (o formato de hoje, com pesquisa): só para `ideia de projeto`, `ferramenta` e `referência`.
- **Nota curta** (sem pesquisa e sem narração): toda outra classificação (`filme`, `viagem`, `receita`, `treino`, `casa`, `outro` e as que o vault declarar em `regras.colheita`, como `restaurante`):

  ```
  ---
  <o mesmo frontmatter, com classificacao e source>
  ---

  # <título>

  **Vale investigar?** <veredito e, na mesma frase, o que é: o prato, o filme, o lugar, a dica>

  ## Veja também
  ```

  O link fica no `source`. Nada de "quem postou", duração, momentos do vídeo, ingredientes ou etiquetas de confiança.
- A nota curta vira completa só a pedido ("detalha", "pega a receita inteira", "pesquisa esse").

- [ ] **Passo 1: R1, tirar a nota índice.** Saem: a frase "No plano, ofereça ao usuário criar também uma nota índice `Ideias do Instagram (AAAA-MM-DD)` (...)" de "Um link ou vários"; "e a oferta da nota índice" e ", a nota índice" do passo 7; `<nota índice, se mudou nesta nota>` do comando do passo 8; "e no índice" do item "Tema". Conferir: `grep -n -i "índice" plugins/butler/skills/garimpo/SKILL.md` → nenhuma linha.
- [ ] **Passo 2: S7, classificar antes de investigar.** O passo 5 abre com: "**Investigar o que o vídeo cita,** só nos links de classificação `ideia de projeto`, `ferramenta` ou `referência` (classifique antes, pelo passo 6). Nos outros, pule este passo: a nota é a curta." Sai o item "Vídeo que não é de tecnologia (...)". O passo 6 perde "a classificação provisória", ganha "ou outra classificação que `regras.colheita` declarar" na lista e uma frase dizendo qual formato cada classificação usa. Os números dos passos não mudam (outras seções os citam).
- [ ] **Passo 3: S7, formato.** Em "Formato da nota", o molde curto acima entra como "Nota curta", antes do molde completo, com a regra de quando vale cada um e a frase do pedido que a completa. Saem: o item "Conteúdo pessoal (...) a seção Aprofundamento fica curta ou some", a subseção "receita, treino, viagem, casa: `### Detalhes práticos`" e o exemplo `0:12 forno a 200 °C` (troque por um de tecnologia). O item "Vale investigar?" diz que vale para os dois formatos.
- [ ] **Passo 4: S7, o que cita o formato.** Na descrição da skill, "investiga o que o conteúdo cita (...) e grava no Inbox uma nota com (...)" passa a dizer as duas saídas em uma frase (link de tecnologia: pesquisa e nota completa; conteúdo pessoal: nota curta, sem pesquisa). No passo 11, "o que a pesquisa confirmou (...)" vale só para as notas completas. Em "Um link ou vários", o plano do lote diz o formato de cada nota. Na regra 5 de "Onde cada nota vai", nada muda.
- [ ] **Passo 5: conferir a `fichar` e a triagem sem editar.** A `fichar` diz "A frase diz só o que a nota do Inbox já tinha": com a nota curta, é a frase do "Vale investigar?". A triagem lê `classificacao` e o veredito, que continuam. Se o plano `triagem` (R6) já tiver movido a `fichar` para `references/`, confira lá.
- [ ] **Passo 6: conferir num vault de teste.** Com um `resultado.json` de um Reel de receita (pode ser montado à mão, com transcrição curta), a nota do Inbox sai com o frontmatter, o título, a linha "Vale investigar?" e "Veja também", sem pesquisa na web. Com "detalha essa", vira a completa.
- [ ] **Passo 7: suíte inteira** → `ALL PASS`.
- [ ] **Passo 8: commit.** `git commit -m "feat(butler): garimpo sem nota índice e com nota curta para conteúdo pessoal"`

---

### Task 9: S8 — o resumo do Inbox passa para a `consultar`

**Files:**
- Modify: `plugins/butler/skills/consultar/SKILL.md` (descrição e seção nova)
- Modify: `plugins/butler/skills/garimpo/SKILL.md` (descrição, abertura, "Formato da nota", seção final)
- Modify: `README.md` (linha da `consultar` na tabela)

- [ ] **Passo 1: `consultar`.** A descrição ganha os gatilhos que saem do garimpo: `"o que tem no Inbox?", "o que vale investigar?", "resume o Inbox"`. Seção nova no fim, `## O que tem no Inbox`, com os quatro passos da seção "Resumo do Inbox" do garimpo, enxugados: listar as notas do Inbox com as subpastas; de cada uma, o título e a frase depois de `**Vale investigar?**` (sem a frase: "não avaliada"); uma tabela por subpasta com **Nota** e **Vale investigar?**, começando pelo veredito (✅, 🤔, ❌); fechar com as 3 que mais valem e quantas estão sem avaliação. A menção a notas `type: indice` sai (R1). O "só lê" do topo da skill já cobre a última frase.
- [ ] **Passo 2: `garimpo`.** Saem: da descrição, "e também quando ele perguntar o que tem no Inbox, o que vale investigar ou pedir o resumo do Inbox"; o bloco "Dois modos" da abertura (fica só o parágrafo "Transforma links em notas (...)"); a seção `## Resumo do Inbox` inteira. Em "Formato da nota", "É ela que o modo 'Resumo do Inbox' e a triagem leem" vira "É ela que a `butler:consultar` (resumo do Inbox) e a triagem leem".
- [ ] **Passo 3: README.** A linha da `consultar` vira: `Responde "o que eu sei sobre X?" com os links das notas e resume o Inbox; só lê`.
- [ ] **Passo 4: conferir.** `grep -rn "Resumo do Inbox" plugins/butler README.md docs/como-e-um-pedido.md` → nenhuma linha fora da `consultar`. `sh plugins/butler/hooks/python.sh plugins/butler/hooks/tests/test_plugin_integrity.py` → `ALL PASS` (as duas descrições continuam com mais de 80 caracteres).
- [ ] **Passo 5: commit.** `git commit -m "refactor(butler): resumo do Inbox mora na consultar"`

---

### Task 10: versão, histórico e roadmap

**Files:**
- Modify: `plugins/butler/.claude-plugin/plugin.json` (`version`: a próxima minor)
- Modify: `plugins/butler/UPGRADING.md` (seção nova no topo)
- Modify: `docs/roadmap.md` (se sobrou algo do passo 8 da Task 7)

- [ ] **Passo 1: versão.** Suba a `version` para a próxima minor livre (confira a `main`: outros planos da revisão podem ter subido antes).
- [ ] **Passo 2: `UPGRADING.md`.** Seção `## <versão> — garimpo pelo uso`, com uma linha de origem (a [revisão pelo uso](../../docs/superpowers/specs/2026-12-02-revisao-do-uso.md)), o PR (sem link com o nome do dono: o teste de integridade barra) e os itens:
  - **Nota de regras:** `## Pessoa padrão` e `## Fila`, opcionais.
  - **`garimpo`:** nota curta para conteúdo pessoal; sem oferta de nota índice; sem pergunta do Firefox; carrossel pelo Chrome com prévia, `sem_video` nunca vira `falhou`; nome de ferramenta conferido no vault e nos descartados; coluna `Leitura` no registro.
  - **`fila`:** lê lote e blocos a pular da nota de regras; um pedido por lote.
  - **`consultar`:** responde "o que tem no Inbox?".
  
  **Ao atualizar:** a nota de regras e o registro de links de antes continuam valendo sem mudança. Para deixar de responder às mesmas perguntas, peça ao Butler, cada um com o seu sim: "declara a pessoa padrão na nota de regras", "guarda o tamanho do lote e os blocos a pular da fila" e "acrescenta a coluna Leitura no registro de links" (as linhas antigas ficam sem a célula). Se o `CLAUDE.md` do vault manda perguntar o dono de cada nota, ou quem está usando a sessão, ele continua valendo: tire a regra de lá para o padrão passar a valer. "O que tem no Inbox?" passa a ser respondido pela `butler:consultar`. Notas do Inbox no formato longo de antes são triadas como sempre.
- [ ] **Passo 3: roadmap.** Confira que o item "salvos do Instagram" está como a Task 7 deixou. Nenhum outro item do roadmap é entregue por este plano.
- [ ] **Passo 4: suíte inteira e validação.**

  ```bash
  for t in plugins/butler/hooks/tests/test_*.py plugins/butler/skills/*/tests/test_*.py; do sh plugins/butler/hooks/python.sh "$t"; done
  claude plugin validate plugins/butler
  claude plugin validate .
  ```

  Esperado: `ALL PASS` em todos (o `test_versao_tem_secao_no_historico` confere a seção e o "Ao atualizar") e as duas validações sem erro.
- [ ] **Passo 5: commit.** `git commit -m "chore(butler): versão <versão>"`
- [ ] **Passo 6: PR.** Abra o PR da `feat/uso-garimpo`, com o resultado do passo 4 da Task 7 (a legenda vem ou não pelo `yt-dlp`) e as respostas do dono às decisões das Tasks 2 e 7. Merge só com pedido explícito do dono.
