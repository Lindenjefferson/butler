"""Preferências de condução: a seção `## Preferências` da nota de regras, repassada pelo `situacao`."""
import os
import sys

from apoio import REGRAS, Ambiente, rodar_testes

GERENTE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOLDE = os.path.join(os.path.dirname(GERENTE), "preparar", "templates", "Regras do Butler.md")

PREFERENCIAS = """## Preferências

- triagem: plano com o índice antes do título
- mostrar a árvore completa, sem cortar pastas

"""


def _preferencias(texto):
    amb = Ambiente()
    try:
        amb.escrever("Sistema/Regras do Butler.md", REGRAS.replace("## Caminhos", texto + "## Caminhos"))
        amb.preparar()
        return amb.rodar("situacao")["regras"]["preferencias"]
    finally:
        amb.fechar()


def test_situacao_traz_as_preferencias():
    assert _preferencias(PREFERENCIAS) == ["triagem: plano com o índice antes do título",
                                           "mostrar a árvore completa, sem cortar pastas"]


def test_nota_de_regras_antiga_sem_a_secao():
    assert _preferencias("") == []


def test_item_em_bloco_de_codigo_nao_e_preferencia():
    assert _preferencias("## Preferências\n\n```\n- exemplo\n```\n\n") == []


def test_molde_nasce_sem_preferencia():
    sys.path.insert(0, GERENTE)
    from lib.regras import Regras
    with open(MOLDE, encoding="utf-8") as arquivo:
        texto = arquivo.read()
    assert "## Preferências" in texto
    assert Regras(texto).preferencias == []


if __name__ == "__main__":
    rodar_testes(globals())
