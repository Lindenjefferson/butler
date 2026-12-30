"""Notas de outro dono e destinos pelo MCP: o que a nota de regras declara e o que os subcomandos respeitam."""
import os

from apoio import REGRAS, Ambiente, nota, rodar_testes

from lib import regras as regras_mod

OUTRO_DONO = """## Notas de outro dono

- `<pasta>/*.md` — <molde>
- `Listas/*.md` — cópia do site; mude pelo MCP
- propriedade: `quadro` — cópia do site
- propriedade: `<campo>` — <molde>

"""


def _regras(secao=""):
    return regras_mod.Regras(REGRAS + "\n" + secao)


def _ambiente(secao=OUTRO_DONO):
    amb = Ambiente()
    amb.escrever("Sistema/Regras do Butler.md", REGRAS.replace("## Caminhos", secao + "## Caminhos"))
    return amb


def test_outro_dono_por_glob():
    amb = _ambiente()
    try:
        regras = regras_mod.ler(amb.vault)
        assert regras_mod.de_outro_dono(amb.vault, "Listas/Passeios.md", regras) == "cópia do site; mude pelo MCP"
        assert regras_mod.de_outro_dono(amb.vault, "Listas/Sub/X.md", regras) is None
        assert regras_mod.de_outro_dono(amb.vault, "Notas/X.md", regras) is None
        assert regras_mod.de_outro_dono(amb.vault, "Listas/Passeios.md", None) is None
    finally:
        amb.fechar()


def test_outro_dono_por_propriedade():
    amb = _ambiente()
    try:
        amb.escrever("Viagens/Lista.md", nota("Lista", extra="quadro: viagens\n"))
        amb.escrever("Viagens/Vazia.md", nota("Vazia", extra="quadro:\n"))
        amb.escrever("Viagens/Comum.md", nota("Comum"))
        regras = regras_mod.ler(amb.vault)
        assert regras_mod.de_outro_dono(amb.vault, "Viagens/Lista.md", regras) == "cópia do site"
        assert regras_mod.de_outro_dono(amb.vault, "Viagens/Vazia.md", regras) is None
        assert regras_mod.de_outro_dono(amb.vault, "Viagens/Comum.md", regras) is None
    finally:
        amb.fechar()


def test_propriedade_vale_no_disco_e_no_texto_novo():
    amb = _ambiente()
    try:
        amb.escrever("Viagens/Lista.md", nota("Lista", extra="quadro: viagens\n"))
        regras = regras_mod.ler(amb.vault)
        com, sem = nota("Nova", extra="quadro: x\n"), nota("Lista")
        assert regras_mod.de_outro_dono(amb.vault, "Viagens/Nova.md", regras, com) == "cópia do site"
        assert regras_mod.de_outro_dono(amb.vault, "Viagens/Lista.md", regras, sem) == "cópia do site"
    finally:
        amb.fechar()


def test_destino_mcp():
    ler = regras_mod.destino_mcp
    assert ler("mcp site › lazer › Restaurantes") == {"servidor": "site", "quadro": "lazer", "secao": "Restaurantes"}
    assert ler("mcp site > receitas") == {"servidor": "site", "quadro": "receitas", "secao": None}
    assert ler("mcp site›receitas") == {"servidor": "site", "quadro": "receitas", "secao": None}
    for valor in ("Listas/X.md", "mcp <servidor> › <quadro>", "mcp site", "mcp site › ", "mcp a › b › c › d"):
        assert ler(valor) is None, valor


def test_estagio_mcp():
    regras = _regras("## Estágio pelo MCP\n\n- ideia: `mcp site › ideias` — o quadro\n- <type>: `mcp <servidor> › <quadro>`\n")
    assert regras.estagio_mcp == {"ideia": {"servidor": "site", "quadro": "ideias", "secao": None}}


def test_pessoa_mcp():
    regras = _regras("## Pessoa no MCP\n\n- `casal` → `casal`\n- `alexsilva` -> `alex`\n- `alexsilva` → `outro`\n"
                     "- `<valor da nota>` → `<de_quem>`\n")
    assert regras.pessoa_mcp == {"casal": "casal", "alexsilva": "alex"}


def test_nota_de_regras_antiga_continua_legivel():
    lidas = _regras().como_dict()
    assert (lidas["outro_dono"], lidas["outro_dono_propriedades"]) == ([], [])
    assert (lidas["fichar_mcp"], lidas["estagio_mcp"], lidas["pessoa_mcp"]) == ({}, {}, {})


def test_situacao_traz_as_notas_de_outro_dono():
    amb = _ambiente()
    try:
        amb.preparar()
        regras = amb.rodar("situacao")["regras"]
        assert regras["outro_dono"] == [{"glob": "Listas/*.md", "explicacao": "cópia do site; mude pelo MCP"}]
        assert regras["outro_dono_propriedades"] == [{"propriedade": "quadro", "explicacao": "cópia do site"}]
    finally:
        amb.fechar()


def _com_pedido():
    """Vault preparado, com uma cópia em Listas/ e um pedido aberto. Devolve (amb, token)."""
    amb = _ambiente()
    amb.escrever("Listas/L.md", nota("L", "- [[A]]"))
    amb.escrever("Marcadas/M.md", nota("M", "- [[A]] e [[Notas/A]]", extra="quadro: x\n"))
    amb.escrever("Notas/A.md", nota("A"))
    amb.escrever("Notas/B.md", nota("B", "- [[A]] e [[Notas/A]]"))
    amb.preparar()
    return amb, amb.inicio("pedido", sessao="s")["token"]


def test_voltar_nota_de_outro_dono_e_recusado():
    amb, token = _com_pedido()
    try:
        for alvo in ("Listas/L.md", "Marcadas/M.md"):
            resposta = amb.rodar("desfazer", "--token", token, "--nota", alvo, "--ate", "2099-01-01", esperado=2)
            assert "de outro dono" in resposta["erro"], resposta
        amb.apagar("Marcadas/M.md")
        resposta = amb.rodar("desfazer", "--token", token, "--nota", "Marcadas/M.md", "--ate", "2099-01-01",
                             esperado=2)
        assert "de outro dono" in resposta["erro"], "a propriedade da nota apagada vem do histórico"
    finally:
        amb.fechar()


def test_renomear_nota_de_outro_dono_e_recusado():
    amb, token = _com_pedido()
    try:
        for de, para in (("Listas/L.md", "Notas/L.md"), ("Notas/A.md", "Listas/A.md"), ("Marcadas/M.md", "Notas/M.md"),
                         ("Listas", "Outras"), ("Marcadas", "Outras")):
            resposta = amb.rodar("renomear", "--token", token, de, para, esperado=2)
            assert "de outro dono" in resposta["erro"], (de, resposta)
            assert amb.existe(de) and not amb.existe(para), (de, para)
        os.remove(amb.caminho("Listas/L.md"))
        os.rmdir(amb.caminho("Listas"))
        resposta = amb.rodar("renomear", "--token", token, "Notas", "Listas", esperado=2)
        assert "de outro dono" in resposta["erro"] and amb.existe("Notas/A.md"), resposta
    finally:
        amb.fechar()


def test_renomear_nao_reescreve_link_dentro_de_nota_de_outro_dono():
    amb, token = _com_pedido()
    try:
        antes = amb.ler("Listas/L.md"), amb.ler("Marcadas/M.md")
        resposta = amb.rodar("renomear", "--token", token, "Notas/A.md", "Notas/C.md")
        assert "[[C]]" in amb.ler("Notas/B.md") and resposta["links_atualizados"] == ["Notas/B.md"]
        assert (amb.ler("Listas/L.md"), amb.ler("Marcadas/M.md")) == antes
        assert sorted(resposta["links_em_notas_de_outro_dono"]) == ["Listas/L.md", "Marcadas/M.md"]
    finally:
        amb.fechar()


def test_renomear_pasta_nao_reescreve_link_dentro_de_nota_de_outro_dono():
    amb, token = _com_pedido()
    try:
        antes = amb.ler("Marcadas/M.md")
        resposta = amb.rodar("renomear", "--token", token, "Notas", "Textos")
        assert "[[Textos/A]]" in amb.ler("Textos/B.md") and amb.ler("Marcadas/M.md") == antes
        assert resposta["links_em_notas_de_outro_dono"] == ["Marcadas/M.md"]
    finally:
        amb.fechar()


def test_apagar_nota_de_outro_dono_avisa():
    amb, token = _com_pedido()
    try:
        resposta = amb.rodar("apagar", "--token", token, "--rotulo", "órfãs", "--fora-do-inbox", "Listas/L.md",
                             "Marcadas/M.md", "Notas/B.md")
        assert resposta["ok"] and resposta["de_outro_dono"] == ["Listas/L.md", "Marcadas/M.md"], resposta
    finally:
        amb.fechar()


def test_propriedade_achada_em_frontmatter_fora_do_comum():
    regras = _regras(OUTRO_DONO)
    for meio in ("última revisão: x\nquadro: lazer", "criado por: x\nquadro: lazer", "quadro:\n  - lazer",
                 "quadro:\n- lazer", '"quadro": lazer', "Quadro: lazer"):
        assert regras.dono("Notas/X.md", f"---\ntitle: X\n{meio}\n---\n\n# X\n") == "cópia do site", meio
    for meio in ('quadro: ""', "quadro:\ntags: [a]", "meta:\n  quadro: x", "quadros: x"):
        assert regras.dono("Notas/X.md", f"---\ntitle: X\n{meio}\n---\n\nquadro: x\n") is None, meio


def test_conferir_acusa_dado_sensivel_em_nota_de_outro_dono():
    amb = _ambiente()
    try:
        amb.escrever("Inbox/N.md", nota("N", "senha: Xk29!pqLm7", links=("Sumida",), extra="quadro: x\n"))
        amb.preparar()
        conferida = amb.rodar("conferir", "Inbox/N.md")["notas"][0]
        assert conferida["de_outro_dono"] == "cópia do site", conferida
        assert [a["codigo"] for a in conferida["achados"]] == ["dado_sensivel"], conferida
    finally:
        amb.fechar()


def test_sem_propriedade_declarada_o_historico_nao_e_lido_para_cada_apagada():
    from lib import historico, operacoes
    amb = _ambiente("")
    try:
        amb.escrever("Notas/A.md", nota("A"))
        amb.preparar()
        amb.apagar("Notas/A.md")
        hist = historico.Historico(amb.vault, amb.historico)
        lidos, original = [], hist.conteudo
        hist.conteudo = lambda *a: lidos.append(a) or original(*a)
        operacoes.registrar_fora(hist, regras_mod.ler(amb.vault), "x", "p1")
        assert lidos == [], lidos
    finally:
        amb.fechar()


if __name__ == "__main__":
    rodar_testes(globals())
