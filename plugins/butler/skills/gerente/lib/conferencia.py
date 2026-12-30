"""A conferência na hora do toque e a revisão do vault inteiro. Só lê e relata: nunca corrige.

`conferir` olha uma nota e devolve os achados, cada um com um `codigo` estável (é o código que uma exceção aprendida
cala, em `## Exceções aprendidas` nas regras):

- `sem_frontmatter`, `frontmatter_invalido`: o frontmatter falta, não fecha ou tem escape inválido entre aspas
  duplas (um caminho do Windows com uma barra só, que o Obsidian não lê; entre aspas simples vale). Quais campos e valores são válidos é
  regra do `CLAUDE.md` do vault, que a skill confere;
- `titulo_diferente`: o `title` do frontmatter não é o nome do arquivo (tirando os caracteres que o Windows proíbe
  num nome). Não vale para um modelo (`{{title}}`);
- `updated_parado`: a nota mudou desde o último ponto e o `updated` continua o mesmo de lá (e não é o de hoje).
  Depende do histórico: quem chama passa em `antes` a versão do último ponto (o `conferir` e o `ponto` passam; a
  revisão não);
- `source_repetido`: outra nota tem o mesmo link em `source` (sem diferenciar maiúsculas nem a `/` do fim), em
  `outras`. É o sintoma de um `source` trocado ou de nota repetida; o script não sabe qual é o certo;
- `sem_veja_tambem`: falta a seção de links do fim da nota (título em `## Caminhos`, padrão `Veja também`);
- `trilha_de_garimpo`: fora do Inbox, um rótulo que o garimpo escreve e a triagem deveria ter tirado ("Vale
  investigar?", "Confiança geral", as etiquetas de confiança, "na data da pesquisa"), fora de código; `linha` é a
  primeira que casa;
- `link_quebrado`: wikilink para uma nota ou arquivo que não existe (fora de blocos de código). Quando uma nota tem
  nome muito parecido (difflib, razão de pelo menos 0,85), o achado traz a `sugestao`: é um palpite para a pessoa
  confirmar, nunca uma correção;
- `dado_sensivel`: um achado de `sensivel.py`, sem o valor;
- `copia_conflito`: o nome tem cara de cópia de conflito do sincronizador (`Nota (1).md`, com um contador de um ou
  dois dígitos; `Filme (2021).md` é um ano). A exceção aprendida cala este achado, e o `nome_nfd`, também nas
  listas da revisão, nos avisos das mudanças de fora e na preparação;
- `nome_nfd`: o nome está em Unicode decomposto e convive mal com o mesmo nome composto.

Nota de outro dono (ver regras.py) só passa pela detecção de dado sensível, porque o Butler não a corrige: `conferir`
devolve, em `de_outro_dono`, quem a gera. Os links quebrados e a revisão também a pulam, menos na árvore, nas cópias de conflito
e nos nomes em NFD; ela continua valendo como destino de link.

O `CLAUDE.md` da raiz não é nota: passa só pela detecção de dado sensível. O arquivo também diz se a nota é protegida ou de formato rígido, para a skill aplicar a regra dela. A conferência
ignora o BOM no começo do arquivo.

`links_quebrados` lista todo wikilink sem destino no vault (menos onde a exceção aprendida cala o `link_quebrado`), e
`quebrados_por` só os que uma mudança deixou: os das notas tocadas e os que apontavam para uma nota que saiu. Servem
o `apontam` do `apagar`, o `links_quebrados_novos` do `fim` e o aviso das mudanças de fora.

`revisar` aplica a conferência a todas as notas e acrescenta:

- `arvore`: cada pasta, com as notas que ficam direto nela;
- `pastas_vazias` (menos a do Inbox), `copias_conflito` e `nomes_nfd`;
- `fora_do_indice`: as notas que a nota índice não cita (quando as regras dizem qual é o índice);
- `links_quebrados_recorrentes`: o alvo inexistente que três ou mais notas citam, sem nota parecida, candidato a
  ganhar nota própria (a pessoa decide). Uma exceção aprendida com o código `link_quebrado_recorrente` tira as notas
  que ela casa da contagem;
- `possiveis_duplicatas`: notas com o mesmo título em pastas diferentes, ou com o mesmo link em `source`. Unir é
  sempre uma parada;
- `links_markdown`: o vault usa links em Markdown, que a conferência e o `renomear` não leem;
- `claude_md` (None sem `CLAUDE.md` na raiz): `pastas_nao_citadas`, cada pasta da árvore (menos a raiz e o Inbox
  com o que fica abaixo dele) cujo caminho e cujo último nome o `CLAUDE.md` não cita, calável com
  `pasta_nao_citada`; e `caminhos_inexistentes`, o que ele cita e não existe, calável com `caminho_inexistente`:
  os trechos entre crases fora de bloco cercado que parecem caminho (terminam em extensão, ou têm `/` e começam por
  uma pasta de primeiro nível; nunca com `<>*{}|` nem começando por `http`, `~`, `/`, `.`, `-` ou unidade), na ordem
  do texto, e depois os wikilinks sem destino. Um trecho sem `/` existe se algum arquivo do vault tem esse nome.
"""
import datetime
import difflib
import re

from . import notas, sensivel
from .regras import calado, de_outro_dono, sem_acento

PROIBIDOS = re.compile(r'[:*?"<>|/\\]')
TRILHA = re.compile(r"vale investigar\?|confiança geral|confiança\W{0,4}(alta|média|baixa)\b|só a fonte original diz"
                    r"|não verificado|na data da pesquisa", re.I)
PARECIDO = 0.85
RECORRENTE = 3


def _achado(codigo, mensagem, **extra):
    return dict({"codigo": codigo, "mensagem": mensagem}, **extra)


def _titulo_normal(texto):
    return re.sub(r"\s+", " ", PROIBIDOS.sub("", texto)).strip().lower()


def nomes_de_notas(lista):
    """Nome sem `.md` em minúsculas → o nome como está, das notas do vault (o `CLAUDE.md` não é nota)."""
    return {c.rsplit("/", 1)[-1][:-3].lower(): c.rsplit("/", 1)[-1][:-3] for c in lista
            if c.lower().endswith(".md") and c != "CLAUDE.md"}


def _sugestao(alvo, bases):
    """O nome de nota mais parecido com o alvo de um link quebrado, ou None."""
    nome = alvo.rsplit("/", 1)[-1]
    if nome.lower().endswith(".md"):
        nome = nome[:-3]
    achados = difflib.get_close_matches(nome.lower(), list(bases), n=1, cutoff=PARECIDO)
    return bases[achados[0]] if achados else None


def _fonte(campos):
    fonte = (campos or {}).get("source", "")
    return fonte.rstrip("/").lower() if re.match(r"https?://", fonte) else None


def fontes(vault, lista):
    """URL do `source` (minúsculas, sem `/` no fim) → as notas que a têm."""
    por_fonte = {}
    for caminho in lista:
        if not caminho.lower().endswith(".md") or caminho == "CLAUDE.md":
            continue
        try:
            fonte = _fonte(notas.frontmatter(notas.ler_texto(vault, caminho)[0])[0])
        except OSError:
            continue
        if fonte:
            por_fonte.setdefault(fonte, []).append(caminho)
    return por_fonte


def _updated_parado(texto, campos, antes):
    """A nota mudou desde `antes` (bytes do último ponto) e o `updated` ficou o mesmo, e não é o de hoje."""
    atual = (campos or {}).get("updated")
    if not atual or antes is None or atual == datetime.date.today().isoformat():
        return False
    texto_antes = antes.decode("utf-8-sig", "replace")
    return texto_antes != texto and (notas.frontmatter(texto_antes)[0] or {}).get("updated") == atual


def conferir(vault, relativo, regras, nomes=None, bases=None, fontes_do_vault=None, antes=None):
    if nomes is None or bases is None:
        lista = notas.arquivos(vault)
        nomes = notas.indice(lista) if nomes is None else nomes
        bases = nomes_de_notas(lista) if bases is None else bases
    liberadas = regras.liberacoes if regras else set()
    resultado = {"arquivo": relativo, "protegida": bool(regras and regras.protegida(relativo)),
                 "rigida": bool(regras and regras.rigida(relativo)), "achados": []}
    achados = resultado["achados"]
    dono = de_outro_dono(vault, relativo, regras)
    if dono:
        resultado["de_outro_dono"] = dono
    if not dono and notas.copia_conflito(relativo):
        achados.append(_achado("copia_conflito", "o nome tem cara de cópia de conflito do sincronizador"))
    if not dono and notas.nome_nfd(relativo):
        achados.append(_achado("nome_nfd", "o nome está em Unicode decomposto (NFD)"))
    try:
        encontrados, binario, _ = sensivel.no_arquivo(notas.absoluto(vault, relativo), liberadas)
    except OSError as erro:
        achados.append(_achado("ilegivel", f"não deu para ler o arquivo ({erro})"))
        return resultado
    for item in encontrados:
        achados.append(_achado("dado_sensivel", f"possível {item['tipo']} na linha {item['linha']}",
                               tipo=item["tipo"], linha=item["linha"], digital=item["digital"]))
    if dono or binario or not relativo.lower().endswith(".md") or relativo == "CLAUDE.md":
        return _filtrar(resultado, regras)
    texto, _ = notas.ler_texto(vault, relativo)
    campos, erro = notas.frontmatter(texto)
    if campos is None:
        achados.append(_achado("sem_frontmatter", "a nota não tem frontmatter"))
    elif erro:
        achados.append(_achado("frontmatter_invalido", erro))
    else:
        titulo = campos.get("title")
        nome = relativo.rsplit("/", 1)[-1][:-3]
        # Um modelo leva o marcador do Obsidian.
        if titulo and _titulo_normal(titulo) != _titulo_normal(nome) and "{{" not in titulo:
            achados.append(_achado("titulo_diferente", f"o title é \"{titulo}\", o arquivo é \"{nome}\""))
        if _updated_parado(texto, campos, antes):
            achados.append(_achado("updated_parado", f"a nota mudou desde o último ponto e o updated continua "
                                                     f"{campos['updated']}"))
        fonte = _fonte(campos)
        if fonte:
            if fontes_do_vault is None:
                fontes_do_vault = fontes(vault, notas.arquivos(vault))
            outras = [c for c in fontes_do_vault.get(fonte, []) if c != relativo]
            if outras:
                achados.append(_achado("source_repetido", f"o mesmo source está em {', '.join(outras)}",
                                       outras=outras))
    titulo_links = regras.caminho("veja tambem") if regras else "Veja também"
    if titulo_links and notas.secao(texto, titulo_links) is None:
        achados.append(_achado("sem_veja_tambem", f"falta a seção \"{titulo_links}\""))
    inbox = ((regras.caminho("inbox") if regras else None) or "Inbox").strip("/").lower() + "/"
    if not relativo.lower().startswith(inbox):
        codigo = notas.em_codigo(texto)
        trilha = next((c for c in TRILHA.finditer(texto) if not codigo(c.start())), None)
        if trilha:
            linha = texto.count("\n", 0, trilha.start()) + 1
            achados.append(_achado("trilha_de_garimpo", f"\"{trilha.group(0)}\" na linha {linha}: rótulo do garimpo "
                                   "que a triagem tira", linha=linha))
    quebrados = sorted({alvo for alvo in notas.wikilinks(texto) if not notas.link_existe(alvo, nomes)})
    for alvo in quebrados:
        sugestao = _sugestao(alvo, bases)
        if sugestao:
            achados.append(_achado("link_quebrado", f"[[{alvo}]] não aponta para nada (seria [[{sugestao}]]?)",
                                   alvo=alvo, sugestao=sugestao))
        else:
            achados.append(_achado("link_quebrado", f"[[{alvo}]] não aponta para nada", alvo=alvo))
    return _filtrar(resultado, regras)


def links_quebrados(vault, regras, lista=None):
    """Todo wikilink do vault que não aponta para nada: [{"arquivo", "alvo"}], um por alvo em cada nota, sem as notas
    em que uma exceção aprendida cala o `link_quebrado`. O `CLAUDE.md` não é nota."""
    lista = notas.arquivos(vault) if lista is None else lista
    nomes, saida = notas.indice(lista), []
    for caminho in lista:
        if not caminho.lower().endswith(".md") or caminho == "CLAUDE.md" or calado(regras, caminho, "link_quebrado"):
            continue
        try:
            texto, _ = notas.ler_texto(vault, caminho)
        except OSError:
            continue
        if regras and regras.dono(caminho, texto):
            continue
        saida += [{"arquivo": caminho, "alvo": alvo}
                  for alvo in sorted({a for a in notas.wikilinks(texto) if not notas.link_existe(a, nomes)})]
    return saida


def quebrados_por(vault, regras, tocados=(), removidos=()):
    """Os links quebrados que uma mudança deixou: os das notas `tocados` e os que apontavam para um dos `removidos`."""
    sumidos = notas.indice(removidos)
    return [q for q in links_quebrados(vault, regras)
            if q["arquivo"] in tocados or notas.link_existe(q["alvo"], sumidos)]


def _filtrar(resultado, regras):
    resultado["achados"] = [a for a in resultado["achados"] if not calado(regras, resultado["arquivo"], a["codigo"])]
    return resultado


def _duplicatas(lista, por_source):
    por_titulo = {}
    for caminho in lista:
        if not caminho.lower().endswith(".md") or caminho == "CLAUDE.md":
            continue
        chave = re.sub(r"\W+", " ", sem_acento(caminho.rsplit("/", 1)[-1][:-3])).strip()
        por_titulo.setdefault(chave, []).append(caminho)
    saida = [{"motivo": "mesmo título", "notas": sorted(v)} for v in por_titulo.values() if len(v) > 1]
    return saida + [{"motivo": "mesmo source", "notas": sorted(v)} for v in por_source.values() if len(v) > 1]


_PARECE_EXTENSAO = re.compile(r"\.[A-Za-z0-9]{2,5}$")


def claude_md(vault, regras, lista, arvore):
    """O `CLAUDE.md` da raiz contra a árvore: as pastas que ele não cita e o que ele cita e não existe."""
    if "CLAUDE.md" not in lista:
        return None
    texto, _ = notas.ler_texto(vault, "CLAUDE.md")
    minusculo = texto.lower()
    inbox = ((regras.caminho("inbox") if regras else None) or "Inbox").strip("/").lower()
    pastas = [p["pasta"] for p in arvore if p["pasta"]]
    nao_citadas = [p for p in pastas if p.lower() != inbox and not p.lower().startswith(inbox + "/")
                   and p.lower() not in minusculo and p.rsplit("/", 1)[-1].lower() not in minusculo
                   and not calado(regras, p, "pasta_nao_citada")]
    primeiras = {p.lower() for p in pastas if "/" not in p}
    nomes_arquivos = {c.rsplit("/", 1)[-1].lower() for c in lista}
    inexistentes = []
    for casado in re.finditer(r"`([^`\n]+)`", notas.sem_cercas(texto)):
        trecho = casado.group(1).strip()
        if re.search(r"[<>*{}|]", trecho) or re.match(r"(https?:|[~/.-]|[A-Za-z]:)", trecho):
            continue
        limpo = trecho.strip("/")
        if not (_PARECE_EXTENSAO.search(limpo) or ("/" in limpo and limpo.split("/", 1)[0].lower() in primeiras)):
            continue
        if notas.grafia_no_disco(vault, limpo) or ("/" not in limpo and limpo.lower() in nomes_arquivos):
            continue
        inexistentes.append(trecho)
    nomes = notas.indice(lista)
    inexistentes += [f"[[{alvo}]]" for alvo in notas.wikilinks(texto) if not notas.link_existe(alvo, nomes)]
    inexistentes = [c for c in dict.fromkeys(inexistentes) if not calado(regras, c, "caminho_inexistente")]
    return {"pastas_nao_citadas": nao_citadas, "caminhos_inexistentes": inexistentes}


def revisar(vault, regras):
    lista = notas.arquivos(vault)
    proprias = [c for c in lista if not de_outro_dono(vault, c, regras)]
    nomes, bases, por_fonte = notas.indice(lista), nomes_de_notas(lista), fontes(vault, proprias)
    inbox = regras.caminho("inbox") if regras else "Inbox"
    relatorio = {"notas": [], "arvore": notas.arvore(vault),
                 "pastas_vazias": notas.pastas_vazias(vault, manter=[inbox]),
                 "copias_conflito": [c for c in lista
                                     if notas.copia_conflito(c) and not calado(regras, c, "copia_conflito")],
                 "nomes_nfd": [c for c in lista if notas.nome_nfd(c) and not calado(regras, c, "nome_nfd")],
                 "fora_do_indice": None,
                 "links_quebrados_recorrentes": [], "possiveis_duplicatas": _duplicatas(proprias, por_fonte),
                 "links_markdown": notas.usa_links_markdown(vault)}
    relatorio["claude_md"] = claude_md(vault, regras, lista, relatorio["arvore"])
    citantes = {}
    for caminho in proprias:
        # shortcut: a revisão não acusa updated_parado; passar o HEAD de cada nota se o dono pedir
        resultado = conferir(vault, caminho, regras, nomes, bases, por_fonte)
        if resultado["achados"]:
            relatorio["notas"].append(resultado)
        for achado in resultado["achados"]:
            if achado["codigo"] == "link_quebrado" and not achado.get("sugestao"):
                citantes.setdefault(achado["alvo"], []).append(caminho)
    for alvo, quem in sorted(citantes.items()):
        quem = sorted(c for c in quem if not calado(regras, c, "link_quebrado_recorrente"))
        if len(quem) >= RECORRENTE:
            relatorio["links_quebrados_recorrentes"].append({"alvo": alvo, "notas": quem})
    indice = regras.caminho("indice") if regras else None
    if indice and indice in lista:
        texto, _ = notas.ler_texto(vault, indice)
        citados = notas.indice([alvo for alvo in notas.wikilinks(texto)])
        pular = {indice.lower(), "claude.md"}
        relatorio["fora_do_indice"] = [
            c for c in proprias if c.lower().endswith(".md") and c.lower() not in pular
            and not (inbox and c.lower().startswith(inbox.lower() + "/"))
            and not (notas.link_existe(c[:-3], citados) or notas.link_existe(c.rsplit("/", 1)[-1][:-3], citados))]
    return relatorio
