---
name: preparar
description: Prepara um vault do Obsidian para o Butler, uma vez por máquina, ou refaz só o que falta. Cria o histórico git fora da pasta sincronizada, a nota Sistema/Regras do Butler.md e a nota de pendências, e propõe as mudanças no CLAUDE.md do vault. Use quando o usuário pedir "prepara este vault", quando o aviso do início da sessão disser que o vault está sem histórico, depois de formatar o PC, numa máquina nova ou quando a skill atualizar pedir uma nova rodada.
---

# Preparar o vault

Roda na pasta do vault. `B` é o comando da skill `butler:gerente` (`sh "${CLAUDE_PLUGIN_ROOT}/hooks/python.sh" "${CLAUDE_PLUGIN_ROOT}/skills/gerente/butler.py"`). Nada aqui altera o `CLAUDE.md` nem outra nota que já existe sem o sim do usuário.

Diga sempre, antes de mais nada (primeira vez ou rodando de novo, seção 4 incluída): o `butler:garimpo` só consegue **assistir vídeo** (Reels do Instagram, YouTube, TikTok) se este PC tiver o plugin `watch@claude-video` e as ferramentas externas dele instaladas (`yt-dlp`, `ffmpeg` etc.) — passo a passo em `plugins/butler/skills/garimpo/references/instalacao.md`, nesta skill. Sem isso, o garimpo ainda funciona normalmente para links de texto (artigo, repositório, PDF); só a parte de vídeo fica indisponível até instalar. É algo por máquina, não por vault: repita o aviso ao preparar noutra máquina. Não instale nada agora — só avise e, se o usuário quiser, aponte o arquivo de instalação.

## 1. Conferir antes de qualquer coisa

1. `B situacao`: se o histórico já está ok, vá para a seção 4 (rodar de novo).
2. Pergunte onde guardar o histórico só se o usuário quiser outro lugar; o padrão é `%LOCALAPPDATA%\Butler\<nome do vault>-<código>` no Windows (`~/.local/share/butler/...` no Linux; o código separa dois vaults com o mesmo nome). Ele precisa ficar fora do vault, de qualquer pasta sincronizada (Google Drive, OneDrive, Dropbox, iCloud) e de pasta temporária ou de cache.
3. `B preparar-historico --so-conferir [--historico <pasta>]` relata, sem criar nada:
   - `pasta_proibida`: a pasta não serve; diga por quê e proponha outra;
   - `copias_conflito`: cópias `Nota (1).md` do sincronizador. Confira com o usuário qual versão vale antes de seguir: a foto inicial guardaria as duas;
   - `fora_do_historico`: arquivos com dado sensível (tipo e linha, nunca o valor) ou binários, que ficariam fora da foto. Mostre e pergunte: dado sensível de verdade sai da nota antes (o usuário decide como); alarme falso vira liberação na nota de regras (seção 2); binário que pode entrar também vira liberação. Esses arquivos ficam fora da foto inicial e entram no histórico no primeiro pedido depois da liberação, como mudança de fora: diga isso.
4. Com tudo respondido, `B preparar-historico [--historico <pasta>]`. Ele cria o histórico, registra o vault na configuração da máquina (`~/.butler/maquina.json`), grava a foto inicial e o primeiro `estado.json`. Diga em uma linha onde o histórico ficou e quantos arquivos entraram (`arquivos_na_foto`).

## 2. A nota de regras

1. Preâmbulo do gerente (`B inicio --rotulo "preparar o vault" --sessao "${CLAUDE_SESSION_ID}"`). Se a nota de regras ainda não existe, ele responde `historico_ok: false` com esse motivo: é o esperado aqui, não ofereça o `preparar` de novo. O `ponto` só grava com a nota de regras no lugar: grave as duas notas no passo 4, com o mesmo token, depois de criá-las.
2. Crie `Sistema/Regras do Butler.md` a partir de `${CLAUDE_PLUGIN_ROOT}/skills/preparar/templates/Regras do Butler.md`. Preencha lendo o `CLAUDE.md` do vault e a estrutura de pastas, nunca de memória:
   - **Notas protegidas:** as que deram trabalho manual para montar e que o `CLAUDE.md` trata como fonte de referência: inventários, históricos (de manutenção, de saúde), perfis. Proponha a lista e confirme com o usuário.
   - **Formato rígido:** as notas cujo formato o `CLAUDE.md` (ou a própria nota) dita: inventários, históricos, registros de links, a nota de pendências.
   - **Caminhos:** a pasta do Inbox, a nota índice, a nota de pendências, a de registro de links (se houver) e o título da seção de links do fim das notas, como o `CLAUDE.md` os chama. O caminho da nuvem e as pastas fora da varredura (se houver) vêm da seção 2b, abaixo.
   - **Listas para fichar:** as listas em que o `CLAUDE.md` manda gravar direto um item (filme, lugar de viagem, receita, ou outra classificação que o vault usar), se ele tiver essa regra. Lista que ainda não existe fica declarada assim mesmo: a triagem, ao fichar, propõe criá-la na primeira nota daquele tipo, na triagem. Sem a regra no `CLAUDE.md`, pergunte se o usuário quer isso; com o não, tire as linhas.
   - **Pessoa padrão:** se o `CLAUDE.md` do vault define o campo de pessoa, pergunte quem é o padrão (uma pessoa só usa o vault: é ela). Sem o campo, tire a seção.
   - **Notas de outro dono, Estágio pelo MCP e Pessoa no MCP:** só para um vault em que outro programa gera notas ou que manda itens para um site pelo MCP. Pergunte uma vez se é o caso; com o não, tire as três seções.
   - **Fila:** tire a seção; a `butler:fila` propõe as linhas no primeiro lote.
   - **Liberações:** as que saíram da seção 1.
   - **Preferências:** a seção nasce vazia; quem a preenche é o "Aprender com o uso" do gerente.
   - O frontmatter e o "Veja também" seguem as regras do `CLAUDE.md` do vault, inclusive os campos que o molde não traz (o de dono da nota, por exemplo): se o valor não for claro, pergunte.
3. Crie a nota de pendências a partir de `${CLAUDE_PLUGIN_ROOT}/skills/preparar/templates/Pendências.md` no caminho que a nota de regras declara, se ela ainda não existir.
4. `B ponto` com as duas notas e `B fim`.

## 2b. Nuvem conectada

Preenche o `nuvem` de Caminhos e a seção "Nuvem: pastas fora da varredura" do passo 2.2, antes de gravar a nota de regras. É uma conversa, não um script: use suas próprias ferramentas de leitura de arquivo, sem nada nos scripts desta skill.

1. **Detectar.** Veja a pasta-mãe da pasta do vault. Se o nome ou algo nela (um `desktop.ini`, o padrão `Meu Drive`/`OneDrive`/`Dropbox`/`iCloud Drive`) sugere nuvem sincronizada, pergunte se é isso mesmo e se o usuário quer que o Butler aprenda essa estrutura para ajudar a organizar. Sem indício, pergunte direto se há alguma nuvem conectada (Google Drive, OneDrive, Dropbox, iCloud) além deste vault. Sem nenhuma, tire a linha `nuvem` e a seção de exclusões do molde e siga para a 3.
2. **Privacidade.** Com a nuvem confirmada, pergunte se há pasta ou arquivo ali que o usuário prefere que o Butler nunca varra. Cada resposta vira uma linha na seção "Nuvem: pastas fora da varredura", com o caminho absoluto e o motivo que o usuário deu.
3. **Mapear.** Liste as pastas de primeiro nível da raiz da nuvem (nome, tamanho aproximado, quantidade de itens), pulando a pasta do próprio vault e tudo que caiu nas exclusões do passo 2. Uma segunda leitura, só dentro de pastas que pareçam confusas ou muito cheias, ajuda a propor algo melhor; não entre fundo demais, é para ter uma ideia, não auditar cada arquivo. Arquivo `.gdoc`, `.gsheet` ou `.gslides` é um atalho do Google, não o documento: conte-o como item e não o abra como arquivo (dá erro). O conteúdo só se lê pelo conector do Google Drive da sessão; sem conector, diga que não deu para ler.
4. **Propor.** A partir do que achou, diga o que existe e, se fizer sentido, sugira uma estrutura mais clara (juntar pastas parecidas, separar o que está solto na raiz, nomes inconsistentes). Se já estiver bem organizado, diga isso. **Nunca mova nem crie pasta na nuvem sozinho:** é sempre proposta; o usuário decide se quer mexer agora, depois, ou deixar como está. Mover algo na nuvem não passa pelo histórico do Butler (ele só cobre o vault); confirme com o usuário do mesmo jeito antes de qualquer mudança.
5. Grave `nuvem: <caminho absoluto da raiz>` em Caminhos. O mapeamento em si (o que tem em cada pasta) não entra na nota de regras — é feito de novo, rápido, sempre que outra rotina do Butler precisar olhar a nuvem.

## 3. Mudanças que dependem do usuário

Proponha, uma por uma, com o texto exato, e só grave com o sim (cada uma é uma Reforma pequena, com o preâmbulo e o ponto do gerente):

- **Regra de "mostrar antes"** do `CLAUDE.md` (a que manda mostrar antes de mover ou alterar várias notas): passa a ser "parar pelo risco", valendo só com o Butler e o histórico funcionando; em qualquer outra situação (sessão sem o plugin, outra máquina, histórico quebrado) continua mostrar antes. O texto precisa dizer as duas metades, para uma sessão sem o Butler não ganhar a autonomia sem a rede.
- **"O Inbox fica vazio depois da triagem":** com o Butler, a nota com dúvida e a nota com veredito "não" ficam no Inbox até o usuário responder. Ajuste o texto onde ele aparecer (`CLAUDE.md`, nota índice, guia de uso com IA).
- **Registro de links,** se houver: os status que o garimpo usa e a nota ainda não tem (`colhido`, `falhou`, `carrossel pendente`, além de `triado`), cada um com a explicação de uma linha, e a coluna `Leitura` no fim da tabela (como o link foi lido: `reel, vídeo`, `post, chrome`, `post, prints`); muda só o cabeçalho e a linha separadora, e as linhas antigas ficam como estão.
- **Pasta `Sistema`** no `CLAUDE.md` e **nota índice:** citar a nota de regras, a de pendências e o registro de links, se houver.
- **Guia de uso com IA** do vault, se houver: o trecho da triagem passa a seguir a regra nova de "mostrar antes".
- **Memória do Claude:** o que estiver lá como fila ("deixa na fila", "depois a gente faz") vai para a nota de pendências, se ainda valer. A memória só é apagada com o sim.
- **Skill antiga fora do plugin:** se existir uma skill `garimpo` solta em `~/.claude/skills/garimpo`, ela responde ao mesmo pedido que o `butler:garimpo` e grava sem o preâmbulo. Proponha retirá-la (mover para fora da pasta de skills, não apagar) e só faça com o sim.
- **Molde de dossiê,** para assunto da vida real que se arrasta (uma obra, um processo, uma compra grande) e hoje vira uma nota que só cresce: ofereça copiar `${CLAUDE_PLUGIN_ROOT}/skills/preparar/templates/Modelo de Dossiê.md` para onde o vault guarda os modelos (o `CLAUDE.md` diz; sem lugar definido, pergunte) e acrescentar ao `CLAUDE.md` esta regra: "Nota no molde de dossiê: cada novidade reescreve o `## Status` e ajusta `## O que falta`; decisão entra datada em `## Decisões`; documento entra em `## Documentos` com o link. Nada é empilhado no fim da nota." O molde e a regra ficam no vault, e o usuário os edita à vontade. Passar uma nota que já existe para o molde é uma Reforma à parte, pedida pelo usuário.

## 4. Rodar de novo

Rodado num vault já preparado, ou numa máquina nova, confira e ofereça refazer, com o sim, só o que falta:

- **O histórico,** se foi apagado ou se a máquina é outra (o `situacao` diz o motivo). Se o vault só mudou de pasta ou de nome nesta máquina, o histórico antigo serve: o `situacao` lista em `historicos_de_vaults_que_sumiram` os vaults registrados cuja pasta não existe mais. Confirme com o usuário qual é este e rode `B preparar-historico --historico <pasta dele>`, que o reaproveita. Numa máquina nova o histórico começa do zero: o antigo ficou na outra máquina. Diga isso.
- **A nota de regras,** se sumiu: restaure-a do histórico quando ele existir (`B pedidos --nota "Sistema/Regras do Butler.md" --todos` para achar o último ponto em que ela existia, e `B desfazer --token <token> --nota "Sistema/Regras do Butler.md" --ate "<data desse ponto>"`, mostrando a versão antes de `--aplicar --aceitar`), para não perder as proteções e exceções aprendidas. Esses comandos funcionam sem a nota de regras; o `ponto`, não. Só volte ao molde se não houver histórico, e diga isso.
- **A nota de pendências,** se sumiu, pelo mesmo caminho.
- **A nuvem,** se a nota de regras ainda não tem `nuvem` em Caminhos: ofereça a seção 2b agora, numa Reforma pequena (preâmbulo, ponto só da nota de regras, fim). Numa máquina nova, mesmo com `nuvem` já na nota (de outra máquina), confirme se a raiz é a mesma aqui (a letra de unidade pode mudar entre PC e notebook) e corrija se não for.
- **O molde de dossiê,** se o vault ainda não tem um: ofereça, como na seção 3.
- **A seção `## Escritas toleradas do painel`** de uma nota de regras antiga: não é mais lida. Ofereça tirá-la, com o sim, numa Reforma pequena.
- O que a skill `butler:atualizar` disser que uma versão nova pede.
