"""As operações que gravam: mudanças de fora, desfazer e renomear.

**Mudanças de fora.** Tudo o que mudou no vault desde o último ponto foi feito fora do Butler. `registrar_fora` grava
essas mudanças num ponto próprio, antes de o pedido começar, e relata o que merece aviso: nota protegida que perdeu
linhas ou foi apagada, cópia de conflito nova, mudança no `CLAUDE.md` ou nas regras, nome em NFD, link que ficou sem destino
(`links_quebrados`: nas notas mudadas, ou apontando para uma que sumiu) e nota renomeada com o `title` antigo
(`titulos_diferentes`). Arquivo com dado
sensível e binário (imagem, PDF) ficam fora do ponto, a menos que a impressão digital esteja liberada nas regras, e
voltam a aparecer a cada pedido até a pessoa decidir. Arquivo que o git não consegue ler fica fora e é relatado; o
histórico continua funcionando. Na retomada de um pedido (`inicio` chamado de novo no meio dele), o que está sem
ponto pode ser trabalho do próprio pedido ou uma mudança real de fora, e o git não distingue uma coisa da outra;
`ignorar` tira do cálculo os caminhos que quem chama (o `--continuando` do `inicio`) já sabe que são do pedido.

Nota de outro dono (abaixo) muda por fora por natureza: entra no mesmo ponto, mas volta em `de_outro_dono`, fora de
`arquivos` e sem os avisos de link, título e nota protegida.

**Desfazer um pedido** é uma mescla de três vias por arquivo (`git merge-file`): parte da versão atual e tira dela
só o que o pedido mudou. Uma mudança posterior em outro trecho da mesma nota (outra triagem no `Início.md`) fica; um
trecho que o pedido mudou e que mudou de novo depois é conflito, e o arquivo só é restaurado inteiro com `--aceitar`.
Nota que o pedido criou só é apagada se ninguém a mudou depois; nota que o pedido apagou é recriada se o nome
estiver livre (comparado sem maiúsculas, como o Windows compara).

**Voltar uma nota a uma data** (`--nota --ate`) restaura a nota inteira como estava no último ponto antes da data, e
lista os pedidos que a mudaram depois: quem chama mostra as duas versões e pede o sim antes de `--aplicar`.

**Renomear** move a nota e reescreve os wikilinks que apontam para ela (`[[Nome]]`, `[[Nome|apelido]]`,
`[[Nome#seção]]`, `![[Nome]]` e a forma com caminho), mantendo apelido e seção. Quando o nome muda, troca também o
`title` do frontmatter e o primeiro H1 fora de código da própria nota, só se forem exatamente o nome antigo (as aspas
que havia ficam; o nome novo que o YAML leria errado, como `Nota #1`, ganha aspas duplas). Um título diferente do nome
fica como está. Uma pasta (`renomear_pasta`) vai inteira, num `os.rename` só, e os links com caminho para o que
estava dentro dela passam a apontar para o lugar novo; o link só com o nome continua valendo.

**Notas de outro dono** (`## Notas de outro dono` da nota de regras, ver lib/regras.py) são geradas por outro programa:
o desfazer de um pedido as deixa como estão, mesmo com `--aceitar` (a versão boa é a da origem); voltar uma delas a uma
data e mover uma delas, ou uma nota para o lugar delas, é recusado; e o renomear não reescreve o link que está dentro
de uma: ele volta numa lista, para a pessoa acertar na origem. Apagar segue valendo, para a nota que ficou órfã.
"""
import os
import re
import subprocess
import tempfile
import unicodedata

from . import conferencia, notas, sensivel
from .regras import SEMPRE_PROTEGIDAS, calado, de_outro_dono


def registrar_fora(hist, regras, rotulo, pedido, ignorar=None):
    """`ignorar` tira do que se conta como mudança de fora os caminhos que quem chama já sabe que são do próprio
    pedido (ainda sem ponto): eles continuam sem ponto, sem entrar no relato nem no commit de fora."""
    liberadas = regras.liberacoes if regras else set()
    itens = [item for item in hist.mudancas() if item[1] not in (ignorar or ())]
    fora, de_fora, avisos = set(), set(), {"protegidas_com_remocao": [], "copias_conflito": [], "regras_mudaram": [],
                           "fora_do_historico": [], "nomes_nfd": []}
    for estado, caminho in itens:
        if estado != "apagado":
            try:
                achados, binario, marca = sensivel.no_arquivo(notas.absoluto(hist.vault, caminho), liberadas)
            except OSError as erro:
                fora.add(caminho)
                avisos["fora_do_historico"].append({"arquivo": caminho, "motivo": f"ilegível ({erro})"})
                continue
            if binario and not (regras and regras.libera_binario(caminho, marca)):
                fora.add(caminho)
                avisos["fora_do_historico"].append({"arquivo": caminho, "motivo": "binário", "digital": marca})
                continue
            if achados:
                fora.add(caminho)
                avisos["fora_do_historico"].append({"arquivo": caminho, "motivo": "dado sensível",
                                                    "achados": achados})
                continue
        texto = None
        if estado == "apagado" and regras and regras.outro_dono_propriedades:
            texto = (hist.conteudo("HEAD", caminho) or b"").decode("utf-8", "replace")
        if de_outro_dono(hist.vault, caminho, regras, texto):
            de_fora.add(caminho)
        protegida = caminho not in de_fora and regras.protegida(caminho) if regras else caminho in SEMPRE_PROTEGIDAS
        if protegida:
            removidas = hist.linhas_removidas(caminho) if estado != "novo" else 0
            if estado == "apagado" or removidas is None or removidas > 0:
                avisos["protegidas_com_remocao"].append(caminho)
        if estado == "novo" and notas.copia_conflito(caminho) and not calado(regras, caminho, "copia_conflito"):
            avisos["copias_conflito"].append(caminho)
        if estado == "novo" and notas.nome_nfd(caminho) and not calado(regras, caminho, "nome_nfd"):
            avisos["nomes_nfd"].append(caminho)
        if caminho in SEMPRE_PROTEGIDAS:
            avisos["regras_mudaram"].append(caminho)
    gravar = [caminho for _, caminho in itens if caminho not in fora]
    sha, gravados, nao_gravados = (None, [], [])
    if gravar:
        sha, gravados, nao_gravados = hist.gravar(gravar, "fora", f"mudanças de fora, antes de: {rotulo}", pedido)
    for item in nao_gravados:
        avisos["fora_do_historico"].append({"arquivo": item["arquivo"], "motivo": item["motivo"]})
    avisos["links_quebrados"], avisos["titulos_diferentes"] = [], []
    if itens:  # a varredura de links só roda quando algo mudou por fora: o aviso do início fica rápido
        presentes = [c for e, c in itens if e != "apagado" and c not in de_fora
                     and os.path.isfile(notas.absoluto(hist.vault, c))]
        avisos["links_quebrados"] = conferencia.quebrados_por(hist.vault, regras, tocados=presentes,
                                                              removidos=[c for e, c in itens if e == "apagado"])
        avisos["titulos_diferentes"] = [
            c for c in presentes if c.lower().endswith(".md") and any(
                a["codigo"] == "titulo_diferente" for a in conferencia.conferir(hist.vault, c, regras)["achados"])]
    return {"ponto": sha, "arquivos": [{"estado": e, "arquivo": c} for e, c in itens if c not in de_fora],
            "de_outro_dono": [c for _, c in itens if c in de_fora],
            "gravados": len(gravados), **avisos}


# -- desfazer ----------------------------------------------------------------------------------------------------

def commits_do_pedido(hist, pedido):
    """Os commits do pedido que mudaram o vault por ele (sem o das mudanças de fora), do mais velho ao mais novo."""
    return [c for c in reversed(hist.commits(limite=None, pedido=pedido))
            if c["pedido"] == pedido and c["tipo"] in ("nota", "desfaz")]


def _ler_atual(hist, caminho):
    # No Windows, `nota.md` abre o `Nota.md` do disco: só a grafia exata conta como o mesmo arquivo.
    if not hist.existe_exato(caminho):
        return None
    try:
        with open(notas.absoluto(hist.vault, caminho), "rb") as arquivo:
            return arquivo.read()
    except FileNotFoundError:
        return None


def _nome_ocupado(vault, caminho):
    """O caminho (relativo ao vault) do outro arquivo com o mesmo nome, só com outra grafia de maiúsculas, que já
    ocupa o lugar, ou None."""
    proprio = notas.absoluto(vault, caminho)
    pasta, _, nome = proprio.rpartition(os.sep)
    try:
        for n in os.listdir(pasta or "."):
            outro = os.path.join(pasta, n)
            # Só ocupa quando o disco resolve o nosso nome para o outro arquivo (Windows, macOS). Num disco que
            # diferencia maiúsculas, `nota.md` e `Nota.md` são dois arquivos e um não ocupa o outro.
            if n.lower() == nome.lower() and n != nome and os.path.exists(proprio)                     and os.path.samefile(proprio, outro):
                return caminho.rsplit("/", 1)[0] + "/" + n if "/" in caminho else n
    except (FileNotFoundError, OSError):
        pass
    return None


def _mesclar(atual, depois, antes):
    """Tira de `atual` o que levou `antes` a `depois`. Devolve (resultado, conflitos)."""
    with tempfile.TemporaryDirectory() as pasta:
        caminhos = []
        for nome, conteudo in (("atual", atual), ("depois", depois), ("antes", antes)):
            caminho = os.path.join(pasta, nome)
            with open(caminho, "wb") as arquivo:
                arquivo.write(conteudo)
            caminhos.append(caminho)
        saida = subprocess.run(["git", "merge-file", "-p", "-L", "atual", "-L", "pedido", "-L", "antes", *caminhos],
                               capture_output=True)
    if saida.returncode < 0 or saida.returncode > 127:
        return None, 1
    return saida.stdout, saida.returncode


def plano_pedido(hist, pedido, regras=None):
    lista = commits_do_pedido(hist, pedido)
    if not lista:
        return None
    base = lista[0]["sha"] + "^"
    ultimo = lista[-1]["sha"]
    caminhos = []
    for commit in lista:
        for caminho in hist.arquivos_do_commit(commit["sha"]):
            if caminho not in caminhos:
                caminhos.append(caminho)
    # Um ponto de outra origem no meio do pedido (as mudanças de fora gravadas numa retomada) mistura no `depois`
    # uma mudança que não é do pedido: esses arquivos só voltam com o aceite.
    do_pedido = {c["sha"] for c in lista}
    intrusos = set()
    for sha in hist.texto("rev-list", f"{base}..{ultimo}").split():
        if sha not in do_pedido:
            intrusos.update(hist.arquivos_do_commit(sha))
    itens, sem_volta = [], []
    for caminho in caminhos:
        antes = hist.conteudo(base, caminho)
        depois = hist.conteudo(ultimo, caminho)
        atual = _ler_atual(hist, caminho)
        item = {"arquivo": caminho, "conflito": False}
        if caminho in intrusos:
            item.update(acao="nada" if atual == antes else "restaurar", conflito=atual != antes, resultado=antes,
                        mudou_por_fora=True)
            if antes is None and atual is not None:
                item["acao"] = "apagar"
            elif atual is None and antes is not None:
                item["acao"] = "recriar"
        elif atual == antes:
            item["acao"] = "nada"
            item["resultado"] = atual
        elif antes is None:
            item["acao"] = "apagar"
            item["conflito"] = atual != depois
        elif atual is None:
            item["acao"] = "recriar"
            ocupado = _nome_ocupado(hist.vault, caminho)
            item["conflito"] = depois is not None or ocupado is not None
            item["resultado"] = antes
            if ocupado:
                item["ocupado_por"] = ocupado
        elif depois is None:
            item["acao"] = "restaurar"
            item["conflito"] = True
            item["resultado"] = antes
        else:
            mesclado, conflitos = _mesclar(atual, depois, antes)
            item["acao"] = "nada" if not conflitos and mesclado == atual else "restaurar"
            item["conflito"] = conflitos != 0
            item["resultado"] = antes if conflitos else mesclado
        if item["acao"] != "nada":
            # Apagada do disco, a propriedade que diz de quem ela é só está no histórico.
            dono = de_outro_dono(hist.vault, caminho, regras,
                                 antes.decode("utf-8", "replace") if atual is None and antes is not None else None)
            if dono:
                if antes is not None and depois is None:
                    sem_volta.append(caminho)
                item = {"arquivo": caminho, "acao": "pular", "conflito": False, "de_outro_dono": dono}
        itens.append(item)
    # O pedido tirou uma nota de um nome que agora é de outro dono: ela não volta para lá, e o que ele criou pode ser
    # essa mesma nota renomeada, o único lugar em que o texto está. Apagar passa a pedir o aceite.
    for item in itens if sem_volta else ():
        if item["acao"] == "apagar":
            item.update(conflito=True, sem_volta_de=sem_volta)
    # Renomeação só de maiúsculas: o nome antigo está "ocupado" pelo novo, que o próprio desfazer apaga. Sem
    # conflito no apagar, o recriar também fica sem conflito (o `aplicar` apaga antes de recriar).
    apagaveis = {i["arquivo"] for i in itens if i["acao"] == "apagar" and not i["conflito"]}
    for item in itens:
        if item.get("ocupado_por") in apagaveis and hist.conteudo(ultimo, item["arquivo"]) is None:
            item["conflito"] = False
    rotulo = rotulo_do_pedido(lista)
    return {"pedido": pedido, "rotulo": rotulo, "base": base, "itens": itens}


def rotulo_do_pedido(lista):
    """O rótulo do `inicio` do pedido; nos pontos antigos, sem o trailer, o do primeiro ponto."""
    for commit in lista:
        if commit.get("rotulo_pedido"):
            return commit["rotulo_pedido"]
    return re.sub(r"^\[[^\]]+\]\s*", "", lista[0]["assunto"]) if lista else ""


def _data_inclusiva(ate):
    """`AAAA-MM-DD` é o fim do dia, `AAAA-MM-DD HH:MM` é o fim do minuto: o ponto gravado nele conta."""
    ate = ate.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", ate):
        return ate + " 23:59:59"
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}", ate):
        return ate + ":59"
    return ate


def plano_nota(hist, caminho, ate):
    alvo = hist.commit_antes(_data_inclusiva(ate), caminho)
    if not alvo:
        return {"arquivo": caminho, "sem_ponto": True, "itens": []}
    antes = hist.conteudo(alvo, caminho)
    atual = _ler_atual(hist, caminho)
    depois = [c for c in hist.commits(limite=5000, caminho=caminho)]
    posteriores = []
    for commit in depois:
        if commit["sha"] == alvo:
            break
        posteriores.append({"pedido": commit["pedido"], "tipo": commit["tipo"], "data": commit["data"],
                            "assunto": commit["assunto"]})
    if atual == antes:
        acao = "nada"
    elif antes is None:
        acao = "apagar"
    elif atual is None:
        acao = "recriar"
    else:
        acao = "restaurar"
    item = {"arquivo": caminho, "acao": acao, "conflito": bool(posteriores), "resultado": antes}
    if acao == "recriar" and _nome_ocupado(hist.vault, caminho):
        item["ocupado_por"] = _nome_ocupado(hist.vault, caminho)
    return {"arquivo": caminho, "ponto": alvo, "base": alvo, "mudancas_posteriores": posteriores, "itens": [item]}


def aplicar(hist, plano, aceitar=(), manter=()):
    """Aplica o que não tem conflito e o que foi aceito, os `apagar` primeiro (uma renomeação só de maiúsculas
    desocupa o nome antes de recriar). Um arquivo cujo nome outra grafia ainda ocupa é pulado: escrever nele
    sobrescreveria o outro no Windows; ele vai para `ocupados`, porque aceitar não resolve: o outro arquivo precisa
    sair (ou mudar de nome) antes. Devolve (aplicados, pulados, ocupados)."""
    aplicados, pulados, ocupados = [], [], []
    for item in sorted(plano["itens"], key=lambda i: i["acao"] != "apagar"):
        if item["acao"] in ("nada", "pular"):
            continue
        outro = _nome_ocupado(hist.vault, item["arquivo"]) if item["acao"] != "apagar" else None
        if outro:
            ocupados.append({"arquivo": item["arquivo"], "ocupado_por": outro})
            continue
        if item["conflito"] and item["arquivo"] not in aceitar:
            pulados.append(item["arquivo"])
            continue
        destino = notas.absoluto(hist.vault, item["arquivo"])
        if item["acao"] == "apagar":
            if os.path.exists(destino):
                os.remove(destino)
            _limpar_pastas(hist, plano.get("base"), os.path.dirname(destino), manter)
        else:
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            with open(destino, "wb") as arquivo:
                arquivo.write(item["resultado"])
        aplicados.append(item["arquivo"])
    return aplicados, pulados, ocupados


def _limpar_pastas(hist, base, pasta, manter=()):
    """Tira a pasta que ficou vazia só se ela não existia antes do pedido (o pedido a criou). Uma pasta que já
    existia fica, e as de `manter` (o Inbox) ficam sempre: tirá-las é decisão do `CLAUDE.md`, que a skill lê."""
    raiz = os.path.abspath(hist.vault)
    manter = {m.strip("/").lower() for m in manter if m}
    while os.path.abspath(pasta) != raiz and os.path.isdir(pasta) and not os.listdir(pasta):
        relativa = notas.rel(hist.vault, pasta)
        if relativa.lower() in manter or not base or hist.texto("ls-tree", "--name-only", base, "--", relativa + "/").strip():
            return
        os.rmdir(pasta)
        pasta = os.path.dirname(pasta)


def publico(plano, conteudo=()):
    """O plano sem o conteúdo dos arquivos, para imprimir. `conteudo` lista os arquivos cuja versão que o desfazer
    deixaria vai junto, em `conteudo` (None quando o desfazer apagaria o arquivo)."""
    copia = {k: v for k, v in plano.items() if k != "itens"}
    copia["itens"] = [{k: v for k, v in item.items() if k != "resultado"} for item in plano["itens"]]
    if conteudo:
        copia["conteudo"] = {}
        for item in plano["itens"]:
            if item["arquivo"] in conteudo:
                resultado = None if item["acao"] == "apagar" else item.get("resultado")
                copia["conteudo"][item["arquivo"]] = (resultado.decode("utf-8", "replace") if resultado is not None
                                                      else None)
    return copia


# -- renomear ----------------------------------------------------------------------------------------------------

def tirar_vazias_do_inbox(vault, pasta, inbox):
    """Tira `pasta` (relativa) e as de cima enquanto estiverem vazias e abaixo do Inbox; nunca o Inbox. Só `os.rmdir`:
    pasta com qualquer arquivo, ou presa pelo sincronizador, fica. Devolve as que saíram."""
    saiu, raiz = [], inbox.strip("/").lower() + "/"
    while pasta.lower().startswith(raiz):
        try:
            os.rmdir(notas.absoluto(vault, pasta))
        except OSError:
            break
        saiu.append(pasta)
        pasta = pasta.rsplit("/", 1)[0]
    return saiu


def renomear_pasta(vault, de, para, regras=None):
    """Move a pasta inteira e reescreve os wikilinks com caminho (`[[de/Nota]]` vira `[[para/Nota]]`). Link só com
    o nome continua valendo, porque os nomes não mudam. Recusa quando `para` já existe ou fica dentro de `de`.
    Devolve (movidos, tocadas, ilegiveis, de_fora): `movidos` é a lista de (caminho antigo, caminho novo) de cada
    arquivo; `de_fora`, as notas de outro dono com um desses links, que ficam como estão."""
    de, para = de.strip("/"), para.strip("/")
    origem, destino = notas.absoluto(vault, de), notas.absoluto(vault, para)
    if not os.path.isdir(origem):
        raise FileNotFoundError(f"{de} não existe")
    if (para + "/").lower().startswith(de.lower() + "/"):
        raise FileExistsError(f"{para} fica dentro de {de}")
    if os.path.exists(destino):
        raise FileExistsError(f"{para} já existe")
    nfc = lambda texto: unicodedata.normalize("NFC", texto).lower()
    prefixo = nfc(de) + "/"
    lista = notas.arquivos(vault)
    movidos = [(c, para + c[len(de):]) for c in lista if c.lower().startswith(de.lower() + "/")]
    novo_de = dict(movidos)

    def trocar(casado, codigo):
        inteiro, dentro = casado.group(0), casado.group(1)
        alvo, resto = re.match(r"^([^|#^]*)(.*)$", dentro, re.S).groups()
        limpo = alvo.strip().lstrip("/")
        if not nfc(limpo).startswith(prefixo) or codigo(casado.start()):
            return inteiro
        return f"{'![[' if inteiro.startswith('!') else '[['}{para}{limpo[len(de):]}{resto}]]"

    novos, ilegiveis, de_fora = {}, [], []
    for caminho in lista:
        if not caminho.lower().endswith(".md"):
            continue
        with open(notas.absoluto(vault, caminho), "rb") as arquivo:
            bruto = arquivo.read()
        try:
            texto = bruto.decode("utf-8")
        except UnicodeDecodeError:
            ilegiveis.append(novo_de.get(caminho, caminho))
            continue
        codigo = notas.em_codigo(texto)
        novo = re.sub(r"!?\[\[([^\]\n]+?)\]\]", lambda casado: trocar(casado, codigo), texto)
        if novo != texto and de_outro_dono(vault, caminho, regras):
            de_fora.append(caminho)
        elif novo != texto:
            novos[novo_de.get(caminho, caminho)] = novo
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    os.rename(origem, destino)  # um passo só: a pasta inteira
    for caminho, novo in novos.items():
        with open(notas.absoluto(vault, caminho), "wb") as arquivo:
            arquivo.write(novo.encode("utf-8"))
    return movidos, list(novos), ilegiveis, de_fora


_PEDE_ASPAS = re.compile(r"""^[\[{&*!|>'"%@`-]| #|: """)  # o YAML leria outra coisa sem aspas


def _trocar_titulo(texto, antigo, novo):
    """Troca o `title` do frontmatter e o primeiro H1 fora de código, só quando são exatamente o nome antigo."""
    bloco = re.match(r"(?:\ufeff)?---\r?\n(.*?)^---[ \t]*$", texto, re.S | re.M)
    if bloco:
        linha = re.search(r"^title:[ \t]*(.*?)[ \t]*$", bloco.group(1), re.M)
        valor = linha.group(1) if linha else ""
        aspas = valor[0] if len(valor) >= 2 and valor[0] in "\"'" and valor[-1] == valor[0] else ""
        if linha and (valor[1:-1] if aspas else valor) == antigo:
            if not aspas and _PEDE_ASPAS.search(novo):
                aspas = '"'
            inicio = bloco.start(1) + linha.start(1)
            texto = texto[:inicio] + aspas + novo + aspas + texto[bloco.start(1) + linha.end(1):]
    codigo = notas.em_codigo(texto)
    h1 = next((c for c in re.finditer(r"^# " + re.escape(antigo) + r"[ \t]*$", texto, re.M)
               if not codigo(c.start())), None)
    return texto[:h1.start()] + "# " + novo + texto[h1.end():] if h1 else texto


def renomear(vault, de, para, regras=None):
    """Move `de` para `para` e reescreve os wikilinks fora de código. Devolve quatro listas de notas: as que tiveram
    link trocado; as que não são UTF-8, que não são lidas nem tocadas; e as que têm um link só com o nome antigo
    quando outra nota tem esse mesmo nome (o link pode ser de qualquer uma das duas, então fica como está); as de outro
    dono com um link que seria trocado, que ficam como estão; e, por último, se trocou o `title` ou o H1 da própria nota.

    Todas as notas são lidas e os textos novos calculados antes de mover: um arquivo que não dá para ler (preso pelo
    sincronizador) interrompe a operação sem nada ter mudado."""
    origem, destino = notas.absoluto(vault, de), notas.absoluto(vault, para)
    if not os.path.isfile(origem):
        raise FileNotFoundError(f"{de} não existe")
    if os.path.exists(destino) and os.path.normcase(origem) != os.path.normcase(destino):
        raise FileExistsError(f"{para} já existe")
    nfc = lambda texto: unicodedata.normalize("NFC", texto).lower()
    sem_md = lambda caminho: caminho[:-3] if caminho.lower().endswith(".md") else caminho
    nome = lambda caminho: nfc(sem_md(caminho.rsplit("/", 1)[-1]))
    lista = notas.arquivos(vault)
    outras = {nome(c) for c in lista if c != de}
    # Com outra nota de mesmo nome, o link só com o nome não diz de qual das duas é.
    novo_alvo = sem_md(para) if nome(para) in outras else sem_md(para.rsplit("/", 1)[-1])
    solto_ambiguo = "/" in de and nome(de) in outras
    alvos_velhos = {nfc(sem_md(de)), nfc(de)} | (set() if solto_ambiguo else {nome(de)})

    def trocar(casado, codigo):
        inteiro, dentro = casado.group(0), casado.group(1)
        alvo, resto = re.match(r"^([^|#^]*)(.*)$", dentro, re.S).groups()
        if nfc(alvo.strip()) not in alvos_velhos or codigo(casado.start()):
            return inteiro  # outro alvo, ou um exemplo de sintaxe dentro de código, que a conferência também pula
        prefixo = "![[" if inteiro.startswith("!") else "[["
        return f"{prefixo}{novo_alvo}{resto}]]"

    novos, ilegiveis, ambiguas, de_fora, texto_de = {}, [], [], [], None
    for caminho in lista:
        if not caminho.lower().endswith(".md"):
            continue
        with open(notas.absoluto(vault, caminho), "rb") as arquivo:
            bruto = arquivo.read()
        try:
            texto = bruto.decode("utf-8")
        except UnicodeDecodeError:
            ilegiveis.append(caminho)  # regravar trocaria por `?` o que não é UTF-8: a nota fica como está
            continue
        codigo = notas.em_codigo(texto)
        novo = re.sub(r"!?\[\[([^\]\n]+?)\]\]", lambda casado: trocar(casado, codigo), texto)
        if novo != texto and de_outro_dono(vault, caminho, regras):
            de_fora.append(caminho)
        elif novo != texto:
            novos[para if caminho == de else caminho] = novo
        if caminho == de:
            texto_de = texto
        if solto_ambiguo and any(nfc(alvo) == nome(de) for alvo in notas.wikilinks(texto)):
            ambiguas.append(para if caminho == de else caminho)
    antigo, novo_nome = sem_md(de.rsplit("/", 1)[-1]), sem_md(para.rsplit("/", 1)[-1])
    com_link, titulo = list(novos), False
    if texto_de is not None and antigo != novo_nome:
        trocado = _trocar_titulo(novos.get(para, texto_de), antigo, novo_nome)
        if trocado != novos.get(para, texto_de):
            novos[para], titulo = trocado, True
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    os.replace(origem, destino)  # a subpasta do Inbox que ficou vazia sai em quem chama; as outras ficam
    for caminho, novo in novos.items():
        with open(notas.absoluto(vault, caminho), "wb") as arquivo:
            arquivo.write(novo.encode("utf-8"))
    return com_link, ilegiveis, ambiguas, de_fora, titulo
