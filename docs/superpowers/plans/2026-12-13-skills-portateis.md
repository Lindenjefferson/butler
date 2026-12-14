# Skills portáteis — plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Gerar, a partir das skills do plugin, as versões portáteis de `gerente`, `triagem`, `pendencias`, `novidades` e `redigir` para o Muse (`muse`) e para o claude.ai com o Vault MCP (`claude-ai`), sem mudar o comportamento do plugin no PC.

**Architecture:** Os trechos das skills que dependem do Claude Code ficam entre comentários HTML com o nome de uma capacidade. Um gerador em `portatil/gerar.py` troca cada bloco pelo texto da capacidade no adaptador do ambiente (`portatil/adaptadores/<ambiente>.md`), reescreve caminhos e nomes de skill e grava `portatil/<ambiente>/butler-<skill>/`. Um teste gera de novo e falha se a saída versionada estiver defasada ou se sobrar algo do plugin.

**Tech Stack:** Python 3 da biblioteca padrão (`re`, `json`, `zipfile`, `tempfile`), testes sem pytest que imprimem `ALL PASS` (com `rodar_testes` de `plugins/butler/skills/gerente/tests/apoio.py`), Markdown.

**Spec:** [`docs/superpowers/specs/2026-12-13-skills-portateis-design.md`](../specs/2026-12-13-skills-portateis-design.md)

## Global Constraints

- Branch `feat/skills-portateis` (já existe, com o desenho). Um commit por tarefa. Nunca `git commit --no-verify`. Merge, push e instalação só com pedido do dono.
- **Marcação neutra:** o texto de cada arquivo do plugin, sem os comentários de marcação, fica idêntico ao da `main`, byte a byte. Nenhuma frase do plugin muda neste plano (as melhorias da seção 6 do desenho vão num PR seguinte).
- A numeração das seções do `gerente` não muda.
- Nada de um vault específico em `plugins/butler/` nem em `portatil/` (adaptadores e saída): sem caminho, nome de pessoa ou regra de um vault. Exemplos usam `<pasta>`, `<nota>`.
- Arquivos em UTF-8 e LF; texto em português do Brasil; sem datas no texto dos documentos.
- Portadas nesta entrega: `gerente`, `triagem`, `pendencias`, `novidades`, `redigir`. Referências levadas: `gerente/references/{desfazer,remover,arquivar,aprender}.md`, `triagem/references/{fichar,fundir}.md`. `revisar`, `registrar` e `trava-e-historico` não vão.
- Nome na portátil: `butler-<skill>`; o frontmatter da portátil tem só `name` e `description`.
- Ambientes: `muse` e `claude-ai`. Capacidades iniciais (lista fechada em `gerar.py`): `preambulo`, `ler`, `gravar`, `criar`, `mover`, `renomear`, `apagar`, `ponto`, `duvida`, `fim`, `conferir`, `desfazer`, `aprender`, `sensivel`, `pesquisar`, `conferir_dados`. Quem marca pode acrescentar capacidades (cada uma descreve o que o ambiente faz, não um script), sempre nos dois adaptadores.
- Versão: próxima minor do `plugin.json` na hora do release (o plano do HomeBoards também reserva uma minor; quem sair depois sobe de novo).

## Review Focus

1. **Bloco dentro de uma frase.** Um `B duvida` no meio de um parágrafo é marcado inline; a troca precisa produzir uma frase legível, não um parágrafo enfiado no meio de outro. Teste: `test_bloco_inline_troca_sem_quebrar_linha` (Task 1).
2. **Comentário de marcação que não fecha, ou que fecha com o nome trocado**, quebraria a portátil sem aviso. Teste: `test_bloco_sem_fechar_falha` e `test_bloco_aninhado_falha` (Task 1).
3. **Gatilho removido da descrição que deixou de existir na fonte** (alguém mudou a descrição do plugin): a portátil voltaria a prometer o que não faz ou falharia calada. Teste: `test_tirar_da_descricao_ausente_falha` (Task 1).
4. **Menção a skill que não foi portada** (`butler:garimpo`, `butler:ideia`) sobrando na portátil: o modelo do Muse ou do claude.ai procuraria uma skill que não existe. Teste: `test_portatil_so_cita_skills_portadas` (Task 2).
5. **Referência cruzada entre skills** (a triagem manda ler `gerente/SKILL.md`; o `gerente` aponta para `triagem/references/fichar.md`): no claude.ai cada skill é um zip separado, então um caminho `../` não resolve. Teste: `test_referencia_de_outra_skill_vira_nome_ou_copia` (Task 1).

---

### Task 1: Gerador

**Files:**
- Create: `portatil/gerar.py`
- Create: `portatil/tests/test_gerar.py`

**Interfaces:**
- Produces (todas em `portatil/gerar.py`, com docstring do módulo descrevendo a marcação, o formato do adaptador, do `skills.json` e a saída — é a fonte de verdade desse componente):
  - `CAPACIDADES: tuple[str, ...]` — a lista de Global Constraints.
  - `ler_adaptador(texto: str) -> dict[str, str]` — seções `## <capacidade>`; o texto da seção, sem as linhas em branco das pontas, é a troca; seção vazia vale `""`. `ValueError` se faltar capacidade de `CAPACIDADES`, se houver uma que não existe ou se repetir.
  - `trocar_blocos(texto: str, adaptador: dict[str, str]) -> str` — `<!-- acesso: <cap> -->…<!-- /acesso -->` vira `adaptador[cap]`; `<!-- so-plugin -->…<!-- /so-plugin -->` some. Bloco que ocupa linhas inteiras é trocado como parágrafo (linhas vazias que sobrarem viram uma só); bloco dentro de uma linha é trocado inline pelo texto sem quebra final. `ValueError` com a linha para: bloco sem fechar, fechamento sem abertura, bloco dentro de bloco, capacidade fora do adaptador.
  - `trocar_caminhos(texto: str, skill: str, portadas: set[str]) -> tuple[str, set[tuple[str, str]]]` — `${CLAUDE_PLUGIN_ROOT}/skills/<skill>/references/<r>.md` vira `references/<r>.md`; de outra skill portada vira `references/<r>.md` e entra no conjunto devolvido `(outra_skill, r)` para ser copiado; `${CLAUDE_PLUGIN_ROOT}/skills/<x>/SKILL.md` vira `` a skill `butler-<x>` ``.
  - `trocar_nomes(texto: str) -> str` — `butler:<x>` vira `butler-<x>`.
  - `descricao_portatil(descricao: str, tirar: list[str]) -> str` — tira cada trecho exato e normaliza espaços e pontuação duplicada que sobrar; `ValueError` se um trecho não estiver na descrição.
  - `sobras(texto: str) -> list[str]` — o que não pode existir na portátil, uma entrada por achado: `` `B `` seguido de espaço ou crase, `${CLAUDE_PLUGIN_ROOT}`, `butler.py`, `python.sh`, `CLAUDE_SESSION_ID`, `$ARGUMENTS`, `/butler:`, `<!-- acesso`, `<!-- so-plugin`, a palavra `hook`.
  - `gerar(ambiente: str, saida: str, repo: str) -> list[str]` — lê `portatil/skills.json` e `portatil/adaptadores/<ambiente>.md`, grava `saida/butler-<skill>/SKILL.md` e `references/`, devolve os caminhos relativos gravados, em ordem. Cada `SKILL.md` gerado: frontmatter com `name: butler-<skill>` e a `description` portátil, depois a linha `<!-- Gerado por portatil/gerar.py a partir de plugins/butler/skills/<skill>. Não edite: mude a fonte e gere de novo. -->`, depois o corpo. `ValueError` se `sobras()` achar algo num arquivo gerado (mensagem com arquivo e achado).
  - `sem_marcacao(texto: str) -> str` — tira só as linhas e os trechos de comentário de marcação (abertura e fechamento), mantendo o conteúdo dos blocos; uma linha que só tinha o comentário some inteira.
  - `main(argv: list[str]) -> int` — `python portatil/gerar.py [--ambiente muse|claude-ai] [--zip PASTA] [--neutra REF]`. `--neutra REF` não gera nada: para cada arquivo do plugin que o `skills.json` leva, compara `sem_marcacao(atual)` com `git show REF:<arquivo>` e lista os que diferem; sai com 1 se algum diferir. É a prova da marcação neutra nas Tasks 2 a 5 (não é teste permanente, porque mudar o texto das skills depois é legítimo). Sem `--ambiente`, gera os dois em `portatil/<ambiente>/` (apaga antes a pasta do ambiente, só ela). `--zip PASTA` grava também `PASTA/<ambiente>/butler-<skill>.zip`, com a pasta `butler-<skill>/` dentro. Recusa `--zip` dentro do repositório.
  - Formato de `portatil/skills.json`: `{"<skill>": {"referencias": ["<r>", ...], "tirar_da_descricao": ["<trecho exato>", ...]}}`.

- [ ] **Step 1: Escrever os testes que falham** em `portatil/tests/test_gerar.py`, no padrão dos testes do plugin (cabeçalho com docstring, `sys.path` para `plugins/butler/skills/gerente/tests`, `rodar_testes(globals())` no fim), com vault e repositório sintéticos numa pasta temporária. Testes e asserções:
  - `test_adaptador_completo`: um adaptador com todas as `CAPACIDADES` volta um dict com todas; com `## ponto` vazio, `["ponto"] == ""`.
  - `test_adaptador_sem_capacidade_falha`, `test_adaptador_com_capacidade_desconhecida_falha`, `test_adaptador_repetido_falha`: `ValueError`.
  - `test_bloco_de_paragrafo`: `"a\n\n<!-- acesso: ponto -->\nB ponto x\n<!-- /acesso -->\n\nb\n"` com `ponto = "Anote a nota."` vira `"a\n\nAnote a nota.\n\nb\n"`.
  - `test_bloco_vazio_some_sem_buraco`: o mesmo com `ponto = ""` vira `"a\n\nb\n"`.
  - `test_bloco_inline_troca_sem_quebrar_linha`: `"Anote com <!-- acesso: duvida -->`B duvida`<!-- /acesso --> na hora.\n"` com `duvida = "uma linha na resposta"` vira `"Anote com uma linha na resposta na hora.\n"`.
  - `test_so_plugin_some`: bloco `so-plugin` de parágrafo some como o vazio.
  - `test_bloco_sem_fechar_falha`, `test_bloco_aninhado_falha`, `test_fechamento_sem_abertura_falha`, `test_capacidade_fora_do_adaptador_falha`: `ValueError` cuja mensagem cita o número da linha.
  - `test_referencia_de_outra_skill_vira_nome_ou_copia`: em `triagem`, `${CLAUDE_PLUGIN_ROOT}/skills/gerente/SKILL.md` vira `` a skill `butler-gerente` ``; `${CLAUDE_PLUGIN_ROOT}/skills/triagem/references/fichar.md` vira `references/fichar.md`; em `gerente`, `${CLAUDE_PLUGIN_ROOT}/skills/triagem/references/fichar.md` vira `references/fichar.md` e o conjunto devolvido é `{("triagem", "fichar")}`.
  - `test_sem_marcacao`: `"a\n<!-- acesso: ponto -->\nB ponto\n<!-- /acesso -->\nb <!-- so-plugin -->x<!-- /so-plugin --> c\n"` vira `"a\nB ponto\nb x c\n"`.
  - `test_nomes`: `"use butler:triagem"` vira `"use butler-triagem"`.
  - `test_tirar_da_descricao`: `descricao_portatil('Faz X, como "a", "b" e "c". Não use para Y.', ['"b" e '])` volta `'Faz X, como "a", "c". Não use para Y.'` — o construtor escolhe os trechos exatos no `skills.json` de modo que a frase fique correta; a função só tira e limpa espaço duplo e `, ,`.
  - `test_tirar_da_descricao_ausente_falha`: `ValueError`.
  - `test_sobras`: cada item da lista de `sobras()` num texto curto dá um achado; `"Bom dia"` e `"o B de bola"` não dão.
  - `test_gerar_monta_pasta`: repositório sintético com uma skill `x` (frontmatter, um bloco, uma referência), `skills.json` e adaptador; `gerar` devolve `["butler-x/SKILL.md", "butler-x/references/r.md"]`, o `SKILL.md` começa com `---\nname: butler-x\ndescription: ` e tem a linha `<!-- Gerado por portatil/gerar.py`.
  - `test_gerar_recusa_sobra`: skill com `B ponto` fora de bloco → `ValueError` citando `butler-x/SKILL.md`.
  - `test_zip`: `main(["--ambiente", "<amb>", "--zip", <tmp>])` (com `repo` sintético via variável de ambiente `BUTLER_PORTATIL_REPO`, só para teste) grava `<tmp>/<amb>/butler-x.zip` cujos nomes começam com `butler-x/`.

- [ ] **Step 2: Rodar e ver falhar**

Run: `sh plugins/butler/hooks/python.sh portatil/tests/test_gerar.py`
Expected: falha na importação de `gerar`.

- [ ] **Step 3: Implementar `portatil/gerar.py`** com as interfaces acima. Leitura do frontmatter: o bloco entre o primeiro par de `---`, campos `name` e `description` de uma linha (é o formato de todas as skills do plugin). A raiz do repositório é a pasta acima de `portatil/`, ou `BUTLER_PORTATIL_REPO` quando definida. Saída sempre com `newline="\n"`.

- [ ] **Step 4: Rodar e ver passar**

Run: `sh plugins/butler/hooks/python.sh portatil/tests/test_gerar.py`
Expected: `ALL PASS`

- [ ] **Step 5: Commit**

```bash
git add portatil/gerar.py portatil/tests/test_gerar.py
git commit -m "feat: gerador das skills portáteis"
```

### Task 2: Adaptadores, `pendencias` e `novidades` portadas, teste da saída

**Files:**
- Create: `portatil/adaptadores/muse.md`, `portatil/adaptadores/claude-ai.md`
- Create: `portatil/skills.json`
- Create: `portatil/tests/test_saida.py`
- Modify (só comentários de marcação): `plugins/butler/skills/pendencias/SKILL.md`, `plugins/butler/skills/novidades/SKILL.md`
- Create (gerado): `portatil/muse/butler-{pendencias,novidades}/`, `portatil/claude-ai/butler-{pendencias,novidades}/`

**Interfaces:**
- Consumes: `gerar`, `sobras`, `CAPACIDADES`, formato do `skills.json` (Task 1).
- Produces: `portatil/tests/test_saida.py`, que as Tasks 3 a 5 só fazem passar de novo; os dois adaptadores com todas as capacidades.

- [ ] **Step 1: Escrever `portatil/tests/test_saida.py`** com:
  - `test_saida_em_dia`: para cada ambiente, `gerar` numa pasta temporária e comparar, arquivo a arquivo e byte a byte, com `portatil/<ambiente>/`; mesma lista de arquivos. Mensagem de falha: "rode `python portatil/gerar.py`".
  - `test_portatil_so_cita_skills_portadas`: nenhum arquivo gerado cita `butler-<x>` com `<x>` fora das chaves do `skills.json`.
  - `test_adaptadores_sem_vault_especifico`: reaproveita os padrões de `PROIBIDOS` e `NOMES_DE_UM_VAULT` de `plugins/butler/hooks/tests/test_plugin_integrity.py` (importe o módulo) sobre `portatil/adaptadores/` e `portatil/<ambiente>/`.

- [ ] **Step 2: Rodar e ver falhar**

Run: `sh plugins/butler/hooks/python.sh portatil/tests/test_saida.py`
Expected: falha por falta de `portatil/skills.json`.

- [ ] **Step 3: Escrever os dois adaptadores**, uma seção `## <capacidade>` por item de `CAPACIDADES`, cada texto curto e escrito para servir no lugar onde a marcação cair (parágrafo ou trecho de frase; se uma capacidade precisar das duas formas, crie uma segunda, por exemplo `duvida_frase`, nos dois adaptadores e em `CAPACIDADES`). O que cada um tem de dizer:
  - **`muse`** (API do Drive; lido do export em `Projetos/butler-muse-export/` e da seção "O que o export mostrou" do desenho):
    - `ler`/`gravar`: baixar a versão atual; editar uma cópia conferindo que o trecho a trocar aparece uma vez; manter CRLF ou LF e UTF-8 do original; gravar no mesmo arquivo (mesmo ID); baixar de novo e comparar com o que pretendia gravar; se a nota mudou desde a leitura, não sobrescrever: reler e perguntar.
    - `mover`: trocar a pasta-pai (`addParents`/`removeParents`), mesmo ID; os `[[links]]` só pelo nome continuam valendo.
    - `renomear`: renomear fora do Obsidian quebra os `[[links]]`: buscar e corrigir cada forma (`[[Nome]]`, `[[Nome|apelido]]`, `[[Nome#seção]]`, `![[Nome]]`, com caminho) e acertar `title` e H1 iguais ao nome antigo; listar no resumo.
    - `apagar`: só lixeira (`files update` com `{"trashed": true}`), um item por vez, conferir `trashed = true` antes de dizer que foi; nunca `files delete` (exclusão definitiva, sem volta); nunca uma pasta inteira sem pedido nominal.
    - `desfazer`: por nota — restaurar da lixeira (`trashed: false`) ou uma versão do histórico de versões do arquivo; mostrar as duas versões antes; não existe desfazer de um pedido inteiro.
  - **`claude-ai`** (Vault MCP, nomes da seção 7 de `Projetos/vault-mcp/docs/2026-12-13-vault-mcp-design.md`):
    - `preambulo`: primeiro, conferir se `ler_regras` e as demais ferramentas do Vault MCP estão na conversa; sem elas, dizer em uma linha que daqui não alcança o vault e oferecer o texto pronto para o dono anotar depois; nunca gravar por outro conector. Com elas, `ler_regras` antes de gravar.
    - `ler`/`gravar`: `ler_nota` guarda a `versao`; `editar_trecho` é o normal, `substituir_conteudo` só em reforma; `CONFLITO`: não insistir, reler e perguntar; `TRECHO_NAO_UNICO`: ampliar o trecho; `RECONECTAR`: pedir ao dono para reconectar; `CAMINHO_AMBIGUO`: perguntar qual das notas.
    - `criar`: `criar_nota`; `JA_EXISTE` é parada (não trocar o nome sozinho).
    - `renomear`: `renomear` devolve, por nota, o trecho exato de cada link e o `title`/H1; corrigir um por um com `editar_trecho`.
    - `apagar`: `mandar_para_lixeira` com a `versao`, um item por vez.
    - `desfazer`: `restaurar_da_lixeira`; `versoes_da_nota` + `restaurar_versao`; uma edição de trecho só volta dentro do prazo de versões do Drive (cerca de 30 dias ou 100 versões).
    - `aprender`: `PROTEGIDA` para `CLAUDE.md` e a nota de regras — a regra proposta vira linha na nota de pendências, para gravar no PC.
  - **Iguais nos dois** (mesmo texto): `ponto` (nada a gravar; a nota entra no resumo), `duvida` (guardar pergunta, proposta e nota para a lista final da resposta), `fim` (resumo no formato do gerente; "Como desfazer" pela capacidade `desfazer`; pergunta sem resposta vira linha de pendências pela skill `butler-pendencias`), `conferir` (protegida ou rígida pela nota de regras; na dúvida, protegida; reler depois de gravar e comparar), `sensivel` (nunca copiar o valor; dizer nota, tipo e linha), `pesquisar` (subagente só de leitura se houver; senão na conversa, com fonte e confiança por afirmação), `conferir_dados` (comparar à mão números, datas, links e nomes da nota com a proposta).

- [ ] **Step 4: Marcar `pendencias` e `novidades`** só com comentários: cada `B …`, `preâmbulo do gerente`, `${CLAUDE_PLUGIN_ROOT}`, menção ao histórico git e ao `fim` do gerente fica num bloco `acesso` ou `so-plugin`. Escrever `portatil/skills.json` com as duas (sem referências; `tirar_da_descricao` só se a descrição prometer algo que a portátil não faz).

- [ ] **Step 5: Conferir a neutralidade.** Run: `sh plugins/butler/hooks/python.sh portatil/gerar.py --neutra main` — Expected: sai com 0, nenhum arquivo listado.

- [ ] **Step 5b: Gerar e ler a saída**

Run: `sh plugins/butler/hooks/python.sh portatil/gerar.py`
Expected: sai com 0 e cria `portatil/muse/` e `portatil/claude-ai/`. Leia os quatro `SKILL.md` gerados como o modelo de lá leria: cada frase faz sentido sem o plugin, nenhuma promete desfazer por frase nem cita comando.

- [ ] **Step 6: Rodar todos os testes**

Run: `for t in plugins/butler/hooks/tests/test_*.py plugins/butler/skills/*/tests/test_*.py portatil/tests/test_*.py; do sh plugins/butler/hooks/python.sh "$t"; done`
Expected: `ALL PASS` em cada arquivo.

- [ ] **Step 7: Commit**

```bash
git add portatil plugins/butler/skills/pendencias/SKILL.md plugins/butler/skills/novidades/SKILL.md
git commit -m "feat: adaptadores muse e claude-ai; pendencias e novidades portáteis"
```

### Task 3: `redigir` portada

**Files:**
- Modify (só comentários): `plugins/butler/skills/redigir/SKILL.md`
- Modify: `portatil/skills.json`
- Create (gerado): `portatil/*/butler-redigir/`

**Interfaces:**
- Consumes: adaptadores e `test_saida.py` (Task 2).

- [ ] **Step 1:** Acrescentar `redigir` ao `skills.json`; rodar `portatil/tests/test_saida.py` e ver falhar (`test_saida_em_dia` acusa a pasta que falta).
- [ ] **Step 2:** Marcar o `redigir`: o passo do `conferir_dados.py` vira `conferir_dados`; preâmbulo, `B ponto`, `B fim`, `B renomear`, `B conferir` pelas capacidades; menção a `Reforma do butler:gerente` fica (vira `butler-gerente`).
- [ ] **Step 2b:** Run: `sh plugins/butler/hooks/python.sh portatil/gerar.py --neutra main` — Expected: sai com 0, nenhum arquivo listado.
- [ ] **Step 3:** `python portatil/gerar.py`, ler os dois `SKILL.md` gerados.
- [ ] **Step 4:** Rodar todos os testes (comando da Task 2, Step 6). Expected: `ALL PASS`.
- [ ] **Step 5:** Commit: `feat: redigir portátil`.

### Task 4: `triagem` portada

**Files:**
- Modify (só comentários): `plugins/butler/skills/triagem/SKILL.md`, `plugins/butler/skills/triagem/references/fichar.md`, `plugins/butler/skills/triagem/references/fundir.md`
- Modify: `portatil/skills.json`
- Create (gerado): `portatil/*/butler-triagem/` (com `references/fichar.md` e `fundir.md`)

- [ ] **Step 1:** `triagem` no `skills.json` com `"referencias": ["fichar", "fundir"]`; rodar `test_saida.py` e ver falhar.
- [ ] **Step 2:** Marcar. Atenção: "O plano só lê: não rode o preâmbulo antes dele, para a trava não ficar presa" — a parte da trava é `so-plugin`, a regra de não alterar antes do plano fica. `B duvida`, `B ponto`, `B renomear`, `B apagar`, `B fim` pelas capacidades. Menções a `butler:garimpo` (o campo que o garimpo grava) e `butler:explorar` que sobrariam ficam em `so-plugin` ou viram descrição sem o nome da skill, só com comentário — se a frase não puder ficar neutra, use `so-plugin` e garanta que a portátil continua clara.
- [ ] **Step 2b:** Run: `sh plugins/butler/hooks/python.sh portatil/gerar.py --neutra main` — Expected: sai com 0, nenhum arquivo listado.
- [ ] **Step 3:** Gerar e ler os três arquivos de cada ambiente.
- [ ] **Step 4:** Todos os testes. Expected: `ALL PASS`.
- [ ] **Step 5:** Commit: `feat: triagem portátil`.

### Task 5: `gerente` portado

**Files:**
- Modify (só comentários): `plugins/butler/skills/gerente/SKILL.md`, `plugins/butler/skills/gerente/references/{desfazer,remover,arquivar,aprender}.md`
- Modify: `portatil/skills.json`
- Create (gerado): `portatil/*/butler-gerente/` (com as quatro referências e, copiadas por `trocar_caminhos`, `fichar.md` e `fundir.md` se o texto apontar para elas)

- [ ] **Step 1:** `gerente` no `skills.json` com `"referencias": ["desfazer", "remover", "arquivar", "aprender"]` e `tirar_da_descricao` com os gatilhos que a portátil não atende: "revisa se tá tudo ok", "mostra a árvore do vault", "tem nota fora do lugar?", a parte do aviso do início da sessão e a de `/butler:gerente`. Rodar `test_saida.py` e ver falhar.
- [ ] **Step 2:** Marcar o `SKILL.md`:
  - o bloco que define `B` e o parágrafo "`B` é um apelido" → `so-plugin`;
  - seção 3 (preâmbulo) → `preambulo`, com os itens de `retomada`, trava ocupada, `historico_ok` e as listas de `mudancas_de_fora` que só o script produz em `so-plugin`; o aviso de mudança feita por fora fica pela capacidade;
  - "A guarda de escrita" (seção 4) → `so-plugin`;
  - seção 5 itens 1 e 5 → `conferir`; seção 6 → `ponto`, `renomear`, `apagar`, `fim`, `duvida`, `sensivel`; o "Como desfazer: diga *desfaz <rótulo>*" → `desfazer`;
  - seção 7 → `aprender`; seção 8 → `desfazer`;
  - seção 9: linhas de `revisar` e `registrar` → uma linha (bloco `acesso` com capacidade nova `so_no_pc`, nos dois adaptadores: "este pedido se faz no PC, com o plugin") ; seção 1, o pesquisador → `pesquisar`;
  - seção 11: as skills não portadas (`garimpo`, `projeto`, `ideia`, `explorar`, `programas`, `preparar`) saem da portátil por `so-plugin`, ficando só as portadas.
  - Nas quatro referências, o mesmo critério; `desfazer.md` inteiro é do script — se nada sobrar fora de blocos, tire `desfazer` das `referencias` e deixe a capacidade `desfazer` dizer tudo.
- [ ] **Step 2b:** Run: `sh plugins/butler/hooks/python.sh portatil/gerar.py --neutra main` — Expected: sai com 0, nenhum arquivo listado.
- [ ] **Step 3:** Gerar e ler. Compare o `butler-gerente` gerado para `muse` com o export (`Projetos/butler-muse-export/butler-gerente/SKILL.md`): tudo o que o export diz de genérico (não do vault) tem de estar no gerado ou no adaptador; anote o que for regra do vault, para o roteiro da Task 6.
- [ ] **Step 4:** Todos os testes. Expected: `ALL PASS`.
- [ ] **Step 5:** Commit: `feat: gerente portátil`.

### Task 6: Documentos, versão e roteiro do dono

**Files:**
- Modify: `CLAUDE.md` (mapa e comando de testes), `README.md` (uma linha com link), `docs/roadmap.md`, `plugins/butler/UPGRADING.md`, `plugins/butler/.claude-plugin/plugin.json`
- Modify se preciso: `docs/diagramas/` (fonte e SVG), conforme `docs/arquitetura.md`

- [ ] **Step 1:** `CLAUDE.md`: linha no mapa "Skills portáteis (gerador, marcação, adaptadores, saída) | docstring de `portatil/gerar.py`; adaptadores em `portatil/adaptadores/`; saída em `portatil/<ambiente>/`"; o laço de "Testar e validar" ganha `portatil/tests/test_*.py`.
- [ ] **Step 2:** `README.md`: uma linha com link para `portatil/`.
- [ ] **Step 3:** `docs/roadmap.md`: o item das skills portáteis sai pela versão; no "Recusado" do prompt para o ChatGPT e o Claude mobile, uma linha: as skills portáteis são outra coisa — as mesmas skills, geradas, com um canal de escrita que confere versão e só manda para a lixeira. As melhorias da seção 6 do desenho entram em "Backlog" para o PR seguinte, e o garimpo, o explorar e o consultar portáteis também.
- [ ] **Step 4:** `plugin.json`: próxima minor. `UPGRADING.md`: seção da versão com os itens, o PR e **Ao atualizar**: "No plugin, nada muda." e o roteiro do dono:
  1. levar para o vault as regras que hoje moram nas skills do Muse (lista anotada na Task 5, Step 3: lições aprendidas, regra de apagar, sincronização com os quadros), no `CLAUDE.md` ou na nota de regras pelo PC, ou na seção "Sem o Butler" de `Sistema/Como Usar com IA.md`;
  2. gerar os zips (`python portatil/gerar.py --zip <pasta temporária>`) e trocar no Muse `butler-gerente` e `butler-triagem` pelos gerados, e instalar `butler-pendencias`, `butler-novidades` e `butler-redigir`; `butler-garimpo` e `butler-explorar` do Muse seguem feitos à mão;
  3. no claude.ai, enviar os cinco zips de `claude-ai` na área de Skills, depois que o Vault MCP estiver no ar;
  4. tirar dos arquivos do projeto do Duet as cópias soltas de `butler-gerente` e `butler-triagem`.
- [ ] **Step 5:** Diagramas: se a visão geral mostra onde as skills rodam, acrescentar a portátil (fonte e SVG, como `docs/arquitetura.md` manda); se não mostra, nada.
- [ ] **Step 6:** Validar

Run: `for t in plugins/butler/hooks/tests/test_*.py plugins/butler/skills/*/tests/test_*.py portatil/tests/test_*.py; do sh plugins/butler/hooks/python.sh "$t"; done; claude plugin validate plugins/butler; claude plugin validate .`
Expected: `ALL PASS` em cada teste e as duas validações sem erro.

- [ ] **Step 7:** Commit: `docs: skills portáteis no mapa, roadmap e UPGRADING (<versão>)`.
