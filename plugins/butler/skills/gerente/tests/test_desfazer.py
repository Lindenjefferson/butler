"""Desfazer por pedido (mescla de três vias), voltar uma nota a uma data e renomear com os links."""
import datetime
import time

from apoio import REGRAS, Ambiente, nota, rodar_testes


def _triagem(amb):
    """Um pedido que move uma nota do Inbox, cria outra, apaga uma terceira e mexe no Início."""
    amb.escrever("Inbox/Mover.md", nota("Mover"))
    amb.escrever("Inbox/Apagar.md", nota("Apagar"))
    amb.preparar()
    inicio = amb.inicio("triagem do Inbox")
    token = inicio["token"]
    amb.escrever("Casa/Mover.md", amb.ler("Inbox/Mover.md"))
    amb.apagar("Inbox/Mover.md")
    amb.rodar("ponto", "--token", token, "--rotulo", "triagem: Mover", "Inbox/Mover.md", "Casa/Mover.md")
    amb.escrever("Casa/Criada.md", nota("Criada"))
    amb.apagar("Inbox/Apagar.md")
    amb.escrever("Início.md", amb.ler("Início.md") + "- [[Mover]]\n- [[Criada]]\n")
    amb.rodar("ponto", "--token", token, "--rotulo", "triagem: Criada", "Casa/Criada.md", "Inbox/Apagar.md",
              "Início.md")
    amb.rodar("fim", "--token", token)
    return inicio["pedido"]


def test_desfazer_um_pedido_volta_tudo():
    amb = Ambiente()
    try:
        pedido = _triagem(amb)
        listados = amb.rodar("pedidos")["pedidos"]
        assert listados[0]["pedido"] == pedido and listados[0]["pontos"] == 2
        token = amb.inicio("desfaz")["token"]
        plano = amb.rodar("desfazer", "--token", token, "--pedido", pedido)["plano"]
        acoes = {i["arquivo"]: i["acao"] for i in plano["itens"]}
        assert acoes == {"Inbox/Mover.md": "recriar", "Casa/Mover.md": "apagar", "Casa/Criada.md": "apagar",
                         "Inbox/Apagar.md": "recriar", "Início.md": "restaurar"}, acoes
        assert amb.existe("Casa/Criada.md")
        feito = amb.rodar("desfazer", "--token", token, "--pedido", pedido, "--aplicar")
        assert feito["pulados_por_conflito"] == [] and feito["ponto"]
        assert amb.existe("Inbox/Mover.md") and amb.existe("Inbox/Apagar.md")
        assert not amb.existe("Casa/Mover.md") and not amb.existe("Casa")
        assert "[[Criada]]" not in amb.ler("Início.md")
        assert "[desfaz]" in amb.git("log", "-1", "--format=%s")
    finally:
        amb.fechar()


def test_mudanca_posterior_em_outro_trecho_fica():
    amb = Ambiente()
    try:
        pedido = _triagem(amb)
        amb.escrever("Início.md", "- [[Topo novo]]\n" + amb.ler("Início.md"))
        token = amb.inicio("desfaz")["token"]
        plano = amb.rodar("desfazer", "--token", token, "--pedido", pedido)["plano"]
        inicio = [i for i in plano["itens"] if i["arquivo"] == "Início.md"][0]
        assert inicio["conflito"] is False
        amb.rodar("desfazer", "--token", token, "--pedido", pedido, "--aplicar")
        texto = amb.ler("Início.md")
        assert "[[Topo novo]]" in texto and "[[Criada]]" not in texto
    finally:
        amb.fechar()


def test_mudanca_posterior_no_mesmo_trecho_e_conflito():
    amb = Ambiente()
    try:
        pedido = _triagem(amb)
        amb.escrever("Início.md", amb.ler("Início.md").replace("- [[Criada]]", "- [[Criada]] (revisada)"))
        amb.escrever("Casa/Criada.md", amb.ler("Casa/Criada.md") + "\nmais texto\n")
        token = amb.inicio("desfaz")["token"]
        feito = amb.rodar("desfazer", "--token", token, "--pedido", pedido, "--aplicar")
        assert sorted(feito["pulados_por_conflito"]) == ["Casa/Criada.md", "Início.md"]
        assert "(revisada)" in amb.ler("Início.md") and amb.existe("Casa/Criada.md")
        assert amb.existe("Inbox/Mover.md")
        aceito = amb.rodar("desfazer", "--token", token, "--pedido", pedido, "--aplicar", "--aceitar", "Início.md")
        assert aceito["aplicados"] == ["Início.md"] and "[[Criada]]" not in amb.ler("Início.md")
    finally:
        amb.fechar()


def test_voltar_nota_a_uma_data_lista_as_mudancas_posteriores():
    amb = Ambiente()
    try:
        amb.preparar()
        original = amb.ler("Inventários/Geladeira.md")
        time.sleep(1.1)
        marco = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        time.sleep(1.1)
        token = amb.inicio("altera")["token"]
        amb.escrever("Inventários/Geladeira.md", original.replace("127V", "220V"))
        amb.rodar("ponto", "--token", token, "--rotulo", "voltagem", "Inventários/Geladeira.md")
        plano = amb.rodar("desfazer", "--token", token, "--nota", "Inventários/Geladeira.md", "--ate", marco)["plano"]
        assert len(plano["mudancas_posteriores"]) == 1 and plano["itens"][0]["acao"] == "restaurar"
        amb.rodar("desfazer", "--token", token, "--nota", "Inventários/Geladeira.md", "--ate", marco, "--aplicar",
                  "--aceitar", "Inventários/Geladeira.md")
        assert amb.ler("Inventários/Geladeira.md") == original
        antes_de_tudo = amb.rodar("desfazer", "--token", token, "--nota", "Inventários/Geladeira.md", "--ate",
                                  "2000-01-01", esperado=2)
        assert "não há ponto" in antes_de_tudo["erro"]
    finally:
        amb.fechar()


def test_renomear_atualiza_links_com_apelido_e_secao():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Usa.md", nota("Usa", "Ver [[Geladeira|a geladeira]], [[Geladeira#Voltagem]] e "
                                               "![[Inventários/Geladeira]]", links=("Geladeira",)))
        amb.preparar()
        token = amb.inicio("renomeia")["token"]
        resposta = amb.rodar("renomear", "--token", token, "Inventários/Geladeira.md", "Inventários/Refrigerador.md")
        assert sorted(resposta["links_atualizados"]) == ["Casa/Usa.md", "Início.md"]
        texto = amb.ler("Casa/Usa.md")
        assert "[[Refrigerador|a geladeira]]" in texto and "[[Refrigerador#Voltagem]]" in texto
        assert "![[Refrigerador]]" in texto and "- [[Refrigerador]]" in texto
        assert amb.git("status", "--porcelain").strip() == ""
        assert amb.rodar("renomear", "--token", token, "Casa/Usa.md", "Início.md", esperado=2)
    finally:
        amb.fechar()


def test_renomear_nao_mexe_em_link_dentro_de_codigo():
    amb = Ambiente()
    try:
        corpo = "Sintaxe: `[[Geladeira]]`\n\n```\n[[Geladeira]]\n```\n\nDe verdade: [[Geladeira]]"
        amb.escrever("Casa/Guia.md", nota("Guia", corpo))
        amb.preparar()
        token = amb.inicio("renomeia")["token"]
        amb.rodar("renomear", "--token", token, "Inventários/Geladeira.md", "Inventários/Refrigerador.md")
        texto = amb.ler("Casa/Guia.md")
        assert "Sintaxe: `[[Geladeira]]`" in texto and "```\n[[Geladeira]]\n```" in texto
        assert "De verdade: [[Refrigerador]]" in texto
    finally:
        amb.fechar()


def test_renomear_nao_toma_link_solto_de_nota_homonima():
    amb = Ambiente()
    try:
        amb.escrever("Doces/Bolo.md", nota("Bolo"))
        amb.escrever("Salgados/Bolo.md", nota("Bolo"))
        amb.escrever("Casa/Cardápio.md", nota("Cardápio", "Solto: [[Bolo]]. Com caminho: [[Doces/Bolo]] e [[Salgados/Bolo]]."))
        amb.preparar()
        token = amb.inicio("renomeia")["token"]
        resposta = amb.rodar("renomear", "--token", token, "Doces/Bolo.md", "Doces/Torta.md")
        texto = amb.ler("Casa/Cardápio.md")
        # o solto pode ser de qualquer um dos dois: fica como está e a nota sai na lista para a pessoa conferir
        assert "Solto: [[Bolo]]." in texto and "[[Torta]] e [[Salgados/Bolo]]" in texto
        assert resposta["links_ambiguos"] == ["Casa/Cardápio.md"]
    finally:
        amb.fechar()


def test_renomear_nao_regrava_nota_que_nao_e_utf8():
    amb = Ambiente()
    try:
        latin = "café com [[Geladeira]]\n".encode("latin-1")
        amb.escrever("Casa/Latin.md", latin, binario=True)
        amb.preparar()
        token = amb.inicio("renomeia")["token"]
        resposta = amb.rodar("renomear", "--token", token, "Inventários/Geladeira.md", "Inventários/Refrigerador.md")
        with open(amb.caminho("Casa/Latin.md"), "rb") as arquivo:
            assert arquivo.read() == latin
        assert resposta["links_nao_conferidos"] == ["Casa/Latin.md"]
        assert "Casa/Latin.md" not in resposta["links_atualizados"]
    finally:
        amb.fechar()


def test_renomear_acerta_title_e_h1_iguais_ao_nome_antigo():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Dois pontos.md", nota("Dois: pontos"))  # o title não é o nome: fica
        amb.escrever("Casa/Fogão.md", nota("Fogão", "```\n# Fogão\n```"))
        amb.preparar()
        token = amb.inicio("renomeia")["token"]
        resposta = amb.rodar("renomear", "--token", token, "Casa/Fogão.md", "Casa/Cooktop #1.md")
        texto = amb.ler("Casa/Cooktop #1.md")
        assert resposta["titulo_atualizado"] is True
        assert 'title: "Cooktop #1"\n' in texto and "\n# Cooktop #1\n" in texto
        assert "```\n# Fogão\n```" in texto  # dentro de código fica
        assert amb.git("status", "--porcelain").strip() == ""  # tudo no ponto do renomear
        resposta = amb.rodar("renomear", "--token", token, "Casa/Dois pontos.md", "Casa/Pontos.md")
        assert resposta["titulo_atualizado"] is False and "title: Dois: pontos\n" in amb.ler("Casa/Pontos.md")
        resposta = amb.rodar("renomear", "--token", token, "Casa/Pontos.md", "Inbox/Pontos.md")  # só mudou de pasta
        assert resposta["titulo_atualizado"] is False
    finally:
        amb.fechar()


def test_renomear_pasta_leva_as_notas_e_os_links_com_caminho():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Cozinha/Fogão.md", nota("Fogão"))
        amb.escrever("Casa/Cita.md", nota("Cita", "[[Casa/Cozinha/Fogão|o fogão]] e [[Fogão]]"))
        amb.preparar()
        inicio = amb.inicio("reforma")
        amb.rodar("renomear", "--token", inicio["token"], "Casa", "Inventários", esperado=2)  # já existe
        amb.rodar("renomear", "--token", inicio["token"], "Casa", "Casa/Sub", esperado=2)  # dentro dela mesma
        resposta = amb.rodar("renomear", "--token", inicio["token"], "Casa", "Lar")
        assert {"de": "Casa/Cozinha/Fogão.md", "para": "Lar/Cozinha/Fogão.md"} in resposta["movidos"]
        assert resposta["links_atualizados"] == ["Lar/Cita.md"]
        assert "[[Lar/Cozinha/Fogão|o fogão]] e [[Fogão]]" in amb.ler("Lar/Cita.md")
        assert not amb.existe("Casa") and amb.git("status", "--porcelain").strip() == ""
        amb.rodar("fim", "--token", inicio["token"])
        token = amb.inicio("desfaz")["token"]
        amb.rodar("desfazer", "--token", token, "--pedido", inicio["pedido"], "--aplicar")
        assert amb.existe("Casa/Cozinha/Fogão.md") and not amb.existe("Lar/Cita.md")
    finally:
        amb.fechar()


def test_desfazer_pula_nota_de_outro_dono():
    amb = Ambiente()
    try:
        amb.escrever("Sistema/Regras do Butler.md", REGRAS + "\n## Notas de outro dono\n\n- `Listas/*.md` — cópia do site\n"
                     "- propriedade: `quadro` — cópia do site\n")
        amb.escrever("Notas/A.md", nota("A", "antes"))
        amb.escrever("Listas/L.md", nota("L", "antes"))
        amb.escrever("Marcadas/M.md", nota("M", extra="quadro: x\n"))
        amb.preparar()
        inicio = amb.inicio("pedido")
        amb.escrever("Notas/A.md", nota("A", "depois"))
        amb.escrever("Listas/L.md", nota("L", "depois"))
        amb.rodar("ponto", "--token", inicio["token"], "--rotulo", "muda", "Notas/A.md", "Listas/L.md")
        amb.rodar("apagar", "--token", inicio["token"], "--rotulo", "tira", "--fora-do-inbox", "Marcadas/M.md")
        amb.rodar("fim", "--token", inicio["token"])
        token = amb.inicio("desfaz")["token"]
        plano = amb.rodar("desfazer", "--token", token, "--pedido", inicio["pedido"])["plano"]
        copia = [i for i in plano["itens"] if i["arquivo"] == "Listas/L.md"][0]
        assert copia["acao"] == "pular" and copia["de_outro_dono"] == "cópia do site", copia
        feito = amb.rodar("desfazer", "--token", token, "--pedido", inicio["pedido"], "--aplicar", "--aceitar",
                          "Listas/L.md", "Marcadas/M.md")
        assert "antes" in amb.ler("Notas/A.md") and "depois" in amb.ler("Listas/L.md")
        assert not amb.existe("Marcadas/M.md")
        assert sorted(feito["pulados_de_outro_dono"]) == ["Listas/L.md", "Marcadas/M.md"], feito
        assert feito["aplicados"] == ["Notas/A.md"]
    finally:
        amb.fechar()


def test_desfazer_renomeacao_nao_perde_nota_quando_o_nome_antigo_e_de_outro_dono():
    regra = REGRAS + "\n## Notas de outro dono\n\n- propriedade: `quadro` — cópia do site\n"
    for arquivada in (False, True):
        amb = Ambiente()
        try:
            amb.escrever("Sistema/Regras do Butler.md", regra)
            amb.escrever("Notas/A.md", nota("A", "texto da pessoa"))
            amb.preparar()
            inicio = amb.inicio("renomeia")
            amb.rodar("renomear", "--token", inicio["token"], "Notas/A.md", "Textos/A.md")
            amb.rodar("fim", "--token", inicio["token"])
            if arquivada:  # a regra passa a cobrir o nome antigo, que ninguém ocupou
                amb.escrever("Sistema/Regras do Butler.md", regra + "- `Notas/*.md` — cópia do site\n")
            else:
                amb.escrever("Notas/A.md", nota("A", "cópia", extra="quadro: x\n"))
            token = amb.inicio("desfaz")["token"]
            feito = amb.rodar("desfazer", "--token", token, "--pedido", inicio["pedido"], "--aplicar")
            assert "texto da pessoa" in amb.ler("Textos/A.md"), feito
            assert feito["pulados_por_conflito"] == ["Textos/A.md"], feito
            item = [i for i in feito["plano"]["itens"] if i["arquivo"] == "Textos/A.md"][0]
            assert item["sem_volta_de"] == ["Notas/A.md"], item
        finally:
            amb.fechar()


if __name__ == "__main__":
    rodar_testes(globals())
