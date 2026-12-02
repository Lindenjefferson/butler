"""Pessoa padrão e fila: as seções `## Pessoa padrão` e `## Fila` da nota de regras, repassadas pelo `situacao`."""
import os
import sys

from apoio import REGRAS, Ambiente, rodar_testes

GERENTE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOLDE = os.path.join(os.path.dirname(GERENTE), "preparar", "templates", "Regras do Butler.md")


def _regras(secoes):
    amb = Ambiente()
    try:
        amb.escrever("Sistema/Regras do Butler.md", REGRAS.replace("## Caminhos", secoes + "## Caminhos"))
        amb.preparar()
        return amb.rodar("situacao")["regras"]
    finally:
        amb.fechar()


def test_situacao_traz_pessoa_padrao_e_fila():
    regras = _regras("## Pessoa padrão\n\n- `fulano` — quem usa o vault\n\n"
                     "## Fila\n\n- tamanho do lote: `15`\n- pular: `Bloco A` — não processar\n- Pular: `Bloco B`\n\n")
    assert regras["pessoa_padrao"] == "fulano"
    assert regras["fila"] == {"tamanho_lote": 15, "pular": ["Bloco A", "Bloco B"]}


def test_nota_de_regras_antiga_continua_lida():
    regras = _regras("")
    assert regras["pessoa_padrao"] is None
    assert regras["fila"] == {"tamanho_lote": None, "pular": []}
    assert regras["caminhos"]["indice"] == "Início.md"


def test_molde_nao_preenchido_e_valor_invalido_nao_valem():
    regras = _regras("## Pessoa padrão\n\n- `<valor do campo de pessoa>` — <quem é>\n\n"
                     "## Fila\n\n- tamanho do lote: `vinte`\n- pular: `<coleção>` — <motivo>\n\n")
    assert regras["pessoa_padrao"] is None
    assert regras["fila"] == {"tamanho_lote": None, "pular": []}


def test_molde_nao_declara_pessoa_nem_fila():
    sys.path.insert(0, GERENTE)
    from lib.regras import Regras
    with open(MOLDE, encoding="utf-8") as arquivo:
        texto = arquivo.read()
    assert "## Pessoa padrão" in texto and "## Fila" in texto
    regras = Regras(texto)
    assert regras.pessoa_padrao is None
    assert regras.fila == {"tamanho_lote": None, "pular": []}


if __name__ == "__main__":
    rodar_testes(globals())
