"""Diário de pedidos: o que não virou nota (trava ocupada, abandonada por prazo, fim recusado) fica registrado."""
import json

from apoio import Ambiente, nota, rodar_testes


def test_inicio_e_fim_registram_no_diario():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("triagem", sessao="s")["token"]
        amb.escrever("Inbox/X.md", nota("X"))
        amb.rodar("ponto", "--token", token, "--rotulo", "triagem: X", "Inbox/X.md")
        amb.rodar("fim", "--token", token)
        eventos = [e["evento"] for e in amb.rodar("diario")["eventos"]]
        assert eventos == ["inicio", "fim"], eventos
    finally:
        amb.fechar()


def test_retomada_nao_registra_outro_inicio():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.inicio("triagem", sessao="s")
        amb.inicio("triagem", sessao="s")  # retomada
        eventos = [e["evento"] for e in amb.rodar("diario")["eventos"]]
        assert eventos == ["inicio"], eventos
    finally:
        amb.fechar()


def test_trava_ocupada_registra_no_diario():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.inicio("triagem", sessao="a")
        amb.inicio("garimpo", sessao="b", esperado=3)
        eventos = amb.rodar("diario")["eventos"]
        ocupadas = [e for e in eventos if e["evento"] == "trava_ocupada"]
        assert len(ocupadas) == 1 and ocupadas[0]["rotulo"] == "garimpo"
    finally:
        amb.fechar()


def test_fim_recusado_sem_ponto_registra_no_diario():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("triagem", sessao="s")["token"]
        amb.escrever("Casa/X.md", nota("X"))
        amb.rodar("fim", "--token", token, esperado=6)
        eventos = [e["evento"] for e in amb.rodar("diario")["eventos"]]
        assert eventos == ["inicio", "fim_recusado_sem_ponto"], eventos
    finally:
        amb.fechar()


def test_erro_de_argumentos_sai_em_json_e_entra_no_diario():
    amb = Ambiente()
    try:
        amb.preparar()
        resposta = amb.rodar("fim", esperado=2)  # falta --token
        assert resposta["ok"] is False and resposta["erro"]
        ultimo = amb.rodar("diario")["eventos"][-1]
        assert (ultimo["evento"], ultimo["comando"], ultimo["tipo"]) == ("erro_de_uso", "fim", "argumentos")
    finally:
        amb.fechar()


def test_erro_de_uso_nunca_guarda_valor_de_argumento():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.rodar("inicio", "--rotulo", "nota 11.222.333/0001-81", "--nao-existe", "x", esperado=2)
        ultimo = amb.rodar("diario")["eventos"][-1]
        assert ultimo["opcoes"] == ["--nao-existe", "--rotulo"], ultimo
        assert "11.222" not in json.dumps(ultimo)
    finally:
        amb.fechar()


def test_erro_de_execucao_entra_no_diario():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("triagem", sessao="s")["token"]
        amb.rodar("fim", "--token", token, "--resumo", "nao-existe.json", esperado=2)
        ultimo = amb.rodar("diario")["eventos"][-1]
        assert (ultimo["evento"], ultimo["comando"], ultimo["tipo"]) == ("erro_de_uso", "fim", "execucao")
    finally:
        amb.fechar()


def test_erro_de_uso_fora_de_um_vault_nao_grava_nada():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.rodar("fim", esperado=2, cwd=amb.raiz)
        assert amb.rodar("diario")["eventos"] == []
    finally:
        amb.fechar()


def test_resumo_conta_o_diario_inteiro_por_tipo():
    amb = Ambiente()
    try:
        amb.preparar()
        for _ in range(3):
            amb.rodar("fim", esperado=2)
        amb.rodar("ponto", esperado=2)
        token = amb.inicio("triagem", sessao="s")["token"]
        amb.rodar("fim", "--token", token)
        resumo = amb.rodar("diario", "--resumo")
        assert resumo["por_tipo"] == {"erro_de_uso": 4, "inicio": 1, "fim": 1}, resumo
        assert resumo["detalhes"] == {"erro_de_uso": {"fim": 3, "ponto": 1}}, resumo
        assert resumo["eventos"] == 6 and resumo["desde"] <= resumo["ate"]
    finally:
        amb.fechar()


if __name__ == "__main__":
    rodar_testes(globals())
