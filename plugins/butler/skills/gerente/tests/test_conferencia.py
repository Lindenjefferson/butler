"""Conferência do toque, avisos das mudanças de fora e revisão do vault."""
import datetime
import os
import unicodedata

from apoio import REGRAS, Ambiente, nota, rodar_testes


def achados(amb, caminho):
    return [a["codigo"] for a in amb.rodar("conferir", caminho)["notas"][0]["achados"]]


def test_nota_certa_nao_tem_achado_e_bom_nao_atrapalha():
    amb = Ambiente()
    try:
        assert achados(amb, "Veículo/Histórico de Manutenção.md") == []
        assert achados(amb, "Início.md") == []
        resposta = amb.rodar("conferir", "Veículo/Histórico de Manutenção.md")["notas"][0]
        assert resposta["protegida"] is True and resposta["rigida"] is False
        assert amb.rodar("conferir", "Inventários/Geladeira.md")["notas"][0]["rigida"] is True
    finally:
        amb.fechar()


def test_achados_da_conferencia():
    amb = Ambiente()
    try:
        amb.escrever("Inbox/Sem frontmatter.md", "# Solta\n\ntexto\n")
        assert set(achados(amb, "Inbox/Sem frontmatter.md")) == {"sem_frontmatter", "sem_veja_tambem"}
        amb.escrever("Inbox/Nome.md", nota("Outro título"))
        assert achados(amb, "Inbox/Nome.md") == ["titulo_diferente"]
        amb.escrever("Inbox/Dois pontos.md", nota("Dois: pontos"))
        assert achados(amb, "Inbox/Dois pontos.md") == []
        amb.escrever("Inbox/Links.md", nota("Links", "[[Geladeira|a geladeira]] [[Geladeira#Voltagem]] "
                                                  "`[[No código]]` [[Inventários/Geladeira]]", links=("Sumiu",)))
        resposta = amb.rodar("conferir", "Inbox/Links.md")["notas"][0]["achados"]
        assert [(a["codigo"], a.get("alvo")) for a in resposta] == [("link_quebrado", "Sumiu")]
        amb.escrever("Inbox/Aberto.md", "---\ntitle: Aberto\n\n# sem fechar\n")
        assert "frontmatter_invalido" in achados(amb, "Inbox/Aberto.md")
    finally:
        amb.fechar()


def test_excecao_aprendida_cala_o_achado():
    amb = Ambiente()
    try:
        amb.escrever("Início.md", "---\ntitle: Início\n---\n\n# Início\n")
        assert achados(amb, "Início.md") == []
        amb.escrever("Outra.md", "---\ntitle: Outra\n---\n\n# Outra\n")
        assert achados(amb, "Outra.md") == ["sem_veja_tambem"]
    finally:
        amb.fechar()


def test_ano_entre_parenteses_nao_e_copia_de_conflito_e_a_excecao_cala_em_todo_lugar():
    amb = Ambiente()
    try:
        from apoio import REGRAS
        amb.escrever("Sistema/Regras do Butler.md", REGRAS.replace(
            "## Liberações", "- `Casa/Treino (2).md` `copia_conflito` — é o nome do treino\n\n## Liberações"))
        amb.preparar()
        amb.escrever("Lazer/Duna (2021).md", nota("Duna (2021)"))  # um ano, não o contador do sincronizador
        amb.escrever("Casa/Treino (2).md", nota("Treino (2)"))  # parece cópia, mas a exceção diz que é o nome
        amb.escrever("Casa/Lista (1).md", nota("Lista (1)"))
        assert achados(amb, "Lazer/Duna (2021).md") == [] and achados(amb, "Casa/Treino (2).md") == []
        assert amb.inicio()["mudancas_de_fora"]["copias_conflito"] == ["Casa/Lista (1).md"]
        assert amb.rodar("revisar")["copias_conflito"] == ["Casa/Lista (1).md"]
    finally:
        amb.fechar()


def test_avisos_das_mudancas_de_fora():
    amb = Ambiente()
    try:
        amb.preparar()
        historico = amb.ler("Veículo/Histórico de Manutenção.md")
        amb.escrever("Veículo/Histórico de Manutenção.md", historico.replace("- 2026-03-02 pneus\n", ""))
        amb.escrever("Inventários/Geladeira.md", amb.ler("Inventários/Geladeira.md") + "\n- Cor: branca\n")
        amb.escrever("Inbox/Ideia (1).md", nota("Ideia (1)"))
        amb.escrever("CLAUDE.md", amb.ler("CLAUDE.md") + "\nRegra nova.\n")
        fora = amb.inicio()["mudancas_de_fora"]
        assert fora["protegidas_com_remocao"] == ["Veículo/Histórico de Manutenção.md"], fora
        assert fora["copias_conflito"] == ["Inbox/Ideia (1).md"]
        assert fora["regras_mudaram"] == ["CLAUDE.md"]
        estado = amb.estado()
        assert estado["avisos"]["protegidas_com_remocao"] == ["Veículo/Histórico de Manutenção.md"]
    finally:
        amb.fechar()


def test_protegida_apagada_por_fora_avisa():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.apagar("Inventários/Geladeira.md")
        fora = amb.inicio()["mudancas_de_fora"]
        assert fora["protegidas_com_remocao"] == ["Inventários/Geladeira.md"]
    finally:
        amb.fechar()


def test_aviso_do_inicio_da_sessao():
    amb = Ambiente()
    try:
        assert amb.rodar("aviso", cwd=amb.raiz, BUTLER_CONFIG=amb.config)["vault_do_butler"] is False
        amb.preparar()
        amb.escrever("Inbox/A.md", nota("A"))
        resposta = amb.rodar("aviso")
        linha = resposta["linha"]
        assert linha.startswith("Butler: Inbox com 1 nota") and "1 pendência" in linha and "histórico ok" in linha
        assert "Inbox/A.md" in amb.git("ls-files")
        so_leitura = amb.rodar("aviso", BUTLER_SO_LEITURA="1")
        assert so_leitura["mudancas_de_fora"] is None
    finally:
        amb.fechar()


def test_revisar_relata_sem_corrigir():
    amb = Ambiente()
    try:
        os.makedirs(amb.caminho("Vazia/Sub"))
        amb.escrever("Casa/Solta.md", nota("Solta", links=("Inexistente",)))
        nfd = unicodedata.normalize("NFD", "Casa/Decomposição.md")
        amb.escrever(nfd, nota(unicodedata.normalize("NFD", "Decomposição")))
        amb.escrever("Casa/Solta (1).md", nota("Solta (1)"))
        antes = sorted(os.listdir(amb.vault))
        relatorio = amb.rodar("revisar")
        assert sorted(os.listdir(amb.vault)) == antes
        assert "Vazia" in relatorio["pastas_vazias"] and "Inbox" not in relatorio["pastas_vazias"]
        assert relatorio["copias_conflito"] == ["Casa/Solta (1).md"]
        assert relatorio["nomes_nfd"] == [nfd]
        assert "Casa/Solta.md" in relatorio["fora_do_indice"]
        assert "Veículo/Histórico de Manutenção.md" not in relatorio["fora_do_indice"]
        com_link = [n for n in relatorio["notas"] if n["arquivo"] == "Casa/Solta.md"][0]
        assert [a["codigo"] for a in com_link["achados"]] == ["link_quebrado"]
    finally:
        amb.fechar()


def test_ponto_devolve_a_conferencia_das_notas_gravadas():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Velha.md", nota("Velha"))
        amb.preparar()
        token = amb.inicio()["token"]
        amb.escrever("Casa/Boa.md", nota("Boa"))
        amb.escrever("Casa/Torta.md", nota("Torta", links=("Não Existe",)))
        amb.escrever("Início.md", amb.ler("Início.md") + "- [[Boa]]\n")  # sem_veja_tambem calado nas regras
        amb.apagar("Casa/Velha.md")
        resposta = amb.rodar("ponto", "--token", token, "--rotulo", "x", "Casa/Boa.md", "Casa/Torta.md",
                             "Início.md", "Casa/Velha.md")
        assert len(resposta["gravados"]) == 4
        assert [c["arquivo"] for c in resposta["conferencia"]] == ["Casa/Torta.md"]
        assert [a["codigo"] for a in resposta["conferencia"][0]["achados"]] == ["link_quebrado"]
    finally:
        amb.fechar()


def test_escape_invalido_entre_aspas_duplas_e_frontmatter_invalido():
    amb = Ambiente()
    try:
        amb.escrever("Inbox/Caminho.md", nota("Caminho", extra='origem: "C:\\Tools\\x"\n'))
        assert achados(amb, "Inbox/Caminho.md") == ["frontmatter_invalido"]
        amb.escrever("Inbox/Simples.md", nota("Simples", extra="origem: 'C:\\Tools\\x'\n"))
        amb.escrever("Inbox/Valido.md", nota("Valido", extra='origem: "a\\nb \\"c\\" C:\\\\Tools"\n'))
        assert achados(amb, "Inbox/Simples.md") == [] and achados(amb, "Inbox/Valido.md") == []
    finally:
        amb.fechar()


def test_source_repetido_em_outra_nota():
    amb = Ambiente()
    try:
        fonte = "source: teste\n"
        amb.escrever("Inbox/A.md", nota("A").replace(fonte, "source: https://exemplo.com/p/ABC/\n"))
        amb.escrever("Inbox/B.md", nota("B").replace(fonte, "source: https://exemplo.com/p/abc\n"))
        amb.escrever("Inbox/C.md", nota("C").replace(fonte, "source: https://exemplo.com/p/XYZ\n"))
        resposta = amb.rodar("conferir", "Inbox/A.md", "Inbox/C.md")["notas"]
        assert [(a["codigo"], a["outras"]) for a in resposta[0]["achados"]] == [("source_repetido", ["Inbox/B.md"])]
        assert resposta[1]["achados"] == []
    finally:
        amb.fechar()


def test_trilha_de_garimpo_so_fora_do_inbox_e_a_excecao_cala():
    amb = Ambiente()
    try:
        corpo = "Texto.\n\n`Vale investigar?` num exemplo\n\n**Confiança geral:** média"
        amb.escrever("Inbox/Garimpada.md", nota("Garimpada", corpo))
        amb.escrever("Casa/Triada.md", nota("Triada", corpo))
        amb.escrever("Casa/Limpa.md", nota("Limpa", "A confiança do time subiu."))
        assert achados(amb, "Inbox/Garimpada.md") == [] and achados(amb, "Casa/Limpa.md") == []
        achado = amb.rodar("conferir", "Casa/Triada.md")["notas"][0]["achados"]
        assert [a["codigo"] for a in achado] == ["trilha_de_garimpo"]
        assert amb.ler("Casa/Triada.md").splitlines()[achado[0]["linha"] - 1].startswith("**Confiança geral")
        amb.escrever("Sistema/Regras do Butler.md", REGRAS.replace(
            "## Liberações", "- `Casa/Triada.md` `trilha_de_garimpo` — citação\n\n## Liberações"))
        assert achados(amb, "Casa/Triada.md") == []
    finally:
        amb.fechar()


def test_updated_parado_so_quando_a_nota_mudou_desde_o_ultimo_ponto():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Fogão.md", nota("Fogão", "- 4 bocas"))
        amb.preparar()
        assert achados(amb, "Casa/Fogão.md") == []  # igual ao último ponto
        amb.escrever("Casa/Fogão.md", nota("Fogão", "- 5 bocas"))
        assert achados(amb, "Casa/Fogão.md") == ["updated_parado"]
        hoje = datetime.date.today().isoformat()
        amb.escrever("Casa/Fogão.md", nota("Fogão", "- 5 bocas").replace("updated: 2026-01-01", f"updated: {hoje}"))
        assert achados(amb, "Casa/Fogão.md") == []
        amb.escrever("Casa/Nova.md", nota("Nova"))  # o histórico não a tem
        assert achados(amb, "Casa/Nova.md") == []
    finally:
        amb.fechar()


def test_ponto_acusa_updated_parado_contra_o_ponto_anterior():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Fogão.md", nota("Fogão", "- 4 bocas"))
        amb.preparar()
        token = amb.inicio()["token"]
        amb.escrever("Casa/Fogão.md", nota("Fogão", "- 5 bocas"))
        resposta = amb.rodar("ponto", "--token", token, "--rotulo", "x", "Casa/Fogão.md")
        assert [a["codigo"] for a in resposta["conferencia"][0]["achados"]] == ["updated_parado"]
    finally:
        amb.fechar()


def test_mudancas_de_fora_dizem_o_que_quebraram():
    amb = Ambiente()
    try:
        amb.escrever("Casa/Fogão.md", nota("Fogão"))
        amb.preparar()
        amb.apagar("Inventários/Geladeira.md")  # o índice aponta para ela
        os.replace(amb.caminho("Casa/Fogão.md"), amb.caminho("Casa/Cooktop.md"))  # renomeada no Obsidian
        resposta = amb.rodar("aviso")
        assert "link quebrado por fora: Início.md" in resposta["linha"]
        assert "título diferente do nome: Casa/Cooktop.md" in resposta["linha"]
        fora = amb.inicio()["mudancas_de_fora"]  # o aviso já gravou o ponto: o inicio repete o que ele achou
        assert fora["links_quebrados"] == [{"arquivo": "Início.md", "alvo": "Geladeira"}]
        assert fora["titulos_diferentes"] == ["Casa/Cooktop.md"]
    finally:
        amb.fechar()


def test_aviso_conta_os_links_quebrados():
    amb = Ambiente()
    try:
        amb.preparar()
        assert "quebrado" not in amb.rodar("aviso")["linha"]
        amb.escrever("Casa/A.md", nota("A", links=("Sumiu", "Outro sumido")))
        amb.escrever("Casa/B.md", nota("B", links=("Sumiu",)))
        linha = amb.rodar("aviso", BUTLER_SO_LEITURA="1")["linha"]
        assert '3 links quebrados em 2 notas (diga "revisa")' in linha
    finally:
        amb.fechar()


if __name__ == "__main__":
    rodar_testes(globals())
