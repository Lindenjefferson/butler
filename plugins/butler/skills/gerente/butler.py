"""Butler: o que o gerente do vault confere e grava sem depender de um modelo.

Uso: python butler.py [--vault PASTA] <subcomando> [--vault PASTA] [opções] (dado nos dois lugares, vale o do
subcomando). Sem `--vault`, usa o vault configurado que contém a pasta atual (ou a própria pasta atual). Todo
subcomando imprime um JSON em UTF-8 e sai com:
0 ok; 2 erro de uso (também o de argumentos, em JSON), de pasta ou de arquivo (o JSON traz `erro`); 3 trava ocupada por outro pedido; 4 sem histórico
para o que foi pedido; 5 token que não é o da trava em vigor; 6 o `fim` achou arquivo mudado sem ponto. `ponto`, `fim`, `inicio` e `desfazer` devolvem
`estado_gravado: false` quando não deu para gravar o estado.json. `inicio`, `ponto`, `apagar` e `fim` recusam (saída 2,
`rotulo_recusado` com os tipos) um `--rotulo` com dado sensível (ver lib/sensivel.py).

Subcomandos:
  preparar-historico [--historico DIR] [--so-conferir]
      Confere a pasta do histórico (fora do vault, de pasta sincronizada e de pasta temporária), cria o git, registra
      o vault na configuração da máquina e grava a foto inicial (`arquivos_na_foto`), sem os arquivos com dado
      sensível nem binários, conferindo também a pasta `.obsidian`. Recusa uma pasta que já é o histórico de outro
      vault. `--so-conferir` só relata o que impediria ou ficaria de fora. Rodado de novo, só confere e completa.
  situacao
      Só lê: histórico ok ou o motivo, trava, quantas mudanças de fora esperam, Inbox, pendências, as `perguntas`
      que ainda esperam resposta e os pontos do pedido em andamento (para dizer onde um Lote parou). Num vault sem histórico nesta máquina, lista em
      `historicos_de_vaults_que_sumiram` os vaults registrados cuja pasta não existe mais (um vault movido).
  inicio --rotulo R [--sessao ID] [--continuando ARQUIVO ...]
      Pega a trava (a mesma sessão retoma a dela) e grava o ponto das mudanças de fora. Devolve `token`, `pedido`,
      `rotulo` (numa retomada, o do pedido retomado, que pode não ser o `--rotulo` de agora), `historico_ok`,
      `motivo` e `mudancas_de_fora` (as listas de aviso estão em lib/operacoes.py), com os avisos que o aviso do início da sessão já tinha gravado e nenhum pedido
      mostrou ainda. Sem histórico, pega a trava do mesmo jeito e diz o motivo. Numa retomada, traz
      também `pontos_do_pedido` e as `duvidas` já anotadas; `--continuando` tira da varredura de mudança de fora os
      arquivos que já são sabidamente do próprio pedido, ainda sem ponto. Trava ocupada mais velha do que o prazo
      de `## Modo sem supervisão` (nota de regras) é liberada sozinha; a resposta traz `trava_abandonada_por_prazo`.
  ponto --token T --rotulo R ARQUIVO...
      Grava um ponto com só esses arquivos (um apagado ou movido entra pelo caminho antigo e pelo novo). Recusa
      pasta, arquivo ilegível, arquivo com dado sensível e binário, e os devolve em `recusados`. Cada ponto leva o
      rótulo do pedido (o do `inicio`), que `pedidos` e `desfazer` mostram. Devolve em `conferencia` os achados das
      notas gravadas (ver lib/conferencia.py), só das que têm algum.
  duvida --token T --pergunta P [--proposta X] [--nota ARQ]
      Anota na trava uma dúvida de um Lote, na hora em que ela aparece: volta na retomada e entra nas `perguntas`
      do `fim`, mesmo que a conversa tenha sido compactada no meio.
  fim --token T [--arquivos ARQUIVO ...] [--rotulo R] [--resumo ARQ.json | --resumo - | --resumo '{...}']
      [--sem-ponto-ok]
      Com `--arquivos` e histórico, grava antes um ponto com esses arquivos, como o `ponto` (rótulo `--rotulo` ou,
      sem ele, o do pedido), e a resposta traz `ponto`, `gravados`, `recusados` e `conferencia`, também na saída 6;
      sem histórico, ignora os arquivos (`ponto: null`). É assim que um Direto fecha numa chamada só.
      Com histórico, confere antes se algum arquivo do vault mudou desde o último ponto (fora da `.obsidian`). Se
      mudou, sai com 6 e a lista em `sem_ponto`, sem soltar a trava: grave o ponto do que o pedido tocou e rode de
      novo; `--sem-ponto-ok` solta mesmo assim (o resto mudou por fora e entra no próximo pedido como mudança de
      fora). Nota de outro dono (ver lib/regras.py) não conta: o `fim` a grava num ponto `fora` à parte, fora do
      pedido, e a devolve em `de_outro_dono_gravados`. Na saída 6, `ponto_pronto` traz a linha de argumentos do `ponto` com todos os arquivos sem ponto e o
      rótulo do pedido, com aspas do POSIX: tire dela o que o pedido não tocou. Depois grava o resumo no estado.json
      (campos `notas`, `perguntas`, estas somadas às `duvidas` anotadas e às de pedidos anteriores ainda sem resposta), limpa os avisos já mostrados e
      solta a trava. `respondidas` no resumo (itens com `pergunta` e/ou `nota`) tira da lista as perguntas de
      pedidos anteriores que já foram respondidas. `links_quebrados_novos`: os links sem destino que os pontos do
      pedido deixaram (nas notas tocadas, ou apontando para uma que saiu); só avisa, nunca recusa. Cada pergunta
      leva `desde` (ver lib/estado.py); a que passou de 7 dias vira linha `[eu]` no fim de `## Itens` da nota de
      pendências, num ponto do tipo `pergunta`, e sai da lista; `viraram_pendencia` traz as que saíram ({"pergunta",
      "nota"}). Sem a seção, com a nota mudada sem ponto ou com dado sensível na linha, a pergunta fica na lista.
  aviso [--sessao ID]
      O aviso do início da sessão: com a trava livre, pega a trava em nome da sessão, grava as mudanças de fora e
      solta; devolve `linha`, que conta os links quebrados do vault de agora (`N links quebrados em M notas`), sem
      guardar nada; nota de outro dono que mudou não entra na linha, só em
      `mudancas_de_fora.de_outro_dono`; um erro de leitura nessa contagem só tira a parte da linha. Com BUTLER_SO_LEITURA=1 (uma consulta por um serviço de fora, por exemplo), não grava nada.
  soltar-sessao --sessao ID
      Solta a trava se for daquela sessão (hook de fim de sessão).
  liberar-trava --forcar
      Solta a trava de outra sessão, depois do sim do usuário.
  pedidos [--nota ARQ] [--desde hoje|ontem|AAAA-MM-DD] [--limite N] [--todos]
      Os pedidos gravados, do mais novo ao mais velho (`--todos` inclui os pontos das mudanças de fora). `--desde`
      traz os pedidos a partir do começo daquele dia (hora local, devolvido em `desde`), sem o teto de 20. Este,
      `mostrar` e `desfazer` precisam só do git, não da nota de regras: é assim que o preparar a restaura.
  mostrar --pedido ID
      O diff do que o pedido mudou.
  desfazer --token T (--pedido ID | --nota ARQ --ate DATA) [--aplicar] [--aceitar ARQ ...] [--conteudo ARQ ...]
      Sem `--aplicar`, mostra o plano: cada arquivo, a ação e se há conflito (`--conteudo` junta a versão que o
      desfazer deixaria). `--ate` com dia ou minuto inclui o dia ou o minuto inteiro. Com `--aplicar`, restaura o que não tem
      conflito e o aceito, num ponto novo do tipo `desfaz`, com o mesmo filtro do `ponto`. Um nome que outra grafia
      ocupa vai para `nome_ocupado`, que aceitar não resolve. Nota de outro dono (ver lib/operacoes.py) fica como está
      e volta em `pulados_de_outro_dono`; com `--nota`, é recusada (saída 2).
  renomear --token T DE PARA
      Move a nota, reescreve os wikilinks que apontam para ela e grava tudo num ponto, com o filtro do `ponto`.
      `DE` pasta: move a pasta inteira de uma vez (`movidos`, cada um com `de` e `para`), reescreve os links com
      caminho e recusa se `PARA` já existe ou fica dentro de `DE`. Numa nota, a subpasta do Inbox que ficou vazia sai
      junto (`pastas_removidas`); as outras ficam. `titulo_atualizado: true` quer dizer que o `title` e/ou o H1, que eram o nome antigo, viraram o novo.
      `links_markdown: true` quer dizer que o vault usa links em Markdown, que ele não reescreve.
      `links_nao_conferidos` lista as notas que não são UTF-8: ficam como estão, com os links por conferir à mão.
      `links_ambiguos` lista as notas com link só pelo nome antigo quando outra nota tem esse nome: não são trocados.
      Recusa (saída 2) mover nota de outro dono, ou para o lugar delas; `links_em_notas_de_outro_dono` lista as que têm
      link para a nota movida e ficaram como estão.
  apagar --token T --rotulo R [--fora-do-inbox] ARQUIVO...
      Apaga os arquivos e grava a saída deles num ponto: é por aqui que uma nota é apagada, nunca por um `rm`.
      Recusa tudo (saída 2, nada apagado) se algum não for um arquivo do vault, ficar fora do Inbox sem
      `--fora-do-inbox`, ou tiver uma versão que o histórico não guarda (sem ponto, ou fora dele por dado sensível
      ou binário): o desfazer não o devolveria. Subpasta do Inbox que ficou vazia sai junto (`pastas_removidas`); as
      outras ficam. `apontam` lista os links que ficaram
      apontando para o que saiu ({"arquivo", "alvo"}); `de_outro_dono`, os apagados que outro programa gera.
  conferir ARQUIVO...
      A mesma conferência do `ponto`, sem gravar: para olhar uma nota antes de tocar (ver lib/conferencia.py).
  sensivel ARQUIVO...
      Só a detecção de dado sensível.
  revisar
      A conferência no vault inteiro, mais a árvore de pastas, pastas vazias, cópias de conflito, nomes em NFD,
      notas fora do índice, links quebrados citados por várias notas, possíveis duplicatas, se o vault usa links
      em Markdown e o `CLAUDE.md` contra a árvore (`claude_md`) (ver lib/conferencia.py).
  arvore [PASTA] [--notas]
      Só lê, sem trava: as pastas do vault (ou a partir de PASTA), com a contagem de notas de cada uma, o `total` e
      o `texto` pronto, uma pasta por linha (`Nome/ (N)`, dois espaços de recuo por nível); com `--notas`, as notas
      de cada pasta embaixo dela, sem `.md`. PASTA que não existe ou sai do vault: saída 2.
  diario [--limite N] [--resumo]
      Os últimos N eventos do diário de pedidos (ver lib/diario.py): o que não virou nota (trava ocupada, trava
      abandonada por prazo, `fim` recusado por `sem_ponto`, negação da guarda, erro de uso deste script, só com o
      comando e o nome das opções) e o início/fim de cada pedido. `--resumo` conta o diário inteiro por tipo. Só lê.

As regras de cada parte estão nas docstrings de lib/: historico.py (o git fora do vault), trava.py, estado.py (o
formato do estado.json), regras.py (a nota de regras do vault), sensivel.py, conferencia.py, operacoes.py
(mudanças de fora, desfazer, renomear) e diario.py (o que fica registrado fora de uma nota).
"""
import argparse
import datetime
import json
import os
import re
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lib import config, conferencia, diario, estado, notas, operacoes, regras as regras_mod, sensivel, trava  # noqa: E402
from lib.historico import ErroGit, Historico  # noqa: E402

OK, USO, OCUPADA, SEM_HISTORICO, TOKEN, SEM_PONTO = 0, 2, 3, 4, 5, 6


class Contexto:
    def __init__(self, vault_arg):
        inicio = vault_arg or os.getcwd()
        self.vault = os.path.abspath(config.achar_vault(inicio) or inicio)
        pasta = config.historico_de(self.vault)
        self.configurado = pasta is not None
        self.hist = Historico(self.vault, pasta) if pasta else None
        self.pasta_estado = config.pasta_de_estado(self.vault)
        self.regras = regras_mod.ler(self.vault)
        self.motivo_git = self._motivo_git()
        self.motivo = self.motivo_git
        if self.motivo is None and self.regras is None:
            self.motivo = f"a nota {regras_mod.ARQUIVO} não existe ou não dá para ler"

    def _motivo_git(self):
        if not os.path.isdir(self.vault):
            return "a pasta do vault não existe"
        if not self.hist:
            return "o vault não foi preparado nesta máquina (falta rodar o preparar)"
        return self.hist.motivo_quebra()

    @property
    def ok(self):
        """Histórico funcionando e regras lidas: o modo de parar pelo risco."""
        return self.motivo is None

    @property
    def git_ok(self):
        """Só o git funcionando: dá para listar, mostrar e desfazer, inclusive para restaurar a nota de regras."""
        return self.motivo_git is None

    def gravar_estado(self, **campos):
        """Grava o estado.json; devolve se conseguiu."""
        campos.setdefault("historico", {"ok": self.ok, "motivo": self.motivo})
        campos.setdefault("trava", trava.descrever(trava.ler(self.pasta_estado)))
        campos["vault"] = self.vault
        return estado.gravar(self.pasta_estado, **campos) is not None

    def filtrar(self, caminhos):
        """Separa o que pode entrar no histórico do que não pode: pasta (o ponto lista arquivos), arquivo ilegível,
        binário e dado sensível sem liberação. Devolve (gravar, recusados)."""
        liberadas = self.regras.liberacoes if self.regras else set()
        gravar, recusados = [], []
        for caminho in dict.fromkeys(self.relativo(c) for c in caminhos):
            absoluto = notas.absoluto(self.vault, caminho)
            if os.path.isdir(absoluto):
                recusados.append({"arquivo": caminho, "motivo": "pasta"})
                continue
            if os.path.isfile(absoluto) and self.hist and not self.hist.existe_exato(caminho) \
                    and not self.hist.rastreado(caminho):
                # No Windows, `casa/x.md` abre o `Casa/X.md`, mas o git grava pela grafia: nada entraria.
                recusados.append({"arquivo": caminho, "motivo": "outra grafia: o arquivo no disco é "
                                                                + str(notas.grafia_no_disco(self.vault, caminho))})
                continue
            if os.path.isfile(absoluto):
                try:
                    achados, binario, marca = sensivel.no_arquivo(absoluto, liberadas)
                except OSError as erro:
                    recusados.append({"arquivo": caminho, "motivo": f"ilegível ({erro})"})
                    continue
                if (binario and not (self.regras and self.regras.libera_binario(caminho, marca))) or achados:
                    recusados.append({"arquivo": caminho, "motivo": "binário" if binario else "dado sensível",
                                      "achados": achados, "digital": marca})
                    continue
            gravar.append(caminho)
        return gravar, recusados

    def relativo(self, caminho):
        if os.path.isabs(caminho):
            return notas.rel(self.vault, caminho)
        caminho = caminho.replace("\\", "/")
        while caminho.startswith("./"):
            caminho = caminho[2:]
        return caminho


def saida(dados, codigo=OK):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(dados, ensure_ascii=False, indent=2))
    return codigo


def _inbox(ctx):
    return (ctx.regras.caminho("inbox") if ctx.regras else None) or "Inbox"


def _pasta_de(caminho):
    return caminho.rsplit("/", 1)[0] if "/" in caminho else ""


def _contar_inbox(ctx):
    pasta = _inbox(ctx)
    raiz = notas.absoluto(ctx.vault, pasta)
    if not os.path.isdir(raiz):
        return 0
    return sum(1 for _, _, nomes in os.walk(raiz) for n in nomes if n.lower().endswith(".md"))


def _contar_pendencias(ctx):
    caminho = ctx.regras.caminho("pendencias") if ctx.regras else None
    if not caminho:
        return None
    try:
        texto, _ = notas.ler_texto(ctx.vault, caminho)
    except OSError:
        return None
    return sum(1 for linha in texto.splitlines() if linha.lstrip().startswith("- [ ]"))


def _pontos_do_pedido(ctx, pedido):
    """Os pontos que o pedido gravou (sem o das mudanças de fora), do mais velho ao mais novo."""
    if not ctx.git_ok or not pedido:
        return []
    return [{"data": c["data"], "assunto": c["assunto"], "tipo": c["tipo"]}
            for c in operacoes.commits_do_pedido(ctx.hist, pedido)]


AVISOS = ("protegidas_com_remocao", "copias_conflito", "regras_mudaram", "fora_do_historico", "nomes_nfd",
          "links_quebrados", "titulos_diferentes")


def _avisos(ctx, fora):
    """Junta os avisos novos aos que o estado.json ainda guarda (os do aviso do início da sessão, que o primeiro
    pedido precisa ver). Eles saem no `fim` do pedido, depois de mostrados."""
    guardados = estado.ler(ctx.pasta_estado).get("avisos") or {}
    juntos = {}
    for chave in AVISOS:
        lista = []
        for item in list(guardados.get(chave) or []) + list((fora or {}).get(chave) or []):
            if item not in lista:
                lista.append(item)
        juntos[chave] = lista
    return juntos


def _rotulo_limpo(rotulo):
    """Recusa, antes de qualquer gravação, um rótulo com dado sensível: ele iria para o histórico, a trava e o diário."""
    tipos = sensivel.no_rotulo(rotulo or "")
    if tipos:
        raise SystemExit(saida({"ok": False, "erro": f"o rótulo traz dado sensível ({', '.join(tipos)}): escreva o "
                                                      "rótulo sem o valor", "rotulo_recusado": tipos}, USO))


def _token(ctx, args):
    try:
        return trava.tocar(ctx.pasta_estado, args.token)
    except trava.TokenInvalido as erro:
        raise SystemExit(saida({"ok": False, "erro": str(erro)}, TOKEN))


# -- subcomandos -------------------------------------------------------------------------------------------------

def cmd_preparar_historico(args):
    vault = os.path.abspath(args.vault or os.getcwd())
    if not os.path.isdir(vault):
        return saida({"ok": False, "erro": "a pasta do vault não existe"}, USO)
    pasta = os.path.abspath(args.historico or config.historico_de(vault) or config.historico_padrao(vault))
    proibida = config.motivo_pasta_proibida(pasta, vault)
    outro = config.dono_do_historico(pasta, vault)
    if outro and not proibida:
        proibida = f"a pasta já é o histórico de outro vault ({outro})"
    regras = regras_mod.ler(vault)
    liberadas = regras.liberacoes if regras else set()
    ficariam_fora, copias = [], []
    for caminho in notas.arquivos(vault, com_obsidian=True):
        if notas.copia_conflito(caminho) and not regras_mod.calado(regras, caminho, "copia_conflito"):
            copias.append(caminho)
        try:
            achados, binario, marca = sensivel.no_arquivo(notas.absoluto(vault, caminho), liberadas)
        except OSError as erro:
            ficariam_fora.append({"arquivo": caminho, "motivo": f"ilegível ({erro})"})
            continue
        if binario and not (regras and regras.libera_binario(caminho, marca)):
            ficariam_fora.append({"arquivo": caminho, "motivo": "binário", "digital": marca})
        elif achados:
            ficariam_fora.append({"arquivo": caminho, "motivo": "dado sensível", "achados": achados})
    relatorio = {"vault": vault, "historico": pasta, "pasta_proibida": proibida, "copias_conflito": copias,
                 "fora_do_historico": ficariam_fora}
    if proibida:
        return saida(dict(relatorio, ok=False, erro=proibida), USO)
    if args.so_conferir:
        return saida(dict(relatorio, ok=True, so_conferir=True))
    hist = Historico(vault, pasta)
    ja_existia = hist.existe() and hist.tem_commit()
    try:
        hist.criar()
        config.registrar(vault, pasta)
        sha, gravados = None, []
        if not hist.tem_commit():
            fora = {item["arquivo"] for item in ficariam_fora}
            todos = [c for _, c in hist.mudancas() if c not in fora]
            sha, gravados, nao = hist.gravar(todos, "preparar", "foto inicial do vault", "preparar")
            relatorio["fora_do_historico"] += [{"arquivo": i["arquivo"], "motivo": i["motivo"]} for i in nao]
            if sha is None:
                hist.git("commit", "-q", "--allow-empty", "--no-verify", "-m",
                         "[preparar] foto inicial do vault (vazio)\n\nButler-Pedido: preparar\nButler-Tipo: preparar")
    except (ErroGit, OSError) as erro:
        return saida(dict(relatorio, ok=False, erro=f"não deu para criar o histórico: {erro}"), SEM_HISTORICO)
    ctx = Contexto(vault)
    ctx.gravar_estado(avisos={"fora_do_historico": relatorio["fora_do_historico"], "copias_conflito": copias})
    return saida(dict(relatorio, ok=True, ja_existia=ja_existia, foto_inicial=sha, arquivos_na_foto=len(gravados),
                      historico_ok=ctx.ok, motivo=ctx.motivo))


def cmd_situacao(args):
    ctx = Contexto(args.vault)
    atual = trava.ler(ctx.pasta_estado)
    pendentes = None
    if ctx.ok:
        try:
            pendentes = len(ctx.hist.mudancas())
        except ErroGit:
            pendentes = None
    return saida({"vault": ctx.vault, "configurado": ctx.configurado, "historico_ok": ctx.ok, "motivo": ctx.motivo,
                  "trava": trava.descrever(atual), "mudancas_de_fora_pendentes": pendentes,
                  "inbox": _contar_inbox(ctx), "pendencias": _contar_pendencias(ctx),
                  "perguntas": estado.ler(ctx.pasta_estado).get("perguntas") or [],
                  "pontos_do_pedido_em_andamento": _pontos_do_pedido(ctx, (atual or {}).get("pedido")),
                  "regras": ctx.regras.como_dict() if ctx.regras else None,
                  "historicos_de_vaults_que_sumiram": [] if ctx.configurado else config.sumidos()})


def cmd_inicio(args):
    _rotulo_limpo(args.rotulo)
    ctx = Contexto(args.vault)
    abandonada = None
    try:
        atual = trava.pegar(ctx.pasta_estado, args.rotulo, args.sessao)
    except trava.Ocupada as ocupada:
        descrita = trava.descrever(ocupada.trava)
        prazo = ctx.regras.prazo_trava_abandonada() if ctx.regras else None
        # `## Modo sem supervisão` declarado nas regras do vault: sem ninguém para dar o sim de `--forcar`, uma
        # trava mais velha que o prazo é tratada como abandonada e liberada sozinha. Sem a seção (prazo None),
        # nada muda: continua exigindo o sim de sempre. `corrompida` nunca entra nessa conta (idade não confiável).
        if prazo is not None and not descrita.get("corrompida") and (descrita.get("minutos_parada") or 0) >= prazo:
            trava.forcar(ctx.pasta_estado)
            abandonada = descrita
            diario.registrar(ctx.pasta_estado, quando=trava.agora(), evento="trava_abandonada_por_prazo",
                             rotulo=args.rotulo, sessao=args.sessao, trava_anterior=descrita)
            try:
                atual = trava.pegar(ctx.pasta_estado, args.rotulo, args.sessao)
            except trava.Ocupada as segunda:
                return saida({"ok": False, "trava_ocupada": trava.descrever(segunda.trava)}, OCUPADA)
        else:
            diario.registrar(ctx.pasta_estado, quando=trava.agora(), evento="trava_ocupada", rotulo=args.rotulo,
                             sessao=args.sessao, trava_ocupada=descrita)
            return saida({"ok": False, "trava_ocupada": descrita}, OCUPADA)
    if not atual["retomada"]:
        diario.registrar(ctx.pasta_estado, quando=atual["inicio"], evento="inicio", pedido=atual["pedido"],
                         rotulo=atual["rotulo"], sessao=args.sessao)
    resposta = {"ok": True, "token": atual["token"], "pedido": atual["pedido"], "rotulo": atual["rotulo"],
                "retomada": atual["retomada"],
                "historico_ok": ctx.ok, "motivo": ctx.motivo, "mudancas_de_fora": None,
                "trava_abandonada_por_prazo": abandonada}
    if ctx.ok:
        ctx.hist.limpar_index_lock()
        # Na retomada (compactação, ou um serviço que chama `inicio` de novo no meio do próprio pedido), o que
        # está sem ponto pode ser trabalho do próprio pedido (escreveu e ainda não apontou) ou uma mudança
        # genuína de fora (a trava impede outra sessão do Claude de escrever, mas não o Obsidian): o git não
        # distingue uma coisa da outra. Quem está retomando e sabe o que escreveu e ainda não apontou avisa em
        # `--continuando`; só esses caminhos ficam de fora da varredura (continuam sem ponto, não "fora"). Sem
        # `--continuando`, o comportamento é o de sempre: tudo o que está sem ponto vira um ponto de "fora".
        ignorar = {ctx.relativo(a) for a in (args.continuando or [])}
        try:
            resposta["mudancas_de_fora"] = operacoes.registrar_fora(ctx.hist, ctx.regras, args.rotulo,
                                                                    atual["pedido"], ignorar=ignorar)
        except (ErroGit, OSError) as erro:
            ctx.motivo = f"não deu para gravar as mudanças de fora ({erro})"
            resposta.update(historico_ok=False, motivo=ctx.motivo)
    if atual["retomada"]:
        resposta["pontos_do_pedido"] = _pontos_do_pedido(ctx, atual["pedido"])
        resposta["duvidas"] = atual.get("duvidas") or []
    avisos = _avisos(ctx, resposta["mudancas_de_fora"])
    if resposta["mudancas_de_fora"] is not None:
        resposta["mudancas_de_fora"].update(avisos)
    resposta["estado_gravado"] = ctx.gravar_estado(avisos=avisos)
    return saida(resposta)


def _gravar_ponto(ctx, atual, arquivos, rotulo):
    """Grava um ponto com só esses arquivos, pelo filtro do `ponto`, e confere as notas gravadas que ainda existem."""
    gravar, recusados = ctx.filtrar(arquivos)
    antes = _antes(ctx, gravar)  # lido antes de gravar: depois, o HEAD já é a versão nova
    try:
        sha, gravados, nao = (ctx.hist.gravar(gravar, "nota", rotulo, atual["pedido"],
                                              rotulo_pedido=atual["rotulo"]) if gravar else (None, [], []))
    except ErroGit as erro:
        raise SystemExit(saida({"ok": False, "erro": str(erro)}, SEM_HISTORICO))
    existentes = [c for c in gravados if os.path.isfile(notas.absoluto(ctx.vault, c))]
    return {"ponto": sha, "gravados": gravados, "recusados": recusados + nao,
            "conferencia": [r for r in _conferencia(ctx, existentes, antes) if r["achados"]]}


def cmd_ponto(args):
    _rotulo_limpo(args.rotulo)
    ctx = Contexto(args.vault)
    atual = _token(ctx, args)
    if not ctx.ok:
        return saida({"ok": False, "historico_ok": False, "motivo": ctx.motivo}, SEM_HISTORICO)
    gravado = _gravar_ponto(ctx, atual, args.arquivos, args.rotulo)
    return saida(dict({"ok": True}, **gravado, estado_gravado=ctx.gravar_estado()))


def cmd_duvida(args):
    ctx = Contexto(args.vault)
    duvida = {"pergunta": args.pergunta, "desde": datetime.date.today().isoformat()}
    if args.proposta:
        duvida["proposta"] = args.proposta
    if args.nota:
        duvida["nota"] = ctx.relativo(args.nota)
    try:
        duvidas = trava.anotar_duvida(ctx.pasta_estado, args.token, duvida)
    except trava.TokenInvalido as erro:
        return saida({"ok": False, "erro": str(erro)}, TOKEN)
    return saida({"ok": True, "duvidas": len(duvidas)})


def _sem_ponto(ctx):
    """O que mudou no vault desde o último ponto, fora da configuração do Obsidian (que muda sozinha)."""
    if not ctx.ok:
        return []
    try:
        return [{"estado": e, "arquivo": c} for e, c in ctx.hist.mudancas() if not c.startswith(".obsidian/")]
    except ErroGit:
        return []


def _gravar_de_outro_dono(ctx, caminhos, rotulo):
    """O que outro programa regravou durante o pedido vai para um ponto `fora` próprio, sem o id do pedido: o desfazer
    dele não o alcança. O que o filtro recusa fica sem ponto, e o próximo `inicio` avisa."""
    gravar = ctx.filtrar(caminhos)[0]
    try:
        return ctx.hist.gravar(gravar, "fora", f"notas de outro dono, durante: {rotulo}", "")[1] if gravar else []
    except ErroGit:
        return []


def cmd_fim(args):
    _rotulo_limpo(args.rotulo)
    ctx = Contexto(args.vault)
    atual = _token(ctx, args)
    ponto = {}
    if args.arquivos:
        ponto = (_gravar_ponto(ctx, atual, args.arquivos, args.rotulo or atual["rotulo"]) if ctx.ok
                 else {"ponto": None, "gravados": [], "recusados": [], "conferencia": []})
    sem_ponto, de_fora = [], []
    for item in _sem_ponto(ctx):
        (de_fora if _dono(ctx, item["arquivo"]) else sem_ponto).append(item)
    if sem_ponto and not args.sem_ponto_ok:
        diario.registrar(ctx.pasta_estado, quando=trava.agora(), evento="fim_recusado_sem_ponto",
                         pedido=atual["pedido"], rotulo=atual["rotulo"], sem_ponto=sem_ponto)
        pronto = shlex.join(["ponto", "--token", args.token, "--rotulo", atual["rotulo"],
                             *[item["arquivo"] for item in sem_ponto]])
        return saida(dict({"ok": False, "sem_ponto": sem_ponto, "ponto_pronto": pronto,
                           "erro": "há arquivo mudado sem ponto: grave o ponto do que o pedido tocou e rode o fim de "
                                   "novo, ou use --sem-ponto-ok se o resto mudou por fora; `ponto_pronto` traz o "
                                   "comando com todos eles: tire o que o pedido não tocou"}, **ponto), SEM_PONTO)
    resumo = {}
    if args.resumo:
        try:
            if args.resumo == "-":
                texto = sys.stdin.read()
            elif args.resumo.lstrip().startswith("{"):
                texto = args.resumo  # o próprio JSON, sem arquivo
            else:
                texto = open(args.resumo, encoding="utf-8").read()
            resumo = json.loads(texto) if texto.strip() else {}
        except (OSError, ValueError) as erro:
            return saida({"ok": False, "erro": f"resumo ilegível: {erro}"}, USO)
    if not isinstance(resumo, dict):
        return saida({"ok": False, "erro": "o resumo precisa ser um objeto JSON"}, USO)
    ultimo = {"id": atual["pedido"], "rotulo": atual["rotulo"], "inicio": atual["inicio"], "fim": trava.agora()}
    if isinstance(resumo.get("notas"), list):
        ultimo["notas"] = resumo["notas"]
    perguntas = estado.perguntas(atual.get("duvidas"))
    for pergunta in estado.perguntas(resumo.get("perguntas")):
        trava.somar_duvida(perguntas, pergunta)
    # As perguntas de um pedido anterior que ainda esperam resposta não saem de vista só porque este pedido
    # terminou: continuam, até o resumo de um pedido as trazer em `respondidas` ou a nota que elas citam deixar de
    # existir (se a nota some, a pergunta sobre ela deixou de fazer sentido).
    respondidas = estado.perguntas(resumo.get("respondidas"))
    for pergunta in estado.ler(ctx.pasta_estado).get("perguntas") or []:
        nota_citada = pergunta.get("nota")
        if nota_citada is not None and not os.path.isfile(notas.absoluto(ctx.vault, nota_citada)):
            continue
        if not any(trava.responde(resposta, pergunta) for resposta in respondidas):
            trava.somar_duvida(perguntas, pergunta)
    hoje = datetime.date.today()
    for pergunta in perguntas:
        pergunta.setdefault("desde", hoje.isoformat())
    penduradas = _pendurar(ctx, atual, [p for p in perguntas if estado.vencida(p, hoje)], sem_ponto)
    perguntas = [p for p in perguntas if not any(p is q for q in penduradas)]
    viraram = [{"pergunta": p.get("pergunta"), "nota": p.get("nota")} for p in penduradas]
    copias = _gravar_de_outro_dono(ctx, [item["arquivo"] for item in de_fora], atual["rotulo"])
    trava.soltar(ctx.pasta_estado, args.token)
    gravado = ctx.gravar_estado(trava=None, ultimo_pedido=ultimo, perguntas=perguntas,
                                avisos={chave: [] for chave in AVISOS})
    pontos = len(_pontos_do_pedido(ctx, atual["pedido"]))
    diario.registrar(ctx.pasta_estado, quando=ultimo["fim"], evento="fim", pedido=atual["pedido"],
                     rotulo=atual["rotulo"], pontos=pontos, perguntas_pendentes=len(perguntas),
                     viraram_pendencia=len(viraram))
    return saida(dict({"ok": True, "pedido": atual["pedido"], "pontos": pontos, "sem_ponto": sem_ponto,
                       "de_outro_dono_gravados": copias, "viraram_pendencia": viraram,
                       "links_quebrados_novos": _quebrados_do_pedido(ctx, atual["pedido"]),
                       "estado_gravado": gravado}, **ponto))


def _linha_pendencia(pergunta):
    linha = f"- [ ] [eu] {' '.join(str(pergunta.get('pergunta', '')).split())}"
    proposta = " ".join(str(pergunta.get("proposta") or "").split()).rstrip(".")
    if proposta:
        linha += f" Proposta do Butler: {proposta}."
    if pergunta.get("nota"):
        nome = str(pergunta["nota"]).rsplit("/", 1)[-1]
        linha += f" Nota: [[{nome[:-3] if nome.lower().endswith('.md') else nome}]]."
    return f"{linha} (desde {pergunta['desde']})"


def _pendurar(ctx, atual, vencidas, sem_ponto):
    """Grava as perguntas vencidas no fim de `## Itens` da nota de pendências, num ponto do tipo `pergunta`, e
    devolve as que entraram. Nada muda (devolve []) sem histórico, sem a nota, sem a seção, com a nota de outro dono ou mudada sem
    ponto (a edição do dono não entra no ponto do Butler) ou quando o filtro do `ponto` recusa a nota."""
    caminho = ctx.regras.caminho("pendencias") if vencidas and ctx.ok else None
    if not caminho or caminho in {item["arquivo"] for item in sem_ponto} or _dono(ctx, caminho):
        return []
    absoluto = notas.absoluto(ctx.vault, caminho)
    try:
        with open(absoluto, "rb") as arquivo:
            original = arquivo.read()
        texto = original.decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    bom = "\ufeff" if texto.startswith("\ufeff") else ""
    fim_de_linha = "\r\n" if "\r\n" in texto else "\n"
    linhas = texto[len(bom):].split(fim_de_linha)
    titulo = next((i for i, linha in enumerate(linhas) if linha.strip().lower() == "## itens"), None)
    if titulo is None:
        return []
    proximo = next((i for i in range(titulo + 1, len(linhas)) if linhas[i].startswith("## ")), len(linhas))
    ultima = max(i for i in range(titulo, proximo) if linhas[i].strip())
    novas = [_linha_pendencia(p) for p in vencidas]
    linhas[ultima + 1:ultima + 1] = ([""] if ultima == titulo else []) + novas
    with open(absoluto, "wb") as arquivo:
        arquivo.write((bom + fim_de_linha.join(linhas)).encode("utf-8"))
    try:
        gravar, _ = ctx.filtrar([caminho])
        sha = gravar and ctx.hist.gravar(gravar, "pergunta", "pergunta sem resposta virou pendência",
                                         atual["pedido"], rotulo_pedido=atual["rotulo"])[0]
    except ErroGit:
        sha = None
    if not sha:
        with open(absoluto, "wb") as arquivo:
            arquivo.write(original)
        return []
    return vencidas


def _quebrados_do_pedido(ctx, pedido):
    """Os links quebrados que os pontos do pedido deixaram (só avisa); sem histórico, nenhum."""
    if not ctx.git_ok:
        return []
    arquivos = {a for c in operacoes.commits_do_pedido(ctx.hist, pedido) for a in ctx.hist.arquivos_do_commit(c["sha"])}
    existe = {a for a in arquivos if os.path.isfile(notas.absoluto(ctx.vault, a))}
    return conferencia.quebrados_por(ctx.vault, ctx.regras, tocados=existe, removidos=arquivos - existe)


def cmd_diario(args):
    ctx = Contexto(args.vault)
    if args.resumo:
        return saida(diario.resumo(ctx.pasta_estado))
    return saida({"eventos": diario.ler(ctx.pasta_estado, limite=args.limite)})


def _linha_aviso(ctx, fora, ocupada, sessao=None):
    partes = []
    inbox = _contar_inbox(ctx)
    partes.append(f"Inbox com {inbox} nota{'s' if inbox != 1 else ''}")
    pend = _contar_pendencias(ctx)
    if pend is not None:
        partes.append(f"{pend} pendência{'s' if pend != 1 else ''}")
    if ocupada and sessao and ocupada.get("sessao") == sessao:
        partes.append(f"pedido desta sessão em andamento: {ocupada.get('rotulo', '?')} (continua com o mesmo token)")
    elif ocupada:
        partes.append(f"pedido em andamento: {ocupada.get('rotulo', '?')} (parado há {ocupada.get('minutos_parada')}"
                      " min)")
    if fora:
        if fora["arquivos"]:
            partes.append(f"{len(fora['arquivos'])} arquivo(s) mudaram por fora")
        for chave, texto in (("protegidas_com_remocao", "nota protegida perdeu dados por fora"),
                             ("copias_conflito", "cópia de conflito nova"), ("regras_mudaram", "regras mudaram"),
                             ("fora_do_historico", "fora do histórico"),
                             ("links_quebrados", "link quebrado por fora"),
                             ("titulos_diferentes", "título diferente do nome")):
            if fora.get(chave):
                nomes = [i["arquivo"] if isinstance(i, dict) else i for i in fora[chave]]
                partes.append(f"{texto}: {', '.join(nomes[:3])}{' …' if len(nomes) > 3 else ''}")
    try:
        quebrados = conferencia.links_quebrados(ctx.vault, ctx.regras)
    except OSError:
        quebrados = []  # o aviso nunca falha pela contagem
    if quebrados:
        n, m = len(quebrados), len({q["arquivo"] for q in quebrados})
        partes.append(f"{n} link{'s' if n != 1 else ''} quebrado{'s' if n != 1 else ''} em {m} "
                      f"nota{'s' if m != 1 else ''} (diga \"revisa\")")
    partes.append("histórico ok" if ctx.ok else f"sem histórico ({ctx.motivo}): mostrar antes de alterar várias notas")
    return "Butler: " + " · ".join(partes)


def cmd_aviso(args):
    ctx = Contexto(args.vault)
    if not ctx.configurado and ctx.regras is None:
        return saida({"vault_do_butler": False})
    fora, ocupada = None, None
    if os.environ.get("BUTLER_SO_LEITURA") != "1":
        try:
            # Como `aviso:<sessão>`: o hook de fim a solta se este processo morrer no meio, e o aviso nunca retoma
            # (nem solta, no finally) o pedido em andamento da própria sessão, depois de uma compactação.
            sessao = trava.AVISO + args.sessao if args.sessao else None
            atual = trava.pegar(ctx.pasta_estado, "aviso do início da sessão", sessao)
        except trava.Ocupada as erro:
            ocupada = trava.descrever(erro.trava)
        else:
            try:
                if ctx.ok:
                    ctx.hist.limpar_index_lock()
                    fora = operacoes.registrar_fora(ctx.hist, ctx.regras, "início da sessão", atual["pedido"])
            except (ErroGit, OSError) as erro:
                ctx.motivo = f"não deu para gravar as mudanças de fora ({erro})"
            finally:
                try:
                    trava.soltar(ctx.pasta_estado, atual["token"])
                except trava.TokenInvalido:
                    pass  # o inicio da sessão tomou a trava de um aviso lento: ela já não é deste aviso
    if fora is not None:
        ctx.gravar_estado(avisos=_avisos(ctx, fora))
    return saida({"vault_do_butler": True, "historico_ok": ctx.ok, "motivo": ctx.motivo,
                  "linha": _linha_aviso(ctx, fora, ocupada, args.sessao), "mudancas_de_fora": fora})


def cmd_soltar_sessao(args):
    ctx = Contexto(args.vault)
    solta = trava.soltar_da_sessao(ctx.pasta_estado, args.sessao)
    if solta and ctx.configurado:
        ctx.gravar_estado(trava=None)
    return saida({"soltou": solta})


def cmd_liberar_trava(args):
    if not args.forcar:
        return saida({"ok": False, "erro": "use --forcar, depois do sim do usuário"}, USO)
    ctx = Contexto(args.vault)
    anterior = trava.forcar(ctx.pasta_estado)
    ctx.gravar_estado(trava=None)
    return saida({"ok": True, "liberada": trava.descrever(anterior)})


def _exigir_historico(ctx):
    """Listar, mostrar e desfazer precisam só do git: funcionam sem a nota de regras, para poder restaurá-la."""
    if not ctx.git_ok:
        raise SystemExit(saida({"ok": False, "historico_ok": False, "motivo": ctx.motivo}, SEM_HISTORICO))


def _inicio_do_dia(texto):
    """`hoje`, `ontem` ou AAAA-MM-DD viram o começo daquele dia; o resto, None. A hora vai explícita: o git lê uma
    data sem hora como "aquele dia, na hora de agora"."""
    hoje = datetime.date.today()
    dias = {"hoje": hoje, "ontem": hoje - datetime.timedelta(days=1)}
    try:
        dia = dias.get(texto) or datetime.date.fromisoformat(texto)
    except ValueError:
        return None
    return f"{dia.isoformat()}T00:00:00"


def cmd_pedidos(args):
    ctx = Contexto(args.vault)
    desde = None
    if args.desde:
        desde = _inicio_do_dia(args.desde)
        if desde is None:
            return saida({"ok": False, "erro": "--desde espera hoje, ontem ou AAAA-MM-DD"}, USO)
    _exigir_historico(ctx)
    caminho = ctx.relativo(args.nota) if args.nota else None
    teto = args.limite or (None if desde else 20)
    grupos, ordem = {}, []
    for commit in ctx.hist.commits(limite=None if desde else 5000, caminho=caminho, desde=desde):
        if not args.todos and commit["tipo"] not in ("nota", "desfaz"):
            continue
        chave = commit["pedido"] or commit["sha"]
        if chave not in grupos and teto and len(ordem) >= teto:
            break  # os pontos de um pedido são seguidos (a trava): os próximos já são de pedidos mais velhos
        if chave not in grupos:
            grupos[chave] = {"pedido": chave, "rotulo": "", "rotulos": [], "tipos": [], "primeiro": commit["data"],
                             "ultimo": commit["data"], "arquivos": [], "pontos": 0}
            ordem.append(chave)
        grupo = grupos[chave]
        grupo["rotulo"] = commit["rotulo_pedido"] or grupo["rotulo"] or commit["assunto"].split("] ", 1)[-1]
        grupo["primeiro"] = commit["data"]
        grupo["pontos"] += 1
        rotulo = commit["assunto"].split("] ", 1)[-1]
        if rotulo not in grupo["rotulos"]:
            grupo["rotulos"].insert(0, rotulo)
        if commit["tipo"] not in grupo["tipos"]:
            grupo["tipos"].append(commit["tipo"])
        for arquivo in ctx.hist.arquivos_do_commit(commit["sha"]):
            if caminho and arquivo != caminho:
                continue  # com --nota, só a nota pedida (a foto inicial tem o vault inteiro)
            if arquivo not in grupo["arquivos"]:
                grupo["arquivos"].append(arquivo)
    resposta = {"ok": True, "pedidos": [grupos[c] for c in ordem]}
    if desde:
        resposta["desde"] = desde
    return saida(resposta)


def cmd_mostrar(args):
    ctx = Contexto(args.vault)
    _exigir_historico(ctx)
    lista = operacoes.commits_do_pedido(ctx.hist, args.pedido)
    if not lista:
        return saida({"ok": False, "erro": "nenhum ponto com esse pedido"}, USO)
    # Ponto por ponto: o que mudou por fora no meio do pedido (numa retomada) não aparece como se fosse dele.
    diff = "".join(ctx.hist.texto("show", "--no-color", "--no-renames", "--format=", commit["sha"])
                   for commit in lista)
    return saida({"ok": True, "pedido": args.pedido, "diff": diff})


def _dono(ctx, caminho):
    """De quem é a nota que o Butler não escreve, ou None. Apagada do disco, vale a versão do último ponto."""
    texto = None
    if (ctx.git_ok and ctx.regras and ctx.regras.outro_dono_propriedades
            and not os.path.isfile(notas.absoluto(ctx.vault, caminho))):
        texto = (ctx.hist.conteudo("HEAD", caminho) or b"").decode("utf-8", "replace")
    return regras_mod.de_outro_dono(ctx.vault, caminho, ctx.regras, texto)


def cmd_desfazer(args):
    ctx = Contexto(args.vault)
    atual = _token(ctx, args)
    _exigir_historico(ctx)
    if args.pedido:
        plano = operacoes.plano_pedido(ctx.hist, args.pedido, ctx.regras)
        if plano is None:
            return saida({"ok": False, "erro": "nenhum ponto com esse pedido"}, USO)
        rotulo = f"desfaz: {plano['rotulo']}"
    elif args.nota and args.ate:
        dono = _dono(ctx, ctx.relativo(args.nota))
        if dono:
            return saida({"ok": False, "erro": f"{ctx.relativo(args.nota)} é de outro dono: {dono}; o histórico dela "
                                               "fica na origem"}, USO)
        plano = operacoes.plano_nota(ctx.hist, ctx.relativo(args.nota), args.ate)
        if plano.get("sem_ponto"):
            return saida({"ok": False, "erro": "não há ponto de retorno dessa nota antes dessa data",
                          "plano": plano}, USO)
        rotulo = f"volta {plano['arquivo']} como estava em {args.ate}"
    else:
        return saida({"ok": False, "erro": "use --pedido, ou --nota com --ate"}, USO)
    if not args.aplicar:
        conteudo = {ctx.relativo(a) for a in args.conteudo or []}
        return saida({"ok": True, "aplicado": False, "plano": operacoes.publico(plano, conteudo)})
    aceitar = {ctx.relativo(a) for a in args.aceitar or []}
    manter = [_inbox(ctx)]
    aplicados, pulados, ocupados = operacoes.aplicar(ctx.hist, plano, aceitar, manter)
    sha, recusados = None, []
    if aplicados:
        gravar, recusados = ctx.filtrar(aplicados)
        if gravar:
            sha, _, nao = ctx.hist.gravar(gravar, "desfaz", rotulo, atual["pedido"], rotulo_pedido=atual["rotulo"])
            recusados += nao
    return saida({"ok": True, "aplicado": True, "ponto": sha, "aplicados": aplicados, "pulados_por_conflito": pulados,
                  "pulados_de_outro_dono": [i["arquivo"] for i in plano["itens"] if i["acao"] == "pular"],
                  "nome_ocupado": ocupados, "recusados": recusados, "plano": operacoes.publico(plano), "estado_gravado": ctx.gravar_estado()})


def cmd_renomear(args):
    ctx = Contexto(args.vault)
    atual = _token(ctx, args)
    de, para = ctx.relativo(args.de).strip("/"), ctx.relativo(args.para).strip("/")
    pasta = os.path.isdir(notas.absoluto(ctx.vault, de))
    extra = {}
    movidas = [(c, para + c[len(de):]) for c in notas.arquivos(ctx.vault)
               if c.lower().startswith(de.lower() + "/")] if pasta else [(de, para)]
    for caminho in (c for par in movidas for c in par):
        dono = regras_mod.de_outro_dono(ctx.vault, caminho, ctx.regras)
        if dono:
            return saida({"ok": False, "erro": f"{caminho} é de outro dono: {dono}; mova pela origem"}, USO)
    try:
        if pasta:
            pares, tocadas, ilegiveis, de_fora = operacoes.renomear_pasta(ctx.vault, de, para, ctx.regras)
            extra["movidos"] = [{"de": velho, "para": novo} for velho, novo in pares]
            rotulo = f"renomeia a pasta {de} para {para}"
        else:
            tocadas, ilegiveis, ambiguas, de_fora, titulo = operacoes.renomear(ctx.vault, de, para, ctx.regras)
            pares, rotulo = [(de, para)], f"renomeia {de} para {para}"
            extra.update(links_ambiguos=ambiguas, titulo_atualizado=titulo,
                         pastas_removidas=operacoes.tirar_vazias_do_inbox(ctx.vault, _pasta_de(de), _inbox(ctx)))
    except (FileNotFoundError, FileExistsError) as erro:
        return saida({"ok": False, "erro": str(erro)}, USO)
    sha, recusados = None, []
    if ctx.ok:
        gravar, recusados = ctx.filtrar([*(v for v, _ in pares), *(n for _, n in pares), *tocadas])
        # Sem o destino, gravar só a saída da origem deixaria o histórico com a nota sumida.
        sem_destino = {velho for velho, novo in pares if novo in {r["arquivo"] for r in recusados}}
        gravar = [c for c in gravar if c not in sem_destino]
        if gravar:
            sha, _, nao = ctx.hist.gravar(gravar, "nota", rotulo, atual["pedido"], rotulo_pedido=atual["rotulo"])
            recusados += nao
    return saida(dict({"ok": True, "de": de, "para": para, "links_atualizados": tocadas,
                       "links_nao_conferidos": ilegiveis, "links_em_notas_de_outro_dono": de_fora, "ponto": sha, "recusados": recusados,
                       "historico_ok": ctx.ok, "links_markdown": notas.usa_links_markdown(ctx.vault)}, **extra))


def cmd_apagar(args):
    _rotulo_limpo(args.rotulo)
    ctx = Contexto(args.vault)
    atual = _token(ctx, args)
    inbox = _inbox(ctx).strip("/").lower() + "/"
    caminhos = list(dict.fromkeys(ctx.relativo(a) for a in args.arquivos))
    for caminho in caminhos:  # confere todos antes de apagar o primeiro
        absoluto = notas.absoluto(ctx.vault, caminho)
        if ".." in caminho.split("/") or not os.path.isfile(absoluto) or notas.grafia_no_disco(ctx.vault, caminho) != caminho:
            motivo = "não é um arquivo do vault com esta grafia"
        elif not args.fora_do_inbox and not caminho.lower().startswith(inbox):
            motivo = "fica fora do Inbox (use --fora-do-inbox, depois de mostrar ao usuário)"
        elif ctx.ok and ctx.hist.conteudo("HEAD", caminho) != open(absoluto, "rb").read():
            motivo = "o histórico não tem esta versão: grave o ponto dela antes, ou apague à mão o que fica fora dele"
        else:
            continue
        return saida({"ok": False, "erro": f"{caminho}: {motivo}", "apagados": []}, USO)
    removidas, de_fora = [], [c for c in caminhos if _dono(ctx, c)]
    for caminho in caminhos:
        os.remove(notas.absoluto(ctx.vault, caminho))
        removidas += operacoes.tirar_vazias_do_inbox(ctx.vault, _pasta_de(caminho), _inbox(ctx))
    sha, nao = None, []
    if ctx.ok:
        sha, _, nao = ctx.hist.gravar(caminhos, "nota", args.rotulo, atual["pedido"], rotulo_pedido=atual["rotulo"])
    return saida({"ok": True, "apagados": caminhos, "ponto": sha, "recusados": nao, "historico_ok": ctx.ok,
                  "apontam": conferencia.quebrados_por(ctx.vault, ctx.regras, removidos=caminhos),
                  "pastas_removidas": removidas, "de_outro_dono": de_fora,
                  "estado_gravado": ctx.gravar_estado()})


def _antes(ctx, caminhos):
    """A versão de cada caminho no último ponto (o `updated_parado` compara com ela), ou None sem histórico."""
    return {ctx.relativo(c): ctx.hist.conteudo("HEAD", ctx.relativo(c)) for c in caminhos} if ctx.git_ok else {}


def _conferencia(ctx, caminhos, antes=None):
    """O resultado de `conferencia.conferir` para cada caminho, com o índice do vault montado uma vez."""
    if not caminhos:
        return []
    antes = _antes(ctx, caminhos) if antes is None else antes
    lista = notas.arquivos(ctx.vault)
    nomes, bases, fontes = notas.indice(lista), conferencia.nomes_de_notas(lista), conferencia.fontes(ctx.vault, lista)
    return [conferencia.conferir(ctx.vault, ctx.relativo(c), ctx.regras, nomes, bases, fontes,
                                 antes.get(ctx.relativo(c))) for c in caminhos]


def cmd_conferir(args):
    ctx = Contexto(args.vault)
    return saida({"ok": True, "regras_lidas": ctx.regras is not None, "notas": _conferencia(ctx, args.arquivos)})


def cmd_sensivel(args):
    ctx = Contexto(args.vault)
    liberadas = ctx.regras.liberacoes if ctx.regras else set()
    resultado = []
    for arquivo in args.arquivos:
        caminho = ctx.relativo(arquivo)
        achados, binario, marca = sensivel.no_arquivo(notas.absoluto(ctx.vault, caminho), liberadas)
        resultado.append({"arquivo": caminho, "achados": achados, "binario": binario, "digital": marca})
    return saida({"ok": True, "arquivos": resultado})


def cmd_revisar(args):
    ctx = Contexto(args.vault)
    return saida(dict(conferencia.revisar(ctx.vault, ctx.regras), ok=True, regras_lidas=ctx.regras is not None))


def cmd_arvore(args):
    ctx = Contexto(args.vault)
    try:
        pasta = ctx.relativo(args.pasta or "").strip("/")
        absoluta = os.path.abspath(notas.absoluto(ctx.vault, pasta))
        fora = not os.path.isdir(absoluta) or os.path.commonpath([absoluta, ctx.vault]) != ctx.vault
    except ValueError:  # outra unidade de disco
        fora = True
    if fora:
        return saida({"ok": False, "erro": f"{args.pasta} não é uma pasta do vault"}, USO)
    arvore = notas.arvore(ctx.vault, pasta, nomes=args.notas)
    base = len(pasta.split("/")) if pasta else 1
    linhas = []
    for item in arvore:
        nivel = len(item["pasta"].split("/")) - base if item["pasta"] else -1  # a raiz do vault não tem linha
        if nivel >= 0:
            linhas.append("  " * nivel + f"{item['pasta'].rsplit('/', 1)[-1]}/ ({item['notas']})")
        linhas += ["  " * (nivel + 1) + nome for nome in item.get("nomes", [])]
    return saida({"ok": True, "pasta": pasta, "arvore": arvore, "total": sum(i["notas"] for i in arvore),
                  "texto": "\n".join(linhas)})


class ErroDeUso(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    """Erro de argumentos vira exceção, para sair em JSON e entrar no diário, em vez de ir só ao stderr."""

    def error(self, message):
        raise ErroDeUso(message)


def _anotar_erro_de_uso(argv, comando, tipo):
    """Diário do vault, se houver: só o comando e o nome das opções, nunca um valor (um rótulo pode ser sensível)."""
    try:
        inicio = argv[argv.index("--vault") + 1] if "--vault" in argv[:-1] else os.getcwd()
        vault = config.achar_vault(inicio)
    except (OSError, ValueError):
        return
    if vault:
        diario.registrar(config.pasta_de_estado(vault), quando=trava.agora(), evento="erro_de_uso", comando=comando,
                         tipo=tipo, opcoes=sorted({a for a in argv if re.fullmatch(r"--[a-z-]+", a)}))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    parser = _Parser(prog="butler.py", description="Gerente do vault: histórico, trava e conferência.")
    parser.add_argument("--vault")
    sub = parser.add_subparsers(dest="comando", required=True)

    def novo(nome, funcao):
        p = sub.add_parser(nome)
        p.add_argument("--vault", default=argparse.SUPPRESS)  # sem isto, o subparser apagaria o --vault de antes
        p.set_defaults(funcao=funcao)
        return p

    p = novo("preparar-historico", cmd_preparar_historico)
    p.add_argument("--historico")
    p.add_argument("--so-conferir", action="store_true")
    novo("situacao", cmd_situacao)
    p = novo("inicio", cmd_inicio)
    p.add_argument("--rotulo", required=True)
    p.add_argument("--sessao")
    p.add_argument("--continuando", nargs="*")
    p = novo("ponto", cmd_ponto)
    p.add_argument("--token", required=True)
    p.add_argument("--rotulo", required=True)
    p.add_argument("arquivos", nargs="+")
    p = novo("duvida", cmd_duvida)
    p.add_argument("--token", required=True)
    p.add_argument("--pergunta", required=True)
    p.add_argument("--proposta")
    p.add_argument("--nota")
    p = novo("fim", cmd_fim)
    p.add_argument("--token", required=True)
    p.add_argument("--arquivos", nargs="+")
    p.add_argument("--rotulo")
    p.add_argument("--resumo")
    p.add_argument("--sem-ponto-ok", action="store_true")
    p = novo("aviso", cmd_aviso)
    p.add_argument("--sessao")
    p = novo("soltar-sessao", cmd_soltar_sessao)
    p.add_argument("--sessao", required=True)
    p = novo("liberar-trava", cmd_liberar_trava)
    p.add_argument("--forcar", action="store_true")
    p = novo("pedidos", cmd_pedidos)
    p.add_argument("--nota")
    p.add_argument("--desde")
    p.add_argument("--limite", type=int)
    p.add_argument("--todos", action="store_true")
    p = novo("mostrar", cmd_mostrar)
    p.add_argument("--pedido", required=True)
    p = novo("desfazer", cmd_desfazer)
    p.add_argument("--token", required=True)
    p.add_argument("--pedido")
    p.add_argument("--nota")
    p.add_argument("--ate")
    p.add_argument("--aplicar", action="store_true")
    p.add_argument("--aceitar", nargs="*")
    p.add_argument("--conteudo", nargs="*")
    p = novo("renomear", cmd_renomear)
    p.add_argument("--token", required=True)
    p.add_argument("de")
    p.add_argument("para")
    p = novo("apagar", cmd_apagar)
    p.add_argument("--token", required=True)
    p.add_argument("--rotulo", required=True)
    p.add_argument("--fora-do-inbox", action="store_true")
    p.add_argument("arquivos", nargs="+")
    for nome, funcao in (("conferir", cmd_conferir), ("sensivel", cmd_sensivel)):
        p = novo(nome, funcao)
        p.add_argument("arquivos", nargs="+")
    novo("revisar", cmd_revisar)
    p = novo("arvore", cmd_arvore)
    p.add_argument("pasta", nargs="?")
    p.add_argument("--notas", action="store_true")
    p = novo("diario", cmd_diario)
    p.add_argument("--limite", type=int, default=50)
    p.add_argument("--resumo", action="store_true")
    try:
        args = parser.parse_args(argv)
    except ErroDeUso as erro:
        _anotar_erro_de_uso(argv, next((a for a in argv if a in sub.choices), None), "argumentos")
        return saida({"ok": False, "erro": str(erro)}, USO)
    try:
        codigo = args.funcao(args)
    except SystemExit as saida_antecipada:
        codigo = saida_antecipada.code
    except trava.TokenInvalido as erro:
        codigo = saida({"ok": False, "erro": str(erro)}, TOKEN)
    except (ErroGit, OSError) as erro:
        # Arquivo travado pelo sincronizador, arquivo que não existe, git que falhou: a saída continua JSON.
        codigo = saida({"ok": False, "erro": f"{type(erro).__name__}: {erro}"}, USO)
    if codigo == USO:
        _anotar_erro_de_uso(argv, args.comando, "execucao")
    return codigo


if __name__ == "__main__":
    sys.exit(main())
