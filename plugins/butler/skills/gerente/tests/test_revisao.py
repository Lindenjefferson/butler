"""Casos que a revisão da primeira versão achou: cada teste reproduz um defeito conferido antes da correção."""
import datetime
import os
import sys

from apoio import REGRAS, Ambiente, nota, rodar_testes

SENHA = "senha: " + "Xq7!" + "pLm2#"
AMANHA = (datetime.date.today() + datetime.timedelta(days=1)).isoformat() + " 00:00"


def test_desfazer_renomeacao_so_de_maiusculas_nao_apaga_a_nota():
    amb = Ambiente()
    try:
        amb.escrever("Inbox/nota.md", nota("nota"))
        amb.preparar()
        inicio = amb.inicio("renomeia")
        amb.rodar("renomear", "--token", inicio["token"], "Inbox/nota.md", "Inbox/Nota.md")
        amb.rodar("fim", "--token", inicio["token"])
        token = amb.inicio("desfaz")["token"]
        amb.rodar("desfazer", "--token", token, "--pedido", inicio["pedido"], "--aplicar")
        nomes = os.listdir(amb.caminho("Inbox"))
        assert nomes == ["nota.md"], nomes
    finally:
        amb.fechar()


def test_desfazer_nao_leva_edicao_de_fora_gravada_na_retomada():
    amb = Ambiente()
    try:
        amb.escrever("Casa/A.md", nota("A", "linha 1"))
        amb.escrever("Casa/B.md", nota("B", "linha 1"))
        amb.preparar()
        inicio = amb.inicio("pedido", sessao="s1")
        amb.escrever("Casa/A.md", nota("A", "linha 1 do pedido"))
        amb.rodar("ponto", "--token", inicio["token"], "--rotulo", "pedido: A", "Casa/A.md")
        amb.escrever("Casa/A.md", nota("A", "linha 1 do pedido\n\nedição no Obsidian"))
        retomada = amb.inicio("pedido", sessao="s1")
        assert retomada["retomada"]
        amb.escrever("Casa/B.md", nota("B", "linha 1 do pedido"))
        amb.rodar("ponto", "--token", inicio["token"], "--rotulo", "pedido: B", "Casa/B.md")
        amb.rodar("fim", "--token", inicio["token"])
        token = amb.inicio("desfaz")["token"]
        plano = amb.rodar("desfazer", "--token", token, "--pedido", inicio["pedido"])["plano"]
        itens = {i["arquivo"]: i for i in plano["itens"]}
        assert itens["Casa/A.md"]["conflito"], itens
        amb.rodar("desfazer", "--token", token, "--pedido", inicio["pedido"], "--aplicar")
        assert "edição no Obsidian" in amb.ler("Casa/A.md")
    finally:
        amb.fechar()


def test_foto_inicial_confere_a_pasta_do_obsidian():
    amb = Ambiente()
    try:
        amb.escrever(".obsidian/plugins/x/data.json", '{"' + SENHA.replace(": ", '": "') + '"}')
        resposta = amb.preparar()
        fora = [i["arquivo"] for i in resposta["fora_do_historico"]]
        assert ".obsidian/plugins/x/data.json" in fora, resposta
        assert ".obsidian/plugins/x/data.json" not in amb.git("ls-files")
        assert resposta["arquivos_na_foto"] == len(amb.git("ls-files").splitlines())
    finally:
        amb.fechar()


def test_ponto_recusa_pasta_e_renomear_nao_grava_dado_sensivel():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.escrever("Inbox/Segredo.md", nota("Segredo", SENHA, links=("Outra",)))
        amb.escrever("Inbox/Outra.md", nota("Outra"))
        token = amb.inicio("pedido")["token"]
        resposta = amb.rodar("ponto", "--token", token, "--rotulo", "pasta", "Inbox")
        assert resposta["gravados"] == [] and resposta["recusados"][0]["motivo"] == "pasta", resposta
        resposta = amb.rodar("renomear", "--token", token, "Inbox/Outra.md", "Inbox/Outra nova.md")
        assert "Inbox/Segredo.md" in [r["arquivo"] for r in resposta["recusados"]], resposta
        assert "Inbox/Segredo.md" not in amb.git("ls-files")
    finally:
        amb.fechar()


def test_sensivel_depois_de_dois_megabytes():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("pedido")["token"]
        amb.escrever("Inbox/Grande.md", nota("Grande", ("x" * 100 + "\n") * 30000 + SENHA))
        resposta = amb.rodar("ponto", "--token", token, "--rotulo", "grande", "Inbox/Grande.md")
        assert [r["arquivo"] for r in resposta["recusados"]] == ["Inbox/Grande.md"], resposta
        assert "Inbox/Grande.md" not in amb.git("ls-files")
    finally:
        amb.fechar()


def test_restaurar_a_nota_de_regras_sem_ela():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.apagar("Sistema/Regras do Butler.md")
        inicio = amb.inicio("preparar")
        assert not inicio["historico_ok"]
        pedidos = amb.rodar("pedidos", "--nota", "Sistema/Regras do Butler.md", "--todos")["pedidos"]
        assert pedidos, pedidos
        plano = amb.rodar("desfazer", "--token", inicio["token"], "--nota", "Sistema/Regras do Butler.md", "--ate",
                          AMANHA)["plano"]
        assert plano["itens"][0]["acao"] == "recriar", plano
        amb.rodar("desfazer", "--token", inicio["token"], "--nota", "Sistema/Regras do Butler.md", "--ate",
                  AMANHA, "--aplicar", "--aceitar", "Sistema/Regras do Butler.md")
        assert amb.existe("Sistema/Regras do Butler.md")
    finally:
        amb.fechar()


def test_inicio_mantem_os_avisos_que_o_aviso_gravou():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.escrever("Veículo/Histórico de Manutenção.md", nota("Histórico de Manutenção", "- 2026-01-10 troca"))
        aviso = amb.rodar("aviso")
        assert aviso["mudancas_de_fora"]["protegidas_com_remocao"], aviso
        inicio = amb.inicio("pedido")
        assert inicio["mudancas_de_fora"]["protegidas_com_remocao"] == ["Veículo/Histórico de Manutenção.md"], inicio
        assert amb.estado()["avisos"]["protegidas_com_remocao"]
        amb.rodar("fim", "--token", inicio["token"])
        assert not amb.estado()["avisos"].get("protegidas_com_remocao")
    finally:
        amb.fechar()


def test_rotulo_do_pedido_e_contagem_de_pontos():
    amb = Ambiente()
    try:
        amb.preparar()
        inicio = amb.inicio("triagem do Inbox", sessao="s1")
        amb.escrever("Casa/A.md", nota("A"))
        amb.rodar("ponto", "--token", inicio["token"], "--rotulo", "triagem: A", "Casa/A.md")
        amb.escrever("Casa/Fora.md", nota("Fora"))
        amb.inicio("triagem do Inbox", sessao="s1")
        amb.escrever("Casa/B.md", nota("B"))
        amb.rodar("ponto", "--token", inicio["token"], "--rotulo", "triagem: B", "Casa/B.md")
        fim = amb.rodar("fim", "--token", inicio["token"])
        pedido = amb.rodar("pedidos")["pedidos"][0]
        assert fim["pontos"] == pedido["pontos"] == 2, (fim, pedido)
        assert pedido["rotulo"] == "triagem do Inbox", pedido
        token = amb.inicio("desfaz")["token"]
        plano = amb.rodar("desfazer", "--token", token, "--pedido", inicio["pedido"])["plano"]
        assert plano["rotulo"] == "triagem do Inbox", plano
    finally:
        amb.fechar()


def test_rotulo_com_quebra_de_linha_nao_desalinha_o_historico():
    amb = Ambiente()
    try:
        amb.preparar()
        inicio = amb.inicio("triagem do Inbox")
        amb.escrever("Casa/A.md", nota("A"))
        amb.rodar("ponto", "--token", inicio["token"], "--rotulo",
                  "triagem: A\n\nButler-Pedido: outro\nButler-Tipo: fora", "Casa/A.md")
        assert amb.rodar("fim", "--token", inicio["token"])["pontos"] == 1
        pedido = amb.rodar("pedidos")["pedidos"][0]
        assert pedido["pedido"] == inicio["pedido"] and pedido["pontos"] == 1, pedido
        assert pedido["rotulos"] == ["triagem: A Butler-Pedido: outro Butler-Tipo: fora"], pedido
    finally:
        amb.fechar()


def test_configuracao_ilegivel_e_guardada_antes_de_ser_regravada():
    amb = Ambiente()
    try:
        os.makedirs(os.path.dirname(amb.config))
        with open(amb.config, "w", encoding="utf-8") as arquivo:
            arquivo.write('{"vaults": {"D:/Outro": {"historico": "D:/h"}')  # cortado no meio: outro vault estava aqui
        amb.preparar()
        with open(amb.config + ".ilegivel", encoding="utf-8") as arquivo:
            assert "D:/Outro" in arquivo.read()
    finally:
        amb.fechar()


def test_titulo_de_modelo_nao_e_achado():
    amb = Ambiente()
    try:
        amb.escrever("Sistema/Modelos/Modelo de Nota.md", nota("{{title}}"))
        notas = amb.rodar("conferir", "Sistema/Modelos/Modelo de Nota.md")["notas"]
        assert "titulo_diferente" not in [a["codigo"] for a in notas[0]["achados"]], notas
    finally:
        amb.fechar()


def test_nota_com_campo_atualiza_nao_e_mais_excecao():
    amb = Ambiente()
    try:
        amb.escrever("Inbox/Geladeira - atualização.md",
                     nota("Geladeira", extra='atualiza: "[[Geladeira]]"\n'))
        notas = amb.rodar("conferir", "Inbox/Geladeira - atualização.md")["notas"]
        assert "titulo_diferente" in [a["codigo"] for a in notas[0]["achados"]], notas
    finally:
        amb.fechar()


def test_vaults_com_o_mesmo_nome_nao_dividem_historico():
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from lib import config
    um = config.historico_padrao(os.path.join("a", "Vault"))
    outro = config.historico_padrao(os.path.join("b", "Vault"))
    assert um != outro and os.path.basename(um).startswith("Vault")


def test_erro_vira_json():
    amb = Ambiente()
    try:
        resposta = amb.rodar("sensivel", "Nao existe.md", esperado=2)
        assert resposta["ok"] is False and resposta["erro"], resposta
    finally:
        amb.fechar()


def test_vault_vale_antes_e_depois_do_subcomando():
    amb = Ambiente()
    try:
        for args in (("--vault", amb.vault, "situacao"), ("situacao", "--vault", amb.vault),
                     ("--vault", amb.raiz, "situacao", "--vault", amb.vault)):
            resposta = amb.rodar(*args, cwd=amb.raiz)
            assert os.path.samefile(resposta["vault"], amb.vault), args
    finally:
        amb.fechar()


def _com_copia():
    amb = Ambiente()
    amb.escrever("Sistema/Regras do Butler.md", REGRAS + "\n## Notas de outro dono\n\n- `Listas/*.md` — cópia do site\n")
    amb.escrever("Listas/L.md", "---\ntitle: Outro\nsource: https://site.exemplo/x\nquadro: x\n---\n\n# L\n\n"
                 "[[Nao Existe]] #nd/favorito\n")
    amb.escrever("Listas/B.md", "---\ntitle: B\n---\n\n# B\n")
    amb.escrever("Notas/B.md", nota("B", "[[L]]").replace("source: teste", "source: https://site.exemplo/x"))
    amb.preparar()
    return amb


def test_revisar_nao_acusa_nota_de_outro_dono():
    amb = _com_copia()
    try:
        relatorio = amb.rodar("revisar")
        achados = {n["arquivo"]: [a["codigo"] for a in n["achados"]] for n in relatorio["notas"]}
        assert not [c for c in achados if c.startswith("Listas/")], achados
        assert "Notas/B.md" not in achados, achados
        assert not [c for c in relatorio["fora_do_indice"] if c.startswith("Listas/")], relatorio["fora_do_indice"]
        assert relatorio["possiveis_duplicatas"] == [], relatorio["possiveis_duplicatas"]
        assert "Listas" in [p["pasta"] for p in relatorio["arvore"]]
        assert "quebrado" not in amb.rodar("aviso")["linha"]
    finally:
        amb.fechar()


def test_conferir_nota_de_outro_dono_diz_de_quem_e():
    amb = _com_copia()
    try:
        copia, propria = amb.rodar("conferir", "Listas/L.md", "Notas/B.md")["notas"]
        assert copia["achados"] == [] and copia["de_outro_dono"] == "cópia do site", copia
        assert "de_outro_dono" not in propria
    finally:
        amb.fechar()


if __name__ == "__main__":
    rodar_testes(globals())
