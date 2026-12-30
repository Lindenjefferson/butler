"""O fim confere o que ficou sem ponto, e as dúvidas de um Lote sobrevivem à compactação."""
import datetime
import json
import os
import shlex

from apoio import REGRAS, Ambiente, nota, rodar_testes


def test_fim_recusa_arquivo_mudado_sem_ponto():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("triagem", sessao="s")["token"]
        amb.escrever("Casa/Nova.md", nota("Nova"))
        amb.rodar("ponto", "--token", token, "--rotulo", "triagem: Nova", "Casa/Nova.md")
        amb.escrever("Início.md", amb.ler("Início.md") + "- [[Nova]]\n")  # o índice esquecido
        resposta = amb.rodar("fim", "--token", token, esperado=6)
        assert resposta["sem_ponto"] == [{"estado": "alterado", "arquivo": "Início.md"}]
        assert os.path.exists(os.path.join(amb.historico, "trava.json"))  # a trava continua com o pedido
        amb.rodar("ponto", "--token", token, "--rotulo", "triagem: índice", "Início.md")
        assert amb.rodar("fim", "--token", token)["ok"]
    finally:
        amb.fechar()


def test_fim_com_sem_ponto_ok_solta_mesmo_assim():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("triagem", sessao="s")["token"]
        amb.escrever("Casa/Do usuário.md", nota("Do usuário"))  # o usuário escreveu no Obsidian no meio
        resposta = amb.rodar("fim", "--token", token, "--sem-ponto-ok")
        assert resposta["ok"] and resposta["sem_ponto"][0]["arquivo"] == "Casa/Do usuário.md"
        assert amb.inicio("outro", sessao="t")["retomada"] is False
    finally:
        amb.fechar()


def test_fim_ignora_a_pasta_do_obsidian():
    amb = Ambiente()
    try:
        amb.escrever(".obsidian/app.json", "{}")
        amb.preparar()
        token = amb.inicio("triagem", sessao="s")["token"]
        amb.escrever(".obsidian/app.json", '{"x": 1}')
        assert amb.rodar("fim", "--token", token)["ok"]
    finally:
        amb.fechar()


def test_fim_sem_historico_nao_confere():
    amb = Ambiente()
    try:
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        assert amb.rodar("fim", "--token", token)["ok"]
    finally:
        amb.fechar()


def test_duvida_gravada_volta_na_retomada_e_no_fim():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("triagem", sessao="s")["token"]
        amb.rodar("duvida", "--token", token, "--pergunta", "De quem é a nota X?", "--proposta", "compartilhada",
                  "--nota", "Inbox/X.md")
        amb.rodar("duvida", "--token", token, "--pergunta", "De quem é a nota X?", "--proposta", "compartilhada",
                  "--nota", "Inbox/X.md")  # repetida não duplica
        retomada = amb.inicio("triagem", sessao="s")
        assert retomada["retomada"]
        assert retomada["duvidas"] == [{"pergunta": "De quem é a nota X?", "proposta": "compartilhada",
                                        "nota": "Inbox/X.md", "desde": datetime.date.today().isoformat()}]
        resumo = json.dumps({"perguntas": [{"pergunta": "Descarto Y?", "proposta": "sim", "nota": "Inbox/Y.md"}]})
        fim = amb.rodar("fim", "--token", token, "--resumo", "-", entrada=resumo.encode("utf-8"))
        assert fim["ok"]
        perguntas = amb.estado()["perguntas"]
        assert [p["pergunta"] for p in perguntas] == ["De quem é a nota X?", "Descarto Y?"]
    finally:
        amb.fechar()


def test_pergunta_pendente_sobrevive_ao_fim_do_pedido_seguinte():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.escrever("Inbox/X.md", nota("X"))
        token = amb.inicio("triagem", sessao="s")["token"]
        amb.rodar("duvida", "--token", token, "--pergunta", "De quem é a nota X?", "--proposta", "compartilhada",
                  "--nota", "Inbox/X.md")
        amb.rodar("fim", "--token", token)
        assert [p["nota"] for p in amb.estado()["perguntas"]] == ["Inbox/X.md"]
        # um pedido seguinte, sem nenhuma dúvida própria, não apaga a pergunta ainda sem resposta
        outro = amb.inicio("outro pedido", sessao="s")["token"]
        amb.rodar("fim", "--token", outro)
        assert [p["nota"] for p in amb.estado()["perguntas"]] == ["Inbox/X.md"]
        # a nota deixa de existir (foi fichada, fundida ou apagada): a pergunta sobre ela sai da lista
        amb.apagar("Inbox/X.md")
        terceiro = amb.inicio("mais um pedido", sessao="s")["token"]
        amb.rodar("fim", "--token", terceiro)
        assert amb.estado()["perguntas"] == []
    finally:
        amb.fechar()


def test_pergunta_respondida_sai_pelo_resumo_do_fim():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("programas", sessao="s")["token"]
        for pergunta, extra in (("Em que seção entra o X?", ["--nota", "Inventários/Geladeira.md"]),
                                ("Qual o tamanho do lote?", []), ("Arquivo o projeto Y?", [])):
            amb.rodar("duvida", "--token", token, "--pergunta", pergunta, *extra)
        amb.rodar("fim", "--token", token)
        assert len(amb.rodar("situacao")["perguntas"]) == 3  # quem chega depois vê o que espera resposta
        # a nota citada continua no lugar: a pergunta só sai porque o pedido das respostas diz que foi respondida
        respostas = amb.inicio("programas: respostas", sessao="s")["token"]
        resumo = {"respondidas": [{"pergunta": "em que secao entra o X", "nota": "Inventários/Geladeira.md"},
                                  {"pergunta": "Qual o tamanho do lote?"}]}
        amb.rodar("fim", "--token", respostas, "--resumo", "-", entrada=json.dumps(resumo).encode("utf-8"))
        assert [p["pergunta"] for p in amb.estado()["perguntas"]] == ["Arquivo o projeto Y?"]
    finally:
        amb.fechar()


def test_pergunta_solta_de_estado_antigo_vira_objeto_e_sai_quando_respondida():
    amb = Ambiente()
    try:
        amb.preparar()
        caminho = os.path.join(amb.historico, "estado.json")
        antigo = amb.estado()
        solta = "4 códigos pendentes estão corrompidos. Preciso do link original de novo?"
        antigo["perguntas"] = [solta, {"pergunta": "Arquivo o projeto Y?", "desde": "2026-11-30"}, 7, None]
        with open(caminho, "w", encoding="utf-8") as arquivo:
            json.dump(antigo, arquivo)
        assert [p["pergunta"] for p in amb.rodar("situacao")["perguntas"]] == [solta, "Arquivo o projeto Y?"]
        token = amb.inicio("respostas", sessao="s")["token"]
        resumo = json.dumps({"respondidas": [{"pergunta": solta}]})
        amb.rodar("fim", "--token", token, "--resumo", "-", entrada=resumo.encode("utf-8"))
        assert [p["pergunta"] for p in amb.estado()["perguntas"]] == ["Arquivo o projeto Y?"]
    finally:
        amb.fechar()


def test_resumo_com_pergunta_e_resposta_soltas():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("garimpo", sessao="s")["token"]
        resumo = json.dumps({"perguntas": ["Reprocesso o link A?", "", 3]})
        amb.rodar("fim", "--token", token, "--resumo", "-", entrada=resumo.encode("utf-8"))
        perguntas = amb.estado()["perguntas"]
        assert [p["pergunta"] for p in perguntas] == ["Reprocesso o link A?"] and perguntas[0]["desde"]
        outro = amb.inicio("garimpo: respostas", sessao="s")["token"]
        resumo = json.dumps({"respondidas": ["reprocesso o link a"]})
        amb.rodar("fim", "--token", outro, "--resumo", "-", entrada=resumo.encode("utf-8"))
        assert amb.estado()["perguntas"] == []
    finally:
        amb.fechar()


def test_duvida_com_token_errado_e_recusada():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.inicio("triagem", sessao="s")
        amb.rodar("duvida", "--token", "errado", "--pergunta", "?", esperado=5)
    finally:
        amb.fechar()


def test_mesma_duvida_reescrita_no_resumo_nao_duplica():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("triagem", sessao="s")["token"]
        amb.rodar("duvida", "--token", token, "--pergunta", "De quem é a nota X?", "--proposta", "compartilhada",
                  "--nota", "Inbox/X.md")
        resumo = json.dumps({"perguntas": [{"pergunta": "de quem e a nota  X", "proposta": "minha",
                                            "nota": "Inbox/X.md"},
                                           {"pergunta": "De quem é a nota X?", "nota": "Inbox/Z.md"}]})
        assert amb.rodar("fim", "--token", token, "--resumo", "-", entrada=resumo.encode("utf-8"))["ok"]
        perguntas = amb.estado()["perguntas"]
        assert [(p["pergunta"], p.get("nota")) for p in perguntas] == [("De quem é a nota X?", "Inbox/X.md"),
                                                                     ("De quem é a nota X?", "Inbox/Z.md")]
    finally:
        amb.fechar()


def test_resumo_aceita_o_json_direto():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        amb.rodar("fim", "--token", token, "--resumo", ' {"notas": [{"acao": "criada", "para": "Inbox/X.md"}]}')
        assert amb.estado()["ultimo_pedido"]["notas"] == [{"acao": "criada", "para": "Inbox/X.md"}]
    finally:
        amb.fechar()


def test_resumo_direto_ilegivel_nao_solta_a_trava():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        resposta = amb.rodar("fim", "--token", token, "--resumo", '{"notas": [', esperado=2)
        assert "resumo ilegível" in resposta["erro"]
        assert os.path.exists(os.path.join(amb.historico, "trava.json"))
    finally:
        amb.fechar()


def test_fim_com_arquivos_grava_o_ponto_e_solta():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        resposta = amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md")
        assert resposta["ok"] and resposta["ponto"] and resposta["gravados"] == ["Inbox/X.md"]
        assert resposta["pontos"] == 1 and resposta["conferencia"] == [] and resposta["sem_ponto"] == []
        assert amb.git("log", "-1", "--format=%s").strip() == "[nota] anota"
        assert amb.inicio("outro", sessao="t")["retomada"] is False
    finally:
        amb.fechar()


def test_fim_com_rotulo_proprio_para_o_ponto():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md", "--rotulo", "anota: X")
        assert amb.git("log", "-1", "--format=%s").strip() == "[nota] anota: X"
    finally:
        amb.fechar()


def test_fim_com_arquivos_ainda_recusa_o_que_ficou_sem_ponto():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        amb.escrever("Casa/Copo d'água.md", nota("Copo d'água"))
        resposta = amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md", esperado=6)
        assert resposta["gravados"] == ["Inbox/X.md"]
        assert [i["arquivo"] for i in resposta["sem_ponto"]] == ["Casa/Copo d'água.md"]
        assert os.path.exists(os.path.join(amb.historico, "trava.json"))
        pronto = shlex.split(resposta["ponto_pronto"])
        assert pronto[:5] == ["ponto", "--token", token, "--rotulo", "anota"]
        assert amb.rodar(*pronto)["gravados"] == ["Casa/Copo d'água.md"]
        assert amb.rodar("fim", "--token", token)["ok"]
    finally:
        amb.fechar()


def test_fim_com_arquivo_sensivel_nao_grava_e_nao_solta():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X", "Senha: hunter22"))
        resposta = amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md", esperado=6)
        assert resposta["ponto"] is None and resposta["recusados"][0]["motivo"] == "dado sensível"
        assert amb.rodar("fim", "--token", token, "--sem-ponto-ok")["ok"]
    finally:
        amb.fechar()


def test_fim_com_arquivos_sem_historico_fecha_sem_ponto():
    amb = Ambiente()
    try:
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        resposta = amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md")
        assert resposta["ok"] and resposta["ponto"] is None
    finally:
        amb.fechar()


def test_fim_recusa_rotulo_com_dado_sensivel():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        resposta = amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md", "--rotulo",
                             "CNPJ 11.222.333/0001-81", esperado=2)
        assert resposta["rotulo_recusado"] == ["cnpj"]
        assert os.path.exists(os.path.join(amb.historico, "trava.json"))
    finally:
        amb.fechar()


def test_fim_avisa_so_o_link_quebrado_que_o_pedido_deixou():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Antiga.md", nota("Antiga", links=("Nunca existiu",)))  # já estava quebrado: não é do pedido
        amb.preparar()
        token = amb.inicio("anota")["token"]
        amb.escrever("Casa/Nova.md", nota("Nova", links=("Errado", "Início")))
        amb.rodar("ponto", "--token", token, "--rotulo", "anota: Nova", "Casa/Nova.md")
        assert amb.rodar("fim", "--token", token)["links_quebrados_novos"] == [{"arquivo": "Casa/Nova.md", "alvo": "Errado"}]
        token = amb.inicio("outro")["token"]
        assert amb.rodar("fim", "--token", token)["links_quebrados_novos"] == []
    finally:
        amb.fechar()


def test_estado_antigo_com_campos_do_painel_continua_legivel():
    amb = Ambiente()
    try:
        amb.preparar()
        caminho = os.path.join(amb.historico, "estado.json")
        antigo = amb.estado()
        antigo["ultimo_pedido"] = {"id": "p1", "rotulo": "garimpo", "garimpo": [{"url": "https://example.com/a"}],
                                   "colhidos": [{"url": "https://example.com/b"}]}
        antigo["perguntas"] = [{"pergunta": "de quem é?", "nota": None}]
        with open(caminho, "w", encoding="utf-8") as arquivo:
            json.dump(antigo, arquivo)
        assert amb.rodar("situacao")["perguntas"][0]["pergunta"] == "de quem é?"
        amb.rodar("fim", "--token", amb.inicio("outro")["token"])
        estado = amb.estado()
        assert estado["versao"] == 1 and estado["perguntas"][0]["pergunta"] == "de quem é?"
        assert "garimpo" not in estado["ultimo_pedido"]
    finally:
        amb.fechar()


def test_nota_de_regras_com_a_secao_do_painel_continua_lida():
    amb = Ambiente()
    try:
        regras = amb.ler("Sistema/Regras do Butler.md")
        amb.escrever("Sistema/Regras do Butler.md", regras + "\n## Escritas toleradas do painel\n\n"
                     "- `Inbox/` — criar uma nota nova\n\n## Notas protegidas\n\n- `Casa/Cofre.md` — teste\n")
        amb.preparar()
        lidas = amb.rodar("situacao")["regras"]
        assert "toleradas" not in lidas and "Casa/Cofre.md" in lidas["protegidas"]
    finally:
        amb.fechar()


def _com_copia():
    """Um pedido aberto que gravou Notas/A.md; no meio dele, outro programa regravou Listas/L.md."""
    amb = Ambiente()
    amb.escrever("Sistema/Regras do Butler.md", REGRAS + "\n## Notas de outro dono\n\n- `Listas/*.md` — cópia do site\n"
                 "- propriedade: `quadro` — cópia do site\n")
    amb.escrever("Listas/L.md", nota("L", "versão 1"))
    amb.escrever("Marcadas/M.md", nota("M", extra="quadro: x\n"))
    amb.preparar()
    inicio = amb.inicio("triagem", sessao="s")
    amb.escrever("Notas/A.md", nota("A"))
    amb.rodar("ponto", "--token", inicio["token"], "--rotulo", "triagem: A", "Notas/A.md")
    amb.escrever("Listas/L.md", nota("L", "versão 2"))
    return amb, inicio


def test_fim_grava_sozinho_a_mudanca_em_nota_de_outro_dono():
    amb, inicio = _com_copia()
    try:
        amb.apagar("Marcadas/M.md")  # sem o arquivo, a propriedade só está no histórico
        fim = amb.rodar("fim", "--token", inicio["token"])
        assert sorted(fim["de_outro_dono_gravados"]) == ["Listas/L.md", "Marcadas/M.md"] and fim["sem_ponto"] == [], fim
        fora = [p for p in amb.rodar("pedidos", "--todos")["pedidos"] if "fora" in p["tipos"]]
        assert fora[0]["rotulo"] == "notas de outro dono, durante: triagem", fora
        assert fora[0]["pedido"] != inicio["pedido"]
        assert amb.rodar("situacao")["mudancas_de_fora_pendentes"] == 0
    finally:
        amb.fechar()


def test_fim_ainda_recusa_outra_mudanca_sem_ponto():
    amb, inicio = _com_copia()
    try:
        amb.escrever("Notas/X.md", nota("X"))
        resposta = amb.rodar("fim", "--token", inicio["token"], esperado=6)
        assert [i["arquivo"] for i in resposta["sem_ponto"]] == ["Notas/X.md"], resposta
        assert "Listas/L.md" not in resposta["ponto_pronto"]
    finally:
        amb.fechar()


def test_desfazer_do_pedido_nao_volta_a_copia_regravada():
    amb, inicio = _com_copia()
    try:
        amb.rodar("fim", "--token", inicio["token"])
        token = amb.inicio("desfaz")["token"]
        amb.rodar("desfazer", "--token", token, "--pedido", inicio["pedido"], "--aplicar")
        assert "versão 2" in amb.ler("Listas/L.md") and not amb.existe("Notas/A.md")
    finally:
        amb.fechar()


def test_aviso_nao_conta_nota_de_outro_dono():
    amb, inicio = _com_copia()
    try:
        amb.rodar("fim", "--token", inicio["token"])
        amb.escrever("Listas/L.md", nota("Outro título", "versão 3 [[Não Existe]]"))
        aviso = amb.rodar("aviso", "--sessao", "t")
        assert "mudaram por fora" not in aviso["linha"] and "título diferente" not in aviso["linha"], aviso["linha"]
        assert aviso["mudancas_de_fora"]["de_outro_dono"] == ["Listas/L.md"]
        assert aviso["mudancas_de_fora"]["arquivos"] == [] and aviso["mudancas_de_fora"]["gravados"] == 1
    finally:
        amb.fechar()


if __name__ == "__main__":
    rodar_testes(globals())
