"""A pergunta sem resposta ganha a data em que entrou e, passado o prazo, vira linha da nota de pendências."""
import datetime
import json
import os

from apoio import BOM, REGRAS, Ambiente, nota, rodar_testes

ITENS = nota("Pendências", "## Itens\n\n- [ ] [eu] testar o X (desde 2026-01-01)")
PENDENCIAS = "Sistema/Pendências.md"


def _hoje(dias=0):
    return (datetime.date.today() - datetime.timedelta(days=dias)).isoformat()


def _mexer_no_estado(amb, mudar):
    caminho = os.path.join(amb.historico, "estado.json")
    dados = amb.estado()
    for pergunta in dados["perguntas"]:
        mudar(pergunta)
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False)


def _envelhecer(amb, dias):
    _mexer_no_estado(amb, lambda p: p.update(desde=_hoje(dias)))


def _pergunta(amb, texto="De quem é\na nota X?"):
    amb.escrever("Inbox/X.md", nota("X"))
    token = amb.inicio("triagem", sessao="s")["token"]
    amb.rodar("duvida", "--token", token, "--pergunta", texto, "--proposta", "compartilhada", "--nota", "Inbox/X.md")
    amb.rodar("fim", "--token", token, "--arquivos", "Inbox/X.md")


def _outro_pedido(amb, *extra):
    return amb.rodar("fim", "--token", amb.inicio("outro", sessao="s")["token"], *extra)


def test_duvida_e_fim_carimbam_desde():
    amb = Ambiente()
    try:
        amb.preparar()
        _pergunta(amb)
        _outro_pedido(amb, "--resumo", json.dumps({"perguntas": [{"pergunta": "Outra?"}]}))
        assert [p["desde"] for p in amb.estado()["perguntas"]] == [_hoje(), _hoje()]
    finally:
        amb.fechar()


def test_duvida_repetida_mantem_a_data_mais_velha():
    amb = Ambiente()
    try:
        amb.preparar()
        _pergunta(amb)
        _envelhecer(amb, 3)
        _pergunta(amb)  # o mesmo pedido pergunta de novo
        assert [p["desde"] for p in amb.estado()["perguntas"]] == [_hoje(3)]
    finally:
        amb.fechar()


def test_estado_antigo_sem_desde_continua_legivel():
    amb = Ambiente()
    try:
        amb.preparar()
        _pergunta(amb)
        _mexer_no_estado(amb, lambda p: p.pop("desde"))
        assert amb.rodar("situacao")["perguntas"][0]["nota"] == "Inbox/X.md"
        fim = _outro_pedido(amb)
        assert amb.estado()["perguntas"][0]["desde"] == _hoje()
        assert fim["viraram_pendencia"] == []
    finally:
        amb.fechar()


def test_pergunta_no_prazo_fica():
    amb = Ambiente()
    try:
        amb.escrever(PENDENCIAS, ITENS)
        amb.preparar()
        _pergunta(amb)
        _envelhecer(amb, 7)
        _outro_pedido(amb)
        assert len(amb.estado()["perguntas"]) == 1 and "De quem" not in amb.ler(PENDENCIAS)
    finally:
        amb.fechar()


def test_pergunta_vencida_vira_linha_da_nota():
    amb = Ambiente()
    try:
        amb.escrever(PENDENCIAS, ITENS)
        amb.preparar()
        _pergunta(amb)
        _envelhecer(amb, 8)
        fim = _outro_pedido(amb)
        assert fim["viraram_pendencia"] == [{"pergunta": "De quem é\na nota X?", "nota": "Inbox/X.md"}], fim
        assert amb.estado()["perguntas"] == []
        texto = amb.ler(PENDENCIAS)
        linha = f"- [ ] [eu] De quem é a nota X? Proposta do Butler: compartilhada. Nota: [[X]]. (desde {_hoje(8)})"
        assert linha in texto and texto.index(linha) < texto.index("## Veja também"), texto
        assert texto.index("testar o X") < texto.index(linha)  # entra no fim de `## Itens`
        assert amb.rodar("situacao")["pendencias"] == 2
        assert amb.inicio("depois", sessao="s")["mudancas_de_fora"]["arquivos"] == []  # o fim gravou o ponto dela
        assert "[pergunta]" in amb.git("log", "-1", "--format=%s", "--", PENDENCIAS)
    finally:
        amb.fechar()


def test_secao_itens_vazia_ganha_linha_em_branco():
    amb = Ambiente()
    try:
        amb.escrever(PENDENCIAS, nota("Pendências", "## Itens"))
        amb.preparar()
        _pergunta(amb)
        _envelhecer(amb, 8)
        _outro_pedido(amb)
        assert f"## Itens\n\n- [ ] [eu] De quem é a nota X?" in amb.ler(PENDENCIAS)
    finally:
        amb.fechar()


def test_desfazer_o_pedido_nao_leva_a_linha():
    amb = Ambiente()
    try:
        amb.escrever(PENDENCIAS, ITENS)
        amb.preparar()
        _pergunta(amb)
        _envelhecer(amb, 8)
        inicio = amb.inicio("outro", sessao="s")
        amb.escrever("Casa/A.md", nota("A"))
        amb.rodar("fim", "--token", inicio["token"], "--arquivos", "Casa/A.md")
        assert "De quem" in amb.ler(PENDENCIAS)
        novo = amb.inicio("desfaz", sessao="s")["token"]
        plano = amb.rodar("desfazer", "--token", novo, "--pedido", inicio["pedido"])["plano"]
        assert "Casa/A.md" in json.dumps(plano, ensure_ascii=False)
        assert PENDENCIAS not in json.dumps(plano, ensure_ascii=False)
    finally:
        amb.fechar()


def test_sem_secao_itens_ou_sem_a_nota_a_pergunta_fica():
    amb = Ambiente()
    try:
        amb.preparar()  # a nota padrão do Ambiente não tem `## Itens`
        _pergunta(amb)
        _envelhecer(amb, 8)
        antes = amb.ler(PENDENCIAS)
        fim = _outro_pedido(amb)
        assert fim["viraram_pendencia"] == [] and len(amb.estado()["perguntas"]) == 1
        assert amb.ler(PENDENCIAS) == antes
        token = amb.inicio("apaga", sessao="s")["token"]
        amb.rodar("apagar", "--token", token, "--rotulo", "apaga", "--fora-do-inbox", PENDENCIAS)
        amb.rodar("fim", "--token", token)
        fim = _outro_pedido(amb)
        assert fim["viraram_pendencia"] == [] and len(amb.estado()["perguntas"]) == 1
    finally:
        amb.fechar()


def test_nota_de_pendencias_de_outro_dono_nao_recebe_a_pergunta():
    amb = Ambiente()
    try:
        amb.escrever(PENDENCIAS, ITENS)
        amb.escrever("Sistema/Regras do Butler.md",
                     REGRAS + f"\n## Notas de outro dono\n\n- `{PENDENCIAS}` — cópia do site\n")
        amb.preparar()
        _pergunta(amb)
        _envelhecer(amb, 8)
        fim = _outro_pedido(amb)
        assert fim["viraram_pendencia"] == [] and len(amb.estado()["perguntas"]) == 1, fim
        assert amb.ler(PENDENCIAS) == ITENS
    finally:
        amb.fechar()


def test_nota_de_pendencias_sem_ponto_adia():
    amb = Ambiente()
    try:
        amb.escrever(PENDENCIAS, ITENS)
        amb.preparar()
        _pergunta(amb)
        _envelhecer(amb, 8)
        token = amb.inicio("outro", sessao="s")["token"]
        amb.escrever(PENDENCIAS, amb.ler(PENDENCIAS).replace("(desde 2026-01-01)", "(desde 2026-01-01)\n- [ ] [eu] Y"))
        fim = amb.rodar("fim", "--token", token, "--sem-ponto-ok")
        assert fim["viraram_pendencia"] == [] and len(amb.estado()["perguntas"]) == 1
        assert "De quem" not in amb.ler(PENDENCIAS)
    finally:
        amb.fechar()


def test_linha_com_dado_sensivel_devolve_a_nota():
    amb = Ambiente()
    try:
        amb.escrever(PENDENCIAS, ITENS)
        amb.preparar()
        _pergunta(amb, "Senha: hunter22 vale para a nota X?")
        _envelhecer(amb, 8)
        antes = amb.ler(PENDENCIAS)
        fim = _outro_pedido(amb)
        assert fim["viraram_pendencia"] == []
        assert amb.ler(PENDENCIAS) == antes and len(amb.estado()["perguntas"]) == 1
    finally:
        amb.fechar()


def test_linha_preserva_bom_e_crlf():
    amb = Ambiente()
    try:
        amb.escrever(PENDENCIAS, (BOM + ITENS).replace("\n", "\r\n").encode("utf-8"), binario=True)
        amb.preparar()
        _pergunta(amb)
        _envelhecer(amb, 8)
        assert len(_outro_pedido(amb)["viraram_pendencia"]) == 1
        dados = open(amb.caminho(PENDENCIAS), "rb").read()
        assert dados.startswith(b"\xef\xbb\xbf") and b"\n" not in dados.replace(b"\r\n", b"")
        assert "De quem é a nota X?".encode("utf-8") in dados
    finally:
        amb.fechar()


if __name__ == "__main__":
    rodar_testes(globals())
