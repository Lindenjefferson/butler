"""Gerador das skills portáteis: monta, a partir dos `SKILL.md` do plugin, pastas de skills para ambientes onde o plugin
inteiro não entra (Muse, Claude Duet). Fica fora de `plugins/butler/`: é ferramenta de construção, não se instala.

Uso: `python portatil/gerar.py [--ambiente muse|claude-ai] [--zip PASTA] [--neutra REF]`

Marcação (nos `SKILL.md` e nas `references/` do plugin; comentários HTML, que o Claude Code lê como texto neutro):
- `<!-- acesso: <capacidade> -->` ... `<!-- /acesso -->`: o trecho é o que o plugin faz (script, hook, histórico);
  na portátil vira o texto da capacidade no adaptador do ambiente.
- `<!-- so-plugin -->` ... `<!-- /so-plugin -->`: o trecho só vale no plugin; na portátil some.
- Bloco que ocupa linhas inteiras é trocado como parágrafo; bloco dentro de uma linha, inline. Blocos não se aninham.

Adaptador (`portatil/adaptadores/<ambiente>.md`): uma seção `## <capacidade>` por item de `CAPACIDADES`, todas presentes,
sem repetir nem inventar. O texto da seção (sem as linhas em branco das pontas) é a troca; seção vazia vale "".
A capacidade com sufixo `_frase` é a forma que cabe no meio de uma frase (ex.: `preambulo_frase`, numa lista de passos);
com sufixo `_passo`, uma frase no imperativo que abre um passo numerado (ex.: `gravar_passo`).

`portatil/skills.json`: `{"<skill>": {"referencias": ["<r>", ...], "tirar_da_descricao": ["<trecho exato>", ...]}}`.
`referencias` lista os `references/<r>.md` da skill que a portátil leva; `tirar_da_descricao` os trechos exatos que a
descrição do plugin tem e a portátil não deve ter. Um item `["<trecho>", "<troca>"]` troca o trecho em vez de tirar
(ex.: devolver o "e" antes do último item de uma lista que perdeu o fim).

Saída: `portatil/<ambiente>/butler-<skill>/SKILL.md` e `references/<r>.md`. A referência de outra skill portada, citada
pelo caminho do plugin, é copiada junto. Nada do que só existe no plugin (`sobras`) pode sobrar no arquivo gerado.
`--neutra REF` confere que a marcação não mudou o texto que o plugin lê: compara cada arquivo levado, sem marcação,
com o mesmo arquivo em `REF` do git (sai com 1 se algum diferir). `--zip PASTA` grava também `PASTA/<ambiente>/
butler-<skill>.zip`; recusa uma PASTA dentro do repositório. `BUTLER_PORTATIL_REPO` troca a raiz do repositório (testes).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

CAPACIDADES = ("preambulo", "preambulo_frase", "regras_frase", "ler", "gravar", "gravar_frase", "gravar_passo", "criar",
               "mover", "mover_frase", "renomear", "apagar", "apagar_frase", "ponto", "duvida", "duvida_frase", "fim",
               "conferir", "conferir_frase", "desfazer", "aprender", "sensivel", "pesquisar", "conferir_dados",
               "conferir_dados_frase", "diferencas_frase", "modo_direto",
               "sem_historico_frase", "bastidores", "lote_frase", "mudanca_de_fora_frase", "conferir_depois_frase",
               "so_no_pc", "fora_do_inbox", "pessoa_padrao_frase", "depois_do_fim_frase")
AMBIENTES = ("muse", "claude-ai")

_TOKEN = r"<!--\s*(?:acesso:\s*[\w-]+|/acesso|so-plugin|/so-plugin)\s*-->"
_RE_TOKEN = re.compile(_TOKEN)
_RE_ABRE = re.compile(r"^<!--\s*(acesso:\s*([\w-]+)|so-plugin)\s*-->$")
_RE_INLINE = re.compile(r"<!--\s*acesso:\s*([\w-]+)\s*-->(.*?)<!--\s*/acesso\s*-->|"
                        r"<!--\s*so-plugin\s*-->(.*?)<!--\s*/so-plugin\s*-->")


def ler_adaptador(texto):
    secoes, atual = {}, None
    for linha in texto.split("\n"):
        achado = re.match(r"^## (\S.*?)\s*$", linha)
        if achado:
            atual = achado.group(1)
            if atual in secoes:
                raise ValueError(f"adaptador: capacidade repetida: {atual}")
            if atual not in CAPACIDADES:
                raise ValueError(f"adaptador: capacidade desconhecida: {atual}")
            secoes[atual] = []
        elif atual is not None:
            secoes[atual].append(linha)
    faltam = [c for c in CAPACIDADES if c not in secoes]
    if faltam:
        raise ValueError(f"adaptador: faltam capacidades: {', '.join(faltam)}")
    return {cap: "\n".join(linhas).strip("\n") if any(l.strip() for l in linhas) else ""
            for cap, linhas in secoes.items()}


def _troca(cap, adaptador, numero):
    if cap not in adaptador:
        raise ValueError(f"linha {numero}: capacidade fora do adaptador: {cap}")
    return adaptador[cap]


def trocar_blocos(texto, adaptador):
    linhas = texto.split("\n")
    saida, i, pular_vazia = [], 0, False
    while i < len(linhas):
        linha, numero = linhas[i], i + 1
        if pular_vazia:
            pular_vazia = False
            if not linha.strip():
                i += 1
                continue
        if not _RE_TOKEN.search(linha):
            saida.append(linha)
            i += 1
            continue
        abre = _RE_ABRE.match(linha.strip())
        if abre:
            fechamento = "/so-plugin" if abre.group(1) == "so-plugin" else "/acesso"
            j = i + 1
            while j < len(linhas):
                fim = linhas[j].strip()
                if re.fullmatch(rf"<!--\s*{re.escape(fechamento)}\s*-->", fim):
                    break
                if _RE_TOKEN.search(linhas[j]):
                    raise ValueError(f"linha {j + 1}: bloco dentro de bloco (aberto na linha {numero})")
                j += 1
            else:
                raise ValueError(f"linha {numero}: bloco sem fechar")
            troca = "" if abre.group(2) is None else _troca(abre.group(2), adaptador, numero)
            if troca:
                saida.extend(troca.split("\n"))
            else:
                if saida and not saida[-1].strip():
                    pular_vazia = True
            i = j + 1
            continue

        def inline(m):
            if _RE_TOKEN.search(m.group(2) or m.group(3) or ""):
                raise ValueError(f"linha {numero}: bloco dentro de bloco")
            if m.group(1) is None:
                return ""
            return _troca(m.group(1), adaptador, numero).rstrip("\n")

        nova = _RE_INLINE.sub(inline, linha)
        resto = _RE_TOKEN.search(nova)
        if resto:
            if "/" in resto.group(0):
                raise ValueError(f"linha {numero}: fechamento sem abertura")
            raise ValueError(f"linha {numero}: bloco sem fechar")
        saida.append(nova)
        i += 1
    return "\n".join(saida)


def trocar_caminhos(texto, skill, portadas):
    copiar = set()

    def referencia(m):
        outra, ref = m.group(1), m.group(2)
        if outra != skill and outra in portadas:
            copiar.add((outra, ref))
        return f"references/{ref}.md"

    texto = re.sub(r"\$\{CLAUDE_PLUGIN_ROOT\}/skills/([\w-]+)/references/([\w.-]+?)\.md", referencia, texto)
    texto = re.sub(r"(`?)\$\{CLAUDE_PLUGIN_ROOT\}/skills/([\w-]+)/SKILL\.md\1",
                   lambda m: f"a skill `butler-{m.group(2)}`", texto)
    return texto, copiar


def trocar_nomes(texto):
    return re.sub(r"\bbutler:([\w-]+)", r"butler-\1", texto)


def descricao_portatil(descricao, tirar):
    for item in tirar:
        trecho, troca = (item, "") if isinstance(item, str) else item
        if trecho not in descricao:
            raise ValueError(f"trecho não está na descrição: {trecho!r}")
        descricao = descricao.replace(trecho, troca, 1)
    descricao = re.sub(r",(\s*,)+", ",", descricao)
    descricao = re.sub(r";(\s*;)+", ";", descricao)
    descricao = re.sub(r"[ \t]{2,}", " ", descricao)
    descricao = re.sub(r"\s+([,;.])", r"\1", descricao)
    return descricao.strip()


_SOBRAS = (("`B ", r"`B[ `]"), ("${CLAUDE_PLUGIN_ROOT}", r"\$\{CLAUDE_PLUGIN_ROOT\}"), ("butler.py", r"butler\.py"),
           ("python.sh", r"python\.sh"), ("CLAUDE_SESSION_ID", r"CLAUDE_SESSION_ID"), ("$ARGUMENTS", r"\$ARGUMENTS"),
           ("/butler:", r"/butler:"), ("<!-- acesso", r"<!--\s*acesso"), ("<!-- so-plugin", r"<!--\s*so-plugin"),
           ("hook", r"\bhooks?\b"))


def sobras(texto):
    achados = []
    for numero, linha in enumerate(texto.split("\n"), 1):
        for nome, padrao in _SOBRAS:
            for _ in re.finditer(padrao, linha, re.IGNORECASE if nome == "hook" else 0):
                achados.append(f"linha {numero}: {nome}")
    return achados


def sem_marcacao(texto):
    saida = []
    for linha in texto.split("\n"):
        limpa = _RE_TOKEN.sub("", linha)
        if linha.strip() and not limpa.strip():
            continue
        saida.append(limpa)
    return "\n".join(saida)


def _raiz():
    return os.environ.get("BUTLER_PORTATIL_REPO") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _ler(caminho):
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        return arquivo.read()


def _gravar(caminho, texto):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as arquivo:
        arquivo.write(texto)


def _fonte(repo, skill):
    return os.path.join(repo, "plugins", "butler", "skills", skill)


def _frontmatter(texto, arquivo):
    achado = re.match(r"^---\n(.*?)\n---\n", texto, re.DOTALL)
    if not achado:
        raise ValueError(f"{arquivo}: sem frontmatter")
    campos = {}
    for linha in achado.group(1).split("\n"):
        nome, _, valor = linha.partition(":")
        campos[nome.strip()] = valor.strip()
    return campos, texto[achado.end():]


def _processar(texto, skill, portadas, adaptador):
    texto = trocar_blocos(texto, adaptador)
    texto, copiar = trocar_caminhos(texto, skill, portadas)
    return trocar_nomes(texto), copiar


def gerar(ambiente, saida, repo):
    config = json.loads(_ler(os.path.join(repo, "portatil", "skills.json")))
    adaptador = ler_adaptador(_ler(os.path.join(repo, "portatil", "adaptadores", f"{ambiente}.md")))
    portadas = set(config)
    arquivos = {}
    for skill, dados in config.items():
        pasta = f"butler-{skill}"
        origem = os.path.join(_fonte(repo, skill), "SKILL.md")
        campos, corpo = _frontmatter(_ler(origem), origem)
        descricao = descricao_portatil(campos.get("description", ""), dados.get("tirar_da_descricao", []))
        corpo, copiar = _processar(corpo, skill, portadas, adaptador)
        arquivos[f"{pasta}/SKILL.md"] = (
            f"---\nname: {pasta}\ndescription: {descricao}\n---\n"
            f"<!-- Gerado por portatil/gerar.py a partir de plugins/butler/skills/{skill}. "
            f"Não edite: mude a fonte e gere de novo. -->\n{corpo}")
        fila = [(skill, r) for r in dados.get("referencias", [])] + sorted(copiar)
        feitas = set()
        while fila:
            dono, ref = fila.pop(0)
            if (dono, ref) in feitas:
                continue
            feitas.add((dono, ref))
            texto = _ler(os.path.join(_fonte(repo, dono), "references", f"{ref}.md"))
            texto, mais = _processar(texto, dono, portadas, adaptador)
            fila += sorted(mais)
            arquivos[f"{pasta}/references/{ref}.md"] = texto
    for relativo, texto in arquivos.items():
        pasta = relativo.split("/")[0]
        for ref in re.findall(r"references/([\w.-]+?\.md)", texto):
            if f"{pasta}/references/{ref}" not in arquivos:
                raise ValueError(f"{relativo}: referência solta, não levada: references/{ref}")
    for relativo, texto in arquivos.items():
        achados = sobras(texto)
        if achados:
            raise ValueError(f"{relativo}: sobrou do plugin: {'; '.join(achados)}")
    for relativo, texto in arquivos.items():
        _gravar(os.path.join(saida, *relativo.split("/")), texto)
    return list(arquivos)


def _neutra(ref, repo):
    config = json.loads(_ler(os.path.join(repo, "portatil", "skills.json")))
    diferem = []
    for skill, dados in config.items():
        base = f"plugins/butler/skills/{skill}"
        for relativo in [f"{base}/SKILL.md"] + [f"{base}/references/{r}.md" for r in dados.get("referencias", [])]:
            atual = sem_marcacao(_ler(os.path.join(repo, *relativo.split("/"))))
            processo = subprocess.run(["git", "-C", repo, "show", f"{ref}:{relativo}"], capture_output=True)
            if processo.returncode != 0 or processo.stdout.decode("utf-8") != atual:
                diferem.append(relativo)
    return diferem


def _dentro(pasta, repo):
    pasta, repo = os.path.realpath(pasta), os.path.realpath(repo)
    try:
        return os.path.commonpath([pasta, repo]) == repo
    except ValueError:
        return False


def _zipar(saida, destino):
    os.makedirs(destino, exist_ok=True)
    for nome in sorted(os.listdir(saida)):
        pasta = os.path.join(saida, nome)
        if not os.path.isdir(pasta):
            continue
        with zipfile.ZipFile(os.path.join(destino, f"{nome}.zip"), "w", zipfile.ZIP_DEFLATED) as pacote:
            for raiz, _, nomes in os.walk(pasta):
                for arquivo in sorted(nomes):
                    caminho = os.path.join(raiz, arquivo)
                    pacote.write(caminho, os.path.relpath(caminho, saida).replace(os.sep, "/"))


def main(argv):
    ambientes, zip_pasta, neutra, i = list(AMBIENTES), None, None, 0
    try:
        while i < len(argv):
            if argv[i] == "--ambiente":
                ambientes = [argv[i + 1]]
            elif argv[i] == "--zip":
                zip_pasta = argv[i + 1]
            elif argv[i] == "--neutra":
                neutra = argv[i + 1]
            else:
                raise IndexError
            i += 2
    except IndexError:
        print("uso: python portatil/gerar.py [--ambiente muse|claude-ai] [--zip PASTA] [--neutra REF]")
        return 2
    repo = _raiz()
    if neutra:
        diferem = _neutra(neutra, repo)
        for relativo in diferem:
            print(f"difere de {neutra}: {relativo}")
        if not diferem:
            print(f"marcação neutra: nenhum arquivo difere de {neutra}")
        return 1 if diferem else 0
    if zip_pasta and _dentro(zip_pasta, repo):
        print("--zip recusado: a pasta está dentro do repositório")
        return 2
    for ambiente in ambientes:
        saida = os.path.join(repo, "portatil", ambiente)
        shutil.rmtree(saida, ignore_errors=True)
        try:
            gravados = gerar(ambiente, saida, repo)
        except ValueError as erro:
            print(f"{ambiente}: {erro}")
            return 1
        print(f"{ambiente}: {len(gravados)} arquivos em {saida}")
        if zip_pasta:
            _zipar(saida, os.path.join(zip_pasta, ambiente))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
