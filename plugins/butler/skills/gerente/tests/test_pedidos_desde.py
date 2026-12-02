"""`pedidos --desde`: o que foi feito desde um dia, sem ir direto no git."""
from apoio import Ambiente, nota, rodar_testes

VELHO = {"GIT_AUTHOR_DATE": "2026-01-05T10:00:00", "GIT_COMMITTER_DATE": "2026-01-05T10:00:00"}


def _pedido(amb, rotulo, arquivo, **env):
    token = amb.inicio(rotulo, sessao="s")["token"]
    amb.escrever(arquivo, nota(arquivo.rsplit("/", 1)[-1][:-3]))
    amb.rodar("ponto", "--token", token, "--rotulo", rotulo, arquivo, **env)
    amb.rodar("fim", "--token", token)


def test_desde_hoje_so_traz_os_pedidos_de_hoje():
    amb = Ambiente()
    try:
        amb.preparar()
        _pedido(amb, "pedido antigo", "Casa/A.md", **VELHO)
        _pedido(amb, "pedido novo", "Casa/B.md")
        resposta = amb.rodar("pedidos", "--desde", "hoje")
        assert [p["rotulo"] for p in resposta["pedidos"]] == ["pedido novo"], resposta
        assert resposta["desde"].endswith("T00:00:00")
        assert [p["rotulo"] for p in amb.rodar("pedidos", "--desde", "ontem")["pedidos"]] == ["pedido novo"]
        assert len(amb.rodar("pedidos", "--desde", "2026-01-05")["pedidos"]) == 2
        sem_filtro = amb.rodar("pedidos")
        assert len(sem_filtro["pedidos"]) == 2 and "desde" not in sem_filtro  # sem --desde, nada muda
    finally:
        amb.fechar()


def test_desde_com_todos_traz_a_mudanca_feita_a_mao():
    amb = Ambiente()
    try:
        amb.preparar()
        _pedido(amb, "um pedido", "Casa/A.md")
        amb.escrever("Casa/Fora.md", nota("Fora"))  # feito no Obsidian, sem ponto
        amb.rodar("fim", "--token", amb.inicio("outro", sessao="s")["token"])  # o inicio grava o ponto de fora
        pedidos = amb.rodar("pedidos", "--desde", "hoje", "--todos")["pedidos"]
        assert any("fora" in p["tipos"] and "Casa/Fora.md" in p["arquivos"] for p in pedidos), pedidos
    finally:
        amb.fechar()


def test_desde_invalido_e_erro_de_uso():
    amb = Ambiente()
    try:
        amb.preparar()
        assert "hoje, ontem ou AAAA-MM-DD" in amb.rodar("pedidos", "--desde", "semana passada", esperado=2)["erro"]
        amb.rodar("pedidos", "--desde", "2026-02-30", esperado=2)
    finally:
        amb.fechar()


if __name__ == "__main__":
    rodar_testes(globals())
