"""Gerador das skills portáteis: adaptador, blocos marcados, caminhos, nomes, descrição, sobras e a pasta gerada."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(RAIZ, "plugins", "butler", "skills", "gerente", "tests"))
sys.path.insert(0, os.path.dirname(AQUI))

from apoio import rodar_testes  # noqa: E402
import gerar  # noqa: E402


def adaptador_texto(**troca):
    return "# Adaptador\n\nintrodução ignorada\n\n" + "".join(
        f"## {cap}\n\n{troca.get(cap, f'texto de {cap}')}\n\n" for cap in gerar.CAPACIDADES)


def falha(funcao, *args, trecho=None):
    try:
        funcao(*args)
    except ValueError as erro:
        assert trecho is None or trecho in str(erro), str(erro)
        return
    raise AssertionError("esperava ValueError")


def adaptador(**troca):
    return gerar.ler_adaptador(adaptador_texto(**troca))


def test_adaptador_completo():
    dados = gerar.ler_adaptador(adaptador_texto(ponto=""))
    assert set(dados) == set(gerar.CAPACIDADES)
    assert dados["ponto"] == ""
    assert dados["ler"] == "texto de ler"


def test_docstring_explica_cada_capacidade():
    linhas = [l.split("|")[1] for l in gerar.__doc__.split("\n") if l.startswith("| `")]
    explicadas = {nome for linha in linhas for nome in re.findall(r"`(\w+)`", linha)}
    assert explicadas == set(gerar.CAPACIDADES), set(gerar.CAPACIDADES) ^ explicadas


def test_adaptador_sem_capacidade_falha():
    falha(gerar.ler_adaptador, adaptador_texto().replace("## ponto", "### ponto"))


def test_adaptador_com_capacidade_desconhecida_falha():
    falha(gerar.ler_adaptador, adaptador_texto() + "## inventada\n\nx\n")


def test_adaptador_repetido_falha():
    falha(gerar.ler_adaptador, adaptador_texto() + "## ler\n\nx\n")


def test_bloco_de_paragrafo():
    texto = "a\n\n<!-- acesso: ponto -->\nB ponto x\n<!-- /acesso -->\n\nb\n"
    assert gerar.trocar_blocos(texto, adaptador(ponto="Anote a nota.")) == "a\n\nAnote a nota.\n\nb\n"


def test_bloco_vazio_some_sem_buraco():
    texto = "a\n\n<!-- acesso: ponto -->\nB ponto x\n<!-- /acesso -->\n\nb\n"
    assert gerar.trocar_blocos(texto, adaptador(ponto="")) == "a\n\nb\n"


def test_bloco_inline_troca_sem_quebrar_linha():
    texto = "Anote com <!-- acesso: duvida -->`B duvida`<!-- /acesso --> na hora.\n"
    assert gerar.trocar_blocos(texto, adaptador(duvida="uma linha na resposta")) == \
        "Anote com uma linha na resposta na hora.\n"


def test_so_plugin_some():
    texto = "a\n\n<!-- so-plugin -->\ncoisa do plugin\n<!-- /so-plugin -->\n\nb\n"
    assert gerar.trocar_blocos(texto, adaptador()) == "a\n\nb\n"


def test_bloco_sem_fechar_falha():
    falha(gerar.trocar_blocos, "a\n<!-- acesso: ponto -->\nx\n", adaptador(), trecho="linha 2")


def test_bloco_aninhado_falha():
    texto = "a\n<!-- acesso: ponto -->\n<!-- so-plugin -->\nx\n<!-- /so-plugin -->\n<!-- /acesso -->\n"
    falha(gerar.trocar_blocos, texto, adaptador(), trecho="linha 3")


def test_fechamento_sem_abertura_falha():
    falha(gerar.trocar_blocos, "a\nb\n<!-- /acesso -->\n", adaptador(), trecho="linha 3")


def test_capacidade_fora_do_adaptador_falha():
    falha(gerar.trocar_blocos, "a\n<!-- acesso: voar -->\nx\n<!-- /acesso -->\n", adaptador(), trecho="linha 2")


def test_referencia_de_outra_skill_vira_nome_ou_copia():
    portadas = {"gerente", "triagem"}
    texto, copiar = gerar.trocar_caminhos(
        "veja ${CLAUDE_PLUGIN_ROOT}/skills/gerente/SKILL.md e "
        "${CLAUDE_PLUGIN_ROOT}/skills/triagem/references/fichar.md", "triagem", portadas)
    assert texto == "veja a skill `butler-gerente` e references/fichar.md", texto
    assert copiar == set()
    texto, copiar = gerar.trocar_caminhos("${CLAUDE_PLUGIN_ROOT}/skills/triagem/references/fichar.md", "gerente",
                                          portadas)
    assert texto == "references/fichar.md"
    assert copiar == {("triagem", "fichar")}


def test_skill_entre_crases_nao_fica_com_crase_dobrada():
    texto, _ = gerar.trocar_caminhos("leia `${CLAUDE_PLUGIN_ROOT}/skills/gerente/SKILL.md` se", "triagem", {"gerente"})
    assert texto == "leia a skill `butler-gerente` se", texto


def test_sem_marcacao():
    texto = "a\n<!-- acesso: ponto -->\nB ponto\n<!-- /acesso -->\nb <!-- so-plugin -->x<!-- /so-plugin --> c\n"
    assert gerar.sem_marcacao(texto) == "a\nB ponto\nb x c\n"


def test_nomes():
    assert gerar.trocar_nomes("use butler:triagem") == "use butler-triagem"
    assert gerar.trocar_nomes("chame /butler:triagem") == "chame /butler:triagem"


def test_tirar_da_descricao():
    descricao = 'Faz X, como "a", "b" e "c". Não use para Y.'
    assert gerar.descricao_portatil(descricao, ['"b" e ']) == 'Faz X, como "a", "c". Não use para Y.'
    assert gerar.descricao_portatil("Faz X, ou Y, ou Z.", [", ou Y"]) == "Faz X, ou Z."


def test_tirar_da_descricao_ausente_falha():
    falha(gerar.descricao_portatil, "Faz X.", ["Y"])


def test_trocar_na_descricao():
    descricao = 'Faz X, como "a", "b", "c" e "d".'
    assert gerar.descricao_portatil(descricao, [' e "d"', ['", "c"', '" e "c"']]) == 'Faz X, como "a", "b" e "c".'
    falha(gerar.descricao_portatil, "Faz X.", [["Y", "Z"]])


def test_sobras():
    casos = ["use `B ponto` aqui", "`B`", "${CLAUDE_PLUGIN_ROOT}/x", "rode butler.py fim", "sh python.sh",
             "CLAUDE_SESSION_ID", "$ARGUMENTS", "chame /butler:triagem", "<!-- acesso: x -->",
             "<!-- so-plugin -->", "o hook de sessão"]
    for caso in casos:
        assert len(gerar.sobras(caso)) == 1, (caso, gerar.sobras(caso))
    assert gerar.sobras("Bom dia") == []
    assert gerar.sobras("o B de bola") == []


# -- repositório sintético ------------------------------------------------------------------------------------------

SKILL_X = ("---\nname: x\ndescription: Faz X, também Y. Use para X.\n---\n\n# X\n\nAntes.\n\n"
           "<!-- acesso: ponto -->\nB ponto x\n<!-- /acesso -->\n\nVeja ${CLAUDE_PLUGIN_ROOT}/skills/x/references/r.md "
           "e butler:x.\n")


def repo_sintetico(skill=SKILL_X, config=None, outras=None):
    """`outras`: {"<skill>": "<SKILL.md>"}, skills a mais, cada uma com a própria references/r.md."""
    raiz = tempfile.mkdtemp(prefix="butler-portatil-")
    os.makedirs(os.path.join(raiz, "portatil", "adaptadores"))
    arquivos = [(os.path.join(raiz, "portatil", "skills.json"),
                 json.dumps(config or {"x": {"referencias": ["r"], "tirar_da_descricao": [", também Y"]}})),
                (os.path.join(raiz, "portatil", "adaptadores", "muse.md"),
                 adaptador_texto(ponto="Anote a nota.", duvida="pergunte"))]
    for nome, texto in {"x": skill, **(outras or {})}.items():
        base = os.path.join(raiz, "plugins", "butler", "skills", nome)
        os.makedirs(os.path.join(base, "references"))
        arquivos += [(os.path.join(base, "SKILL.md"), texto),
                     (os.path.join(base, "references", "r.md"), f"# R de {nome}\n\nref <!-- acesso: duvida -->"
                      "`B duvida`<!-- /acesso -->\n")]
    for caminho, texto in arquivos:
        with open(caminho, "w", encoding="utf-8", newline="\n") as arquivo:
            arquivo.write(texto)
    return raiz


def test_gerar_monta_pasta():
    raiz = repo_sintetico()
    try:
        saida = os.path.join(raiz, "saida")
        assert gerar.gerar("muse", saida, raiz) == ["butler-x/SKILL.md", "butler-x/references/r.md"]
        with open(os.path.join(saida, "butler-x", "SKILL.md"), encoding="utf-8", newline="") as arquivo:
            texto = arquivo.read()
        assert texto.startswith('---\nname: butler-x\ndescription: "Faz X. Use para X."\n---\n'), texto
        assert "<!-- Gerado por portatil/gerar.py" in texto
        assert "Anote a nota." in texto and "B ponto" not in texto
        assert "references/r.md" in texto and "butler-x." in texto
        with open(os.path.join(saida, "butler-x", "references", "r.md"), encoding="utf-8") as arquivo:
            assert "ref pergunte" in arquivo.read()
    finally:
        shutil.rmtree(raiz, ignore_errors=True)


def test_gerar_recusa_sobra():
    raiz = repo_sintetico(SKILL_X + "\nB ponto solto, `B ponto`.\n")
    try:
        falha(gerar.gerar, "muse", os.path.join(raiz, "saida"), raiz, trecho="butler-x/SKILL.md")
    finally:
        shutil.rmtree(raiz, ignore_errors=True)


def test_gerar_recusa_referencia_solta():
    raiz = repo_sintetico(SKILL_X + "\nVeja ${CLAUDE_PLUGIN_ROOT}/skills/x/references/outra.md.\n")
    try:
        falha(gerar.gerar, "muse", os.path.join(raiz, "saida"), raiz, trecho="references/outra.md")
        falha(gerar.gerar, "muse", os.path.join(raiz, "saida"), raiz, trecho="butler-x/SKILL.md")
    finally:
        shutil.rmtree(raiz, ignore_errors=True)


def _skill_md(texto):
    with open(os.path.join(texto, "saida", "butler-x", "SKILL.md"), encoding="utf-8", newline="") as arquivo:
        return arquivo.read()


def test_descricao_entre_aspas_duplas():
    skill = SKILL_X.replace("Faz X, também Y.", 'Faz X, também Y: mostra o "plano" em C:\\pasta.')
    raiz = repo_sintetico(skill)
    try:
        gerar.gerar("muse", os.path.join(raiz, "saida"), raiz)
        linha = _skill_md(raiz).split("\n")[2]
        assert linha == 'description: "Faz X: mostra o \\"plano\\" em C:\\\\pasta. Use para X."', linha
    finally:
        shutil.rmtree(raiz, ignore_errors=True)


def test_descricao_vazia_ou_em_bloco_falha():
    for valor in ("", ">", "|", ">-"):
        raiz = repo_sintetico(SKILL_X.replace("description: Faz X, também Y. Use para X.", f"description: {valor}"),
                              config={"x": {"referencias": ["r"]}})
        try:
            falha(gerar.gerar, "muse", os.path.join(raiz, "saida"), raiz, trecho="descrição")
        finally:
            shutil.rmtree(raiz, ignore_errors=True)


def test_gerar_recusa_comando_do_plugin():
    raiz = repo_sintetico(SKILL_X + "\nChame /butler:x sem marcação.\n")
    try:
        falha(gerar.gerar, "muse", os.path.join(raiz, "saida"), raiz, trecho="/butler:")
    finally:
        shutil.rmtree(raiz, ignore_errors=True)


def test_referencia_copiada_com_o_nome_de_uma_propria_falha():
    skill_y = "---\nname: y\ndescription: Faz Y.\n---\n\n# Y\n"
    skill = SKILL_X + "Veja também ${CLAUDE_PLUGIN_ROOT}/skills/y/references/r.md.\n"
    raiz = repo_sintetico(skill, config={"x": {"referencias": ["r"]}, "y": {}}, outras={"y": skill_y})
    try:
        falha(gerar.gerar, "muse", os.path.join(raiz, "saida"), raiz, trecho="references/r.md")
    finally:
        shutil.rmtree(raiz, ignore_errors=True)


def test_ambiente_desconhecido_sai_com_uso():
    raiz = repo_sintetico()
    anterior = os.environ.get("BUTLER_PORTATIL_REPO")
    os.environ["BUTLER_PORTATIL_REPO"] = raiz
    try:
        assert gerar.main(["--ambiente", "lua"]) == 2
    finally:
        if anterior is None:
            os.environ.pop("BUTLER_PORTATIL_REPO", None)
        else:
            os.environ["BUTLER_PORTATIL_REPO"] = anterior
        shutil.rmtree(raiz, ignore_errors=True)


def test_neutra():
    raiz = repo_sintetico()
    anterior = os.environ.get("BUTLER_PORTATIL_REPO")
    os.environ["BUTLER_PORTATIL_REPO"] = raiz
    skill = os.path.join(raiz, "plugins", "butler", "skills", "x", "SKILL.md")
    try:
        def git(*args):
            subprocess.run(["git", "-C", raiz, "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True,
                           capture_output=True)
        base = "---\nname: x\ndescription: d\n---\n\n# X\n\nAntes.\n\nPonto.\n"
        with open(skill, "w", encoding="utf-8", newline="\n") as arquivo:
            arquivo.write(base)
        with open(os.path.join(raiz, "plugins", "butler", "skills", "x", "references", "r.md"), "w",
                  encoding="utf-8", newline="\n") as arquivo:
            arquivo.write("# R\n")
        git("init", "-q")
        git("add", "-A")
        git("commit", "-q", "-m", "base")
        marcado = base.replace("Ponto.\n", "<!-- acesso: ponto -->\nPonto.\n<!-- /acesso -->\n")
        with open(skill, "w", encoding="utf-8", newline="\n") as arquivo:
            arquivo.write(marcado)
        assert gerar.main(["--neutra", "HEAD"]) == 0
        with open(skill, "w", encoding="utf-8", newline="\n") as arquivo:
            arquivo.write(marcado.replace("Antes", "Depois"))
        assert gerar.main(["--neutra", "HEAD"]) == 1
    finally:
        if anterior is None:
            os.environ.pop("BUTLER_PORTATIL_REPO", None)
        else:
            os.environ["BUTLER_PORTATIL_REPO"] = anterior
        shutil.rmtree(raiz, ignore_errors=True)


def test_zip():
    raiz = repo_sintetico()
    destino = tempfile.mkdtemp(prefix="butler-zip-")
    anterior = os.environ.get("BUTLER_PORTATIL_REPO")
    os.environ["BUTLER_PORTATIL_REPO"] = raiz
    try:
        assert gerar.main(["--ambiente", "muse", "--zip", os.path.join(raiz, "dentro")]) == 2
        assert gerar.main(["--ambiente", "muse", "--zip", destino]) == 0
        with zipfile.ZipFile(os.path.join(destino, "muse", "butler-x.zip")) as pacote:
            nomes = pacote.namelist()
        assert nomes and all(n.startswith("butler-x/") for n in nomes), nomes
        assert "butler-x/SKILL.md" in nomes
    finally:
        if anterior is None:
            os.environ.pop("BUTLER_PORTATIL_REPO", None)
        else:
            os.environ["BUTLER_PORTATIL_REPO"] = anterior
        shutil.rmtree(raiz, ignore_errors=True)
        shutil.rmtree(destino, ignore_errors=True)


if __name__ == "__main__":
    rodar_testes(globals())
