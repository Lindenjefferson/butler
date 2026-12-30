"""Notas de outro dono e destinos pelo MCP: o que a nota de regras declara e o que os subcomandos respeitam."""
from apoio import REGRAS, Ambiente, nota, rodar_testes

from lib import regras as regras_mod

OUTRO_DONO = """## Notas de outro dono

- `<pasta>/*.md` — <molde>
- `Listas/*.md` — cópia do site; mude pelo MCP
- propriedade: `quadro` — cópia do site
- propriedade: `<campo>` — <molde>

"""


def _regras(secao=""):
    return regras_mod.Regras(REGRAS + "\n" + secao)


def _ambiente(secao=OUTRO_DONO):
    amb = Ambiente()
    amb.escrever("Sistema/Regras do Butler.md", REGRAS.replace("## Caminhos", secao + "## Caminhos"))
    return amb


def test_outro_dono_por_glob():
    amb = _ambiente()
    try:
        regras = regras_mod.ler(amb.vault)
        assert regras_mod.de_outro_dono(amb.vault, "Listas/Passeios.md", regras) == "cópia do site; mude pelo MCP"
        assert regras_mod.de_outro_dono(amb.vault, "Listas/Sub/X.md", regras) is None
        assert regras_mod.de_outro_dono(amb.vault, "Notas/X.md", regras) is None
        assert regras_mod.de_outro_dono(amb.vault, "Listas/Passeios.md", None) is None
    finally:
        amb.fechar()


def test_outro_dono_por_propriedade():
    amb = _ambiente()
    try:
        amb.escrever("Viagens/Lista.md", nota("Lista", extra="quadro: viagens\n"))
        amb.escrever("Viagens/Vazia.md", nota("Vazia", extra="quadro:\n"))
        amb.escrever("Viagens/Comum.md", nota("Comum"))
        regras = regras_mod.ler(amb.vault)
        assert regras_mod.de_outro_dono(amb.vault, "Viagens/Lista.md", regras) == "cópia do site"
        assert regras_mod.de_outro_dono(amb.vault, "Viagens/Vazia.md", regras) is None
        assert regras_mod.de_outro_dono(amb.vault, "Viagens/Comum.md", regras) is None
    finally:
        amb.fechar()


def test_propriedade_vale_no_disco_e_no_texto_novo():
    amb = _ambiente()
    try:
        amb.escrever("Viagens/Lista.md", nota("Lista", extra="quadro: viagens\n"))
        regras = regras_mod.ler(amb.vault)
        com, sem = nota("Nova", extra="quadro: x\n"), nota("Lista")
        assert regras_mod.de_outro_dono(amb.vault, "Viagens/Nova.md", regras, com) == "cópia do site"
        assert regras_mod.de_outro_dono(amb.vault, "Viagens/Lista.md", regras, sem) == "cópia do site"
    finally:
        amb.fechar()


def test_destino_mcp():
    ler = regras_mod.destino_mcp
    assert ler("mcp site › lazer › Restaurantes") == {"servidor": "site", "quadro": "lazer", "secao": "Restaurantes"}
    assert ler("mcp site > receitas") == {"servidor": "site", "quadro": "receitas", "secao": None}
    assert ler("mcp site›receitas") == {"servidor": "site", "quadro": "receitas", "secao": None}
    for valor in ("Listas/X.md", "mcp <servidor> › <quadro>", "mcp site", "mcp site › ", "mcp a › b › c › d"):
        assert ler(valor) is None, valor


def test_estagio_mcp():
    regras = _regras("## Estágio pelo MCP\n\n- ideia: `mcp site › ideias` — o quadro\n- <type>: `mcp <servidor> › <quadro>`\n")
    assert regras.estagio_mcp == {"ideia": {"servidor": "site", "quadro": "ideias", "secao": None}}


def test_pessoa_mcp():
    regras = _regras("## Pessoa no MCP\n\n- `casal` → `casal`\n- `alexsilva` -> `alex`\n- `alexsilva` → `outro`\n"
                     "- `<valor da nota>` → `<de_quem>`\n")
    assert regras.pessoa_mcp == {"casal": "casal", "alexsilva": "alex"}


def test_nota_de_regras_antiga_continua_legivel():
    lidas = _regras().como_dict()
    assert (lidas["outro_dono"], lidas["outro_dono_propriedades"]) == ([], [])
    assert (lidas["fichar_mcp"], lidas["estagio_mcp"], lidas["pessoa_mcp"]) == ({}, {}, {})


def test_situacao_traz_as_notas_de_outro_dono():
    amb = _ambiente()
    try:
        amb.preparar()
        regras = amb.rodar("situacao")["regras"]
        assert regras["outro_dono"] == [{"glob": "Listas/*.md", "explicacao": "cópia do site; mude pelo MCP"}]
        assert regras["outro_dono_propriedades"] == [{"propriedade": "quadro", "explicacao": "cópia do site"}]
    finally:
        amb.fechar()


if __name__ == "__main__":
    rodar_testes(globals())
