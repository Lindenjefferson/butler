"""Leitura de `Sistema/Regras do Butler.md`, a nota do vault que diz o que o Butler protege.

O plugin não traz nenhuma regra de um vault: elas moram nesta nota, que a pessoa lê e edita no Obsidian. O script lê
só as seções que dá para conferir sem um modelo; o resto da nota (as exceções escritas em prosa, por exemplo) é lido
pela skill. Títulos de seção, comparados sem acento e sem maiúsculas:

- `## Notas protegidas` e `## Formato rígido`: cada item é `- \\`<caminho ou glob>\\` — <explicação>`. Glob com `*`
  (dentro de uma pasta) e `**` (em qualquer profundidade), relativo ao vault, com `/`.
- `## Exceções aprendidas`: um item com dois trechos em código, `- \\`<glob>\\` \\`<código de achado>\\` — <por quê>`,
  cala aquele achado da conferência naquelas notas. Item sem o segundo trecho é só texto para a skill.
- `## Liberações de dado sensível`: `- \\`<impressão digital>\\` — <arquivo e motivo>`, para um alarme falso ou um
  binário que a pessoa liberou. Um item com um caminho ou glob no lugar da digital (`- \\`Anexos/**\\` — prints`)
  libera os binários daquela pasta, nunca um dado sensível num texto. Um valor com cara de digital (hexadecimal)
  vale também como caminho, para uma pasta de nome hexadecimal não ser liberada calada pela metade.
- `## Caminhos`: `- <nome>: \\`<caminho>\\``, com os nomes `inbox` (padrão `Inbox`), `indice` (a nota índice, sem
  padrão), `pendencias` (sem padrão), `novidades` (sem padrão), `registro de links` (sem padrão), `veja tambem` (o título da seção de links
  no fim das notas, padrão `Veja também`) e `nuvem` (a raiz da nuvem sincronizada onde o vault está, sem padrão; um
  caminho absoluto do sistema operacional, não relativo ao vault).
- `## Nuvem: pastas fora da varredura`: cada item é `- \\`<caminho ou glob>\\` — <explicação>`, igual a `Notas
  protegidas`, mas os caminhos são absolutos (fora do vault) e dizem o que a preparação e qualquer rotina que olhe a
  nuvem nunca devem varrer, por privacidade.
- `## Listas para fichar` (ou `## Listas da colheita`, o título antigo, ainda aceito): `- <classificação>: \\`<caminho>\\`
  — <explicação>`, a lista em que a triagem, ao fichar, grava cada classificação do garimpo, qualquer uma, não só `filme`,
  `viagem` ou `receita`. `<destino>` no caminho quer dizer uma nota por destino (a nota de cada viagem). Classificação
  sem linha aqui vira nota no Inbox, como todo link. A chave no dicionário devolvido por `situacao` continua
  `colheita`, por compatibilidade com quem já lê esse campo.
- `## Modo sem supervisão`: ausente, nada muda (uma trava de outra sessão só sai com `--forcar` depois de um sim,
  como sempre). Presente, com `- trava abandonada depois de: \\`<N> min\\``: uma trava mais velha que `<N>` minutos
  (pela `atualizado`) é tratada como abandonada e liberada sozinha pelo próprio `inicio`, sem pedir sim — pensado
  para quando não há ninguém para responder esse sim (um serviço de pé). Só minutos: um valor em outra unidade
  (`2 h`) conta como não declarado. Trava `corrompida` nunca entra nessa conta
  (a idade não é confiável): continua exigindo `--forcar`. Vale só para a trava; não muda nenhuma outra parada.
- `## Preferências`: cada item é uma frase, `- <preferência>`, sobre como o Butler conduz e mostra as coisas neste
  vault (o formato de um plano, o que não precisa ser perguntado de novo). O script só repassa, em `preferencias`; a
  skill lê. Uma preferência nunca dispensa uma parada.
- `## Pessoa padrão`: `- \\`<valor>\\` — <explicação>`, de quem é uma nota nova quando o conteúdo não indica outra
  pessoa. Vale o primeiro item com trecho em código que não começa com `<` (o molde não preenchido); devolvida em
  `pessoa_padrao` (`None` sem a seção).
- `## Fila`: `- tamanho do lote: \\`<N>\\`` (inteiro maior que zero; outro valor conta como não declarado) e um
  `- pular: \\`<nome do bloco>\\` — <motivo>` por bloco (um nome que começa com `<` é o molde e não vale), o que a
  `butler:fila` não pergunta de novo. Devolvida em `fila`, `{"tamanho_lote": <N ou None>, "pular": [<blocos>]}`.
- `## Notas de outro dono`: as notas que outro programa gera e o Butler nunca escreve (ver `de_outro_dono`). Um item
  é um glob, `- \\`<glob>\\` — <explicação>`, ou uma propriedade do frontmatter, `- propriedade: \\`<nome>\\` —
  <explicação>`, que marca toda nota em que ela tem valor. Devolvidas em `outro_dono` e `outro_dono_propriedades`.
- Destino pelo MCP: em `## Listas para fichar`, o valor pode ser `mcp <servidor> › <quadro> [› <seção>]` no lugar de um
  caminho (`>` também separa). O texto cru continua em `colheita`; o destino lido vem em `fichar_mcp`, como
  `{"servidor", "quadro", "secao"}` (`secao` None sem ela).
- `## Estágio pelo MCP`: `- <type>: \\`mcp <servidor> › <quadro>\\``, o `type` de nota cujo estágio mora num quadro e não
  no frontmatter. Devolvido em `estagio_mcp`.
- `## Pessoa no MCP`: `- \\`<valor da nota>\\` → \\`<de_quem>\\`` (ou `->`), o que o campo de pessoa da nota vale no MCP.
  Vale o primeiro item de cada valor. Devolvida em `pessoa_mcp`.
Nestas seções, um trecho que começa com `<` é o molde e não vale.

O `CLAUDE.md` da raiz e a própria nota de regras são sempre protegidos, estejam ou não na lista.
"""
import os
import re
import unicodedata

from . import notas

ARQUIVO = "Sistema/Regras do Butler.md"
SEMPRE_PROTEGIDAS = ("CLAUDE.md", ARQUIVO)
PADROES = {"inbox": "Inbox", "veja tambem": "Veja também"}
_CODIGO = re.compile(r"`([^`]+)`")
_DIGITAL = re.compile(r"[0-9a-f]{12,64}")


def sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn").lower().strip()


def destino_mcp(valor):
    """`mcp <servidor> › <quadro> [› <seção>]` lido em servidor, quadro e seção; None para um caminho ou o molde."""
    casado = re.match(r"^mcp\s+(.+)$", valor.strip(), re.I)
    partes = [p.strip() for p in re.split("[›>]", casado.group(1))] if casado else []
    if len(partes) not in (2, 3) or not all(partes) or "<" in casado.group(1):
        return None
    return {"servidor": partes[0], "quadro": partes[1], "secao": partes[2] if len(partes) == 3 else None}


def _explicacao(corpo):
    """O que vem depois do trecho em código de um item, sem o travessão."""
    return re.sub(r"^\s*[—–-]*\s*", "", corpo.split("`", 2)[2]).strip()


def _propriedades(texto):
    """Os nomes, em minúsculas, das propriedades com valor no frontmatter. Diferente do `notas.frontmatter`, não para
    numa linha que não entende: uma chave estranha antes não pode esconder de quem é a nota."""
    linhas = texto.lstrip(chr(0xFEFF)).splitlines()
    if not linhas or linhas[0].strip() != "---":
        return set()
    achadas, chave = set(), None
    for linha in linhas[1:]:
        if linha.strip() == "---":
            break
        valor = linha.strip()
        if not valor or valor.startswith("#"):
            continue
        if not linha.startswith((" ", "\t", "-")):
            chave, _, valor = linha.partition(":")
            chave = chave.strip().strip("\"'").lower()
        if chave and valor.strip().strip("\"'"):
            achadas.add(chave)
    return achadas


class Regras:
    def __init__(self, texto=""):
        self.protegidas, self.rigidas = [], []
        self.excecoes, self.liberacoes, self.caminhos = [], set(), dict(PADROES)
        self.binarios_liberados = []
        self.colheita = {}
        self.nuvem_ignorada = []
        self.sem_supervisao = {}
        self.preferencias = []
        self.pessoa_padrao = None
        self.fila = {"tamanho_lote": None, "pular": []}
        self.outro_dono, self.outro_dono_propriedades = [], []
        self.fichar_mcp, self.estagio_mcp, self.pessoa_mcp = {}, {}, {}
        secao, em_codigo = None, False
        for linha in texto.splitlines():
            if linha.lstrip().startswith(("```", "~~~")):
                em_codigo = not em_codigo
            if em_codigo:
                continue  # um exemplo dentro de bloco de código não é regra
            titulo = re.match(r"^##\s+(.+?)\s*$", linha)
            if titulo:
                secao = sem_acento(titulo.group(1))
                continue
            item = re.match(r"^\s*[-*]\s+(.*)$", linha)
            if not item or secao is None:
                continue
            corpo = item.group(1)
            codigos = _CODIGO.findall(corpo)
            if secao == "pessoa padrao":
                if self.pessoa_padrao is None and codigos and not codigos[0].strip().startswith("<"):
                    self.pessoa_padrao = codigos[0].strip()
                continue
            if secao == "fila":
                par = re.match(r"^([^:`]+):\s*`([^`]+)`", corpo)
                nome, valor = (sem_acento(par.group(1)), par.group(2).strip()) if par else ("", "")
                if nome == "tamanho do lote" and valor.isdigit() and int(valor) > 0:
                    self.fila["tamanho_lote"] = int(valor)
                elif nome == "pular" and not valor.startswith("<"):
                    self.fila["pular"].append(valor)
                continue
            if secao in ("caminhos", "listas para fichar", "listas da colheita", "modo sem supervisao"):
                par = re.match(r"^([^:`]+):\s*`([^`]+)`", corpo)
                if par:
                    destino = (self.caminhos if secao == "caminhos" else
                               self.sem_supervisao if secao == "modo sem supervisao" else self.colheita)
                    nome, valor = sem_acento(par.group(1)), par.group(2).strip().rstrip("/")
                    # `nuvem` é absoluto: a barra do começo de um caminho do Linux fica.
                    destino[nome] = valor if nome == "nuvem" else valor.lstrip("/")
                    if destino is self.colheita and destino_mcp(valor):
                        self.fichar_mcp[nome] = destino_mcp(valor)
                continue
            if secao == "estagio pelo mcp":
                par = re.match(r"^([^:`<]+):\s*`([^`]+)`", corpo)
                if par and destino_mcp(par.group(2)):
                    self.estagio_mcp[sem_acento(par.group(1))] = destino_mcp(par.group(2))
                continue
            if secao == "pessoa no mcp":
                par = re.match(r"^`([^`<]+)`\s*(?:→|->)\s*`([^`<]+)`", corpo)
                if par:
                    self.pessoa_mcp.setdefault(par.group(1).strip(), par.group(2).strip())
                continue
            if secao == "preferencias":
                self.preferencias.append(corpo.strip())
                continue
            if not codigos:
                continue
            if secao == "notas de outro dono":
                valor = codigos[0].strip()
                if not valor.startswith("<"):
                    lista = (self.outro_dono_propriedades if re.match(r"propriedade\s*:", corpo, re.I)
                             else self.outro_dono)
                    lista.append((valor, _explicacao(corpo)))
            elif secao == "notas protegidas":
                self.protegidas.append(codigos[0].strip())
            elif secao == "nuvem: pastas fora da varredura":
                self.nuvem_ignorada.append(codigos[0].strip())
            elif secao == "formato rigido":
                self.rigidas.append(codigos[0].strip())
            elif secao == "excecoes aprendidas" and len(codigos) >= 2:
                self.excecoes.append((codigos[0].strip(), codigos[1].strip()))
            elif secao.startswith("liberacoes"):
                valor = codigos[0].strip()
                # Um nome de pasta pode ter cara de digital (um export com hash): o valor vale pelos dois jeitos.
                if _DIGITAL.fullmatch(valor.lower()):
                    self.liberacoes.add(valor.lower())
                self.binarios_liberados.append(valor)

    def protegida(self, caminho):
        return caminho in SEMPRE_PROTEGIDAS or casa(caminho, self.protegidas)

    def rigida(self, caminho):
        return casa(caminho, self.rigidas)

    def dono(self, caminho, *textos):
        """A explicação da primeira regra de `## Notas de outro dono` que casa: o caminho, ou a propriedade com valor no
        frontmatter de um dos `textos`. None quando a nota é do Butler."""
        for glob, explicacao in self.outro_dono:
            if casa(caminho, [glob]):
                return explicacao or "gerada por outro programa"
        for texto in textos if self.outro_dono_propriedades else ():
            campos = _propriedades(texto or "")
            for propriedade, explicacao in self.outro_dono_propriedades:
                if propriedade.lower() in campos:
                    return explicacao or "gerada por outro programa"
        return None

    def calado(self, caminho, codigo):
        return any(cod == codigo and casa(caminho, [glob]) for glob, cod in self.excecoes)

    def libera_binario(self, caminho, marca):
        """O binário pode entrar no histórico: liberado pela digital ou pela pasta."""
        return marca in self.liberacoes or casa(caminho, self.binarios_liberados)

    def caminho(self, nome):
        return self.caminhos.get(nome)

    def prazo_trava_abandonada(self):
        """Minutos declarados em `## Modo sem supervisão` para liberar uma trava sozinho, ou None sem a seção."""
        valor = self.sem_supervisao.get("trava abandonada depois de")
        numero = re.fullmatch(r"\s*(\d+)\s*min(?:utos?)?\s*", valor or "", re.I)  # `2 h` não vira 2 minutos
        return int(numero.group(1)) if numero else None

    def como_dict(self):
        return {"protegidas": self.protegidas, "rigidas": self.rigidas,
                "excecoes": [{"glob": g, "codigo": c} for g, c in self.excecoes],
                "liberacoes": sorted(self.liberacoes),
                "binarios_liberados": self.binarios_liberados, "caminhos": self.caminhos, "colheita": self.colheita,
                "nuvem_ignorada": self.nuvem_ignorada, "sem_supervisao": self.sem_supervisao,
                "preferencias": self.preferencias, "pessoa_padrao": self.pessoa_padrao, "fila": self.fila,
                "outro_dono": [{"glob": g, "explicacao": e} for g, e in self.outro_dono],
                "outro_dono_propriedades": [{"propriedade": p, "explicacao": e}
                                            for p, e in self.outro_dono_propriedades],
                "fichar_mcp": self.fichar_mcp, "estagio_mcp": self.estagio_mcp, "pessoa_mcp": self.pessoa_mcp}


def de_outro_dono(vault, caminho, regras, texto=None):
    """De quem é a nota que o Butler não escreve (a explicação da regra), ou None. A propriedade vale no arquivo do
    disco e no `texto`, quando dado (o conteúdo que vai ser escrito, ou a versão do histórico de uma nota apagada)."""
    if not regras:
        return None
    try:
        disco = notas.ler_texto(vault, caminho)[0] if regras.outro_dono_propriedades else None
    except OSError:
        disco = None
    return regras.dono(caminho, disco, texto)


def calado(regras, caminho, codigo):
    """Uma exceção aprendida cala este achado nesta nota (sem regras, nada é calado)."""
    return bool(regras and regras.calado(caminho, codigo))


def _glob_para_regex(glob):
    partes, i = [], 0
    while i < len(glob):
        if glob.startswith("**/", i):
            partes.append("(?:.*/)?")
            i += 3
        elif glob.startswith("**", i):
            partes.append(".*")
            i += 2
        elif glob[i] == "*":
            partes.append("[^/]*")
            i += 1
        elif glob[i] == "?":
            partes.append("[^/]")
            i += 1
        else:
            partes.append(re.escape(glob[i]))
            i += 1
    return re.compile("^" + "".join(partes) + "$", re.IGNORECASE)


def casa(caminho, globs):
    caminho = unicodedata.normalize("NFC", caminho.replace("\\", "/"))
    for glob in globs:
        glob = unicodedata.normalize("NFC", glob.replace("\\", "/").strip("/"))
        if _glob_para_regex(glob).match(caminho) or (not any(c in glob for c in "*?") and
                                                      caminho.lower().startswith(glob.lower() + "/")):
            return True
    return False


def ler(vault):
    """As regras do vault, ou None se a nota não existe ou não dá para ler (o Butler trabalha sem histórico)."""
    try:
        with open(os.path.join(vault, *ARQUIVO.split("/")), encoding="utf-8-sig") as arquivo:
            return Regras(arquivo.read())
    except (OSError, UnicodeDecodeError):
        return None

