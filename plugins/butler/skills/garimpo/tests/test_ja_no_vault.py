"""ja_no_vault.py: repetidos pelo frontmatter e pelo registro de links."""
import json
import os
import subprocess
import sys
import tempfile

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "ja_no_vault.py")

REGISTRO = """# Registro

| Código | Status | Destino (nota) | Registrado em |
|---|---|---|---|
| DeSo2rNMgBr | triado | Painel da Vida | 2026-11-04 |
| Codigo | Status | cabeçalho sem acento | x |
"""


def rodar(vault, *args):
    saida = subprocess.run([sys.executable, "-I", SCRIPT, vault, *args], capture_output=True, check=True)
    return json.loads(saida.stdout.decode("utf-8"))


def test_registro_e_frontmatter():
    with tempfile.TemporaryDirectory() as vault:
        os.makedirs(os.path.join(vault, "Sistema"))
        with open(os.path.join(vault, "Sistema", "Registro.md"), "w", encoding="utf-8") as arquivo:
            arquivo.write(REGISTRO)
        with open(os.path.join(vault, "Nota.md"), "w", encoding="utf-8") as arquivo:
            arquivo.write("---\nsource: \"https://youtu.be/abc123\"\n---\n# Nota\n")
        resultado = rodar(vault, "--registro", "Sistema/Registro.md", "https://www.instagram.com/reels/DeSo2rNMgBr/?igsh=1",
                          "https://www.youtube.com/watch?v=abc123", "https://www.instagram.com/p/desO2rnmgbr/")
        assert resultado[0]["registro"] == {"status": "triado", "destino": "Painel da Vida"}
        assert resultado[1]["notas"] == ["Nota.md"] and "registro" not in resultado[1]
        assert "registro" not in resultado[2], "maiúsculas contam no código"
        sem = rodar(vault, "https://www.instagram.com/reel/DeSo2rNMgBr/")
        assert "registro" not in sem[0]


def test_nota_com_bom():
    with tempfile.TemporaryDirectory() as vault:
        with open(os.path.join(vault, "Nota.md"), "w", encoding="utf-8") as arquivo:
            arquivo.write(chr(0xFEFF) + "---\nsource: \"https://youtu.be/abc123\"\n---\n# Nota\n")
        assert rodar(vault, "https://www.youtube.com/watch?v=abc123")[0]["notas"] == ["Nota.md"]


def test_url_no_corpo_de_uma_lista_para_fichar():
    with tempfile.TemporaryDirectory() as vault:
        os.makedirs(os.path.join(vault, "Lazer"))
        with open(os.path.join(vault, "Lazer", "Filmes.md"), "w", encoding="utf-8") as arquivo:
            arquivo.write("---\ntitle: Filmes\n---\n# Filmes\n\n- **Filme B**: indicado. [canal](https://youtu.be/xyz789)\n")
        with open(os.path.join(vault, "Outra.md"), "w", encoding="utf-8") as arquivo:
            arquivo.write("# Outra\n\nCitei https://youtu.be/xyz789 no texto.\n")
        com = rodar(vault, "--lista", "Lazer/Filmes.md", "--lista", "Viagens/<destino>.md",
                    "https://www.youtube.com/watch?v=xyz789")
        assert com[0]["notas"] == ["Lazer/Filmes.md"], com
        assert rodar(vault, "https://www.youtube.com/watch?v=xyz789")[0]["notas"] == []


def test_lista_que_e_destino_mcp_nao_atrapalha():
    with tempfile.TemporaryDirectory() as vault:
        os.makedirs(os.path.join(vault, "Listas"))
        with open(os.path.join(vault, "Listas", "X.md"), "w", encoding="utf-8") as arquivo:
            arquivo.write("# X\n\n- [a](https://exemplo.com/a)\n")
        saida = rodar(vault, "--lista", "mcp site › lazer", "--lista", "Listas/X.md", "https://exemplo.com/a")
        assert saida == [{"url": "https://exemplo.com/a", "chave": "exemplo.com/a", "notas": ["Listas/X.md"]}], saida


def test_registro_com_coluna_leitura():
    with tempfile.TemporaryDirectory() as vault:
        os.makedirs(os.path.join(vault, "Sistema"))
        with open(os.path.join(vault, "Sistema", "Registro.md"), "w", encoding="utf-8") as arquivo:
            arquivo.write("| Código | Status | Destino (nota) | Registrado em | Leitura |\n|---|---|---|---|---|\n"
                          "| AbCdE12345x | no Inbox | Nota A | 2026-01-01 | post, chrome |\n"
                          "| FgHiJ67890y | triado | Nota B | 2026-01-01 |\n")
        resultado = rodar(vault, "--registro", "Sistema/Registro.md", "https://www.instagram.com/p/AbCdE12345x/",
                          "https://www.instagram.com/reel/FgHiJ67890y/")
        assert resultado[0]["registro"] == {"status": "no Inbox", "destino": "Nota A", "leitura": "post, chrome"}
        assert resultado[1]["registro"] == {"status": "triado", "destino": "Nota B"}


def test_nome_de_ferramenta_no_vault_e_no_registro():
    with tempfile.TemporaryDirectory() as vault:
        os.makedirs(os.path.join(vault, "Sistema"))
        os.makedirs(os.path.join(vault, "Ferramentas"))
        with open(os.path.join(vault, "Sistema", "Registro.md"), "w", encoding="utf-8") as arquivo:
            arquivo.write("| Código | Status | Destino (nota) | Registrado em |\n|---|---|---|---|\n"
                          "| AbCdE12345x | descartado | Ômegatool (descartada) | 2026-01-01 |\n")
        with open(os.path.join(vault, "Ferramentas", "Lista.md"), "w", encoding="utf-8") as arquivo:
            arquivo.write("# Lista\n\n- **Zetaflux**: editor de fluxos.\n")
        with open(os.path.join(vault, "Outra.md"), "w", encoding="utf-8") as arquivo:
            arquivo.write("# Outra\n\nZetafluxos não é a mesma coisa.\n")
        resultado = rodar(vault, "--registro", "Sistema/Registro.md", "--nome", "Zetaflux", "--nome", "omegatool")
        assert resultado[0] == {"nome": "Zetaflux", "notas": ["Ferramentas/Lista.md"], "registro": [],
                                "descartado": False}, resultado
        assert resultado[1] == {"nome": "omegatool", "notas": [],
                                "registro": [{"codigo": "AbCdE12345x", "status": "descartado",
                                              "destino": "Ômegatool (descartada)"}],
                                "descartado": True}, resultado


if __name__ == "__main__":
    test_registro_e_frontmatter()
    test_nota_com_bom()
    test_url_no_corpo_de_uma_lista_para_fichar()
    test_registro_com_coluna_leitura()
    test_nome_de_ferramenta_no_vault_e_no_registro()
    print("ALL PASS")
