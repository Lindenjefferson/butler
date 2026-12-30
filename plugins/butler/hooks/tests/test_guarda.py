"""Guarda das escritas: nada se escreve no vault sem o pedido desta sessão."""
import json
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), "skills", "gerente", "tests"))

from apoio import REGRAS, Ambiente, nota, rodar_testes  # noqa: E402

SESSAO = os.path.join(os.path.dirname(AQUI), "sessao.py")


def guarda(amb, ferramenta, entrada, sessao="sessao-teste", cwd=None):
    dados = {"session_id": sessao, "cwd": cwd or amb.vault, "hook_event_name": "PreToolUse",
             "tool_name": ferramenta, "tool_input": entrada}
    processo = subprocess.run([sys.executable, SESSAO, "guarda"], input=json.dumps(dados).encode("utf-8"),
                              capture_output=True, env=amb.ambiente(), cwd=cwd or amb.vault)
    assert processo.returncode == 0, processo.stderr
    texto = processo.stdout.decode("utf-8").strip()
    return json.loads(texto)["hookSpecificOutput"] if texto else None


def test_fora_de_um_vault_nao_diz_nada():
    amb = Ambiente(regras=False)
    try:
        alvo = os.path.join(amb.raiz, "outro", "x.md")
        assert guarda(amb, "Write", {"file_path": alvo, "content": "oi"}, cwd=amb.raiz) is None
    finally:
        amb.fechar()


def test_escrita_sem_pedido_e_negada():
    amb = Ambiente()
    try:
        amb.preparar()
        saida = guarda(amb, "Write", {"file_path": amb.caminho("Inbox/Nova.md"), "content": nota("Nova")})
        assert saida["permissionDecision"] == "deny"
        assert "butler:gerente" in saida["permissionDecisionReason"]
    finally:
        amb.fechar()


def test_vault_sem_preparar_tambem_exige_o_pedido():
    amb = Ambiente()
    try:
        saida = guarda(amb, "Edit", {"file_path": amb.caminho("Inventários/Geladeira.md"), "old_string": "a",
                                     "new_string": "b"})
        assert saida["permissionDecision"] == "deny"
    finally:
        amb.fechar()


def test_escrita_com_o_pedido_desta_sessao_segue():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.inicio("anota", sessao="sessao-teste")
        assert guarda(amb, "Write", {"file_path": amb.caminho("Inbox/Nova.md"), "content": nota("Nova")}) is None
    finally:
        amb.fechar()


def test_a_guarda_nao_le_o_conteudo_da_escrita():
    # Nota protegida que perde texto, por qualquer ferramenta: com o pedido da sessão, segue. A parada é da skill.
    amb = Ambiente()
    try:
        amb.preparar()
        amb.inicio("registra", sessao="sessao-teste")
        alvo = amb.caminho("Veículo/Histórico de Manutenção.md")
        assert guarda(amb, "Edit", {"file_path": alvo, "old_string": "- 2026-01-10 troca de óleo\n- 2026-03-02 pneus",
                                    "new_string": "- 2026-03-02 pneus"}) is None
        assert guarda(amb, "MultiEdit", {"file_path": alvo, "edits": [
            {"old_string": "- 2026-01-10 troca de óleo\n", "new_string": ""}]}) is None
        assert guarda(amb, "Write", {"file_path": alvo, "content": nota("Histórico de Manutenção")}) is None
        assert guarda(amb, "NotebookEdit", {"notebook_path": amb.caminho("Inventários/Medidas.ipynb"),
                                            "cell_id": "c1", "edit_mode": "delete", "new_source": ""}) is None
    finally:
        amb.fechar()


def test_pedido_de_outra_sessao_nega():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.inicio("triagem", sessao="outra")
        saida = guarda(amb, "Write", {"file_path": amb.caminho("Inbox/Nova.md"), "content": nota("Nova")})
        assert saida["permissionDecision"] == "deny" and "triagem" in saida["permissionDecisionReason"]
    finally:
        amb.fechar()


def test_trava_sem_sessao_nao_nega():
    # Um `inicio` sem --sessao não diz de quem é a trava: negar prenderia a sessão que a pegou.
    amb = Ambiente()
    try:
        amb.preparar()
        amb.inicio("anota")
        assert guarda(amb, "Write", {"file_path": amb.caminho("Inbox/Nova.md"), "content": nota("Nova")}) is None
    finally:
        amb.fechar()


def test_entrada_estranha_nao_quebra():
    amb = Ambiente()
    try:
        processo = subprocess.run([sys.executable, SESSAO, "guarda"], input=b"nao e json", capture_output=True,
                                  env=amb.ambiente(), cwd=amb.vault)
        assert processo.returncode == 0 and not processo.stdout.strip()
    finally:
        amb.fechar()


def test_vault_sem_registro_com_pedido_aberto_de_uma_subpasta_segue():
    # Sem preparar nesta máquina, o `inicio` rodado de uma subpasta acha a raiz pela nota de regras, como a guarda.
    amb = Ambiente()
    try:
        amb.rodar("inicio", "--rotulo", "anota", "--sessao", "sessao-teste", cwd=amb.caminho("Inventários"))
        assert guarda(amb, "Write", {"file_path": amb.caminho("Inbox/Nova.md"), "content": nota("Nova")},
                      cwd=amb.caminho("Inventários")) is None
    finally:
        amb.fechar()


def test_negacao_depois_do_fim_diz_que_e_pedido_novo():
    amb = Ambiente()
    try:
        amb.preparar()
        token = amb.inicio("anota", sessao="sessao-teste")["token"]
        amb.rodar("fim", "--token", token)
        saida = guarda(amb, "Edit", {"file_path": amb.caminho("Inventários/Geladeira.md"), "old_string": "a",
                                     "new_string": "b"})
        assert saida["permissionDecision"] == "deny"
        assert "pedido novo" in saida["permissionDecisionReason"]
        assert "inicio" in saida["permissionDecisionReason"]
    finally:
        amb.fechar()


def test_negacao_entra_no_diario_com_o_motivo():
    amb = Ambiente()
    try:
        amb.preparar()
        guarda(amb, "Write", {"file_path": amb.caminho("Inbox/Nova.md"), "content": nota("Nova")})
        amb.inicio("anota", sessao="outra")
        guarda(amb, "Write", {"file_path": amb.caminho("Inbox/Nova.md"), "content": nota("Nova")})
        negadas = [e for e in amb.rodar("diario")["eventos"] if e["evento"] == "guarda_negou"]
        assert [e["motivo"] for e in negadas] == ["sem_pedido", "outra_sessao"], negadas
        assert negadas[0]["arquivo"] == "Inbox/Nova.md" and negadas[0]["ferramenta"] == "Write"
    finally:
        amb.fechar()


def test_escrita_que_segue_nao_entra_no_diario():
    amb = Ambiente()
    try:
        amb.preparar()
        amb.inicio("anota", sessao="sessao-teste")
        guarda(amb, "Write", {"file_path": amb.caminho("Inbox/Nova.md"), "content": nota("Nova")})
        assert [e["evento"] for e in amb.rodar("diario")["eventos"]] == ["inicio"]
    finally:
        amb.fechar()


OUTRO_DONO = "## Notas de outro dono\n\n- `Listas/*.md` — cópia do site\n- propriedade: `quadro` — cópia marcada\n\n"


def _com_outro_dono(secao=OUTRO_DONO):
    amb = Ambiente()
    amb.escrever("Sistema/Regras do Butler.md", REGRAS.replace("## Caminhos", secao + "## Caminhos"))
    amb.escrever("Listas/L.md", nota("L"))
    amb.escrever("Outra/Copia.md", nota("Copia", extra="quadro: x\n"))
    amb.escrever("Notas/A.md", nota("A"))
    amb.preparar()
    amb.inicio("triagem", sessao="sessao-teste")
    return amb


def _editar(amb, relativo):
    return guarda(amb, "Edit", {"file_path": amb.caminho(relativo), "old_string": "a", "new_string": "b"})


def test_nota_de_outro_dono_e_negada_mesmo_com_pedido():
    amb = _com_outro_dono()
    try:
        saida = _editar(amb, "Listas/L.md")
        assert saida["permissionDecision"] == "deny" and "cópia do site" in saida["permissionDecisionReason"], saida
        negada = [e for e in amb.rodar("diario")["eventos"] if e["evento"] == "guarda_negou"][0]
        assert negada["motivo"] == "outro_dono" and negada["arquivo"] == "Listas/L.md", negada
    finally:
        amb.fechar()


def test_nota_com_a_propriedade_de_outro_dono_e_negada():
    amb = _com_outro_dono()
    try:
        assert "cópia marcada" in _editar(amb, "Outra/Copia.md")["permissionDecisionReason"]
        sem = guarda(amb, "Write", {"file_path": amb.caminho("Outra/Copia.md"), "content": nota("Copia")})
        assert sem["permissionDecision"] == "deny", "um Write sem a propriedade não passa por cima da cópia"
    finally:
        amb.fechar()


def test_write_novo_com_a_propriedade_e_negado():
    amb = _com_outro_dono()
    try:
        saida = guarda(amb, "Write", {"file_path": amb.caminho("Outra/Nova.md"),
                                      "content": nota("Nova", extra="quadro: x\n")})
        assert saida["permissionDecision"] == "deny"
    finally:
        amb.fechar()


def test_vault_sem_a_secao_segue_como_antes():
    amb = _com_outro_dono("")
    try:
        assert _editar(amb, "Listas/L.md") is None and _editar(amb, "Outra/Copia.md") is None
    finally:
        amb.fechar()


def test_nota_comum_com_pedido_continua_passando():
    amb = _com_outro_dono()
    try:
        assert _editar(amb, "Notas/A.md") is None
    finally:
        amb.fechar()


if __name__ == "__main__":
    rodar_testes(globals())
