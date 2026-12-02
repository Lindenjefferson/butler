"""inventario_claude.py: plugins por id com todos os escopos, skills soltas e MCPs, só pelo nome."""
import json
import os
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))

from inventario_claude import inventario  # noqa: E402


def _plugin(pasta, nome, versao, skills=(), mcp=None):
    raiz = os.path.join(pasta, "cache", nome, versao)
    for skill in skills:
        os.makedirs(os.path.join(raiz, "skills", skill))
        open(os.path.join(raiz, "skills", skill, "SKILL.md"), "w").close()
    os.makedirs(raiz, exist_ok=True)
    if mcp is not None:
        with open(os.path.join(raiz, ".mcp.json"), "w", encoding="utf-8") as arquivo:
            json.dump(mcp, arquivo)
    return raiz


def test_plugin_em_dois_escopos_vira_uma_entrada():
    with tempfile.TemporaryDirectory() as pasta:
        velho = _plugin(pasta, "x", "1.0.0", skills=["a"])
        novo = _plugin(pasta, "x", "1.0.1", skills=["a", "b"], mcp={"mcpServers": {"servidor": {"command": "x"}}})
        lista = [{"id": "x@m", "version": "1.0.0", "scope": "project", "enabled": True, "installPath": velho},
                 {"id": "x@m", "version": "1.0.1", "scope": "user", "enabled": True, "installPath": novo}]
        resultado = inventario(lista, os.path.join(pasta, "config"))
        assert len(resultado["plugins"]) == 1
        plugin = resultado["plugins"][0]
        assert [i["versao"] for i in plugin["instalacoes"]] == ["1.0.0", "1.0.1"]
        assert plugin["skills"] == ["a", "b"] and plugin["mcps"] == ["servidor"]


def test_skills_soltas_e_mcps_do_usuario_so_pelo_nome():
    with tempfile.TemporaryDirectory() as pasta:
        config = os.path.join(pasta, "config")
        os.makedirs(os.path.join(config, "skills", "minha-skill"))
        open(os.path.join(config, "skills", "minha-skill", "SKILL.md"), "w").close()
        os.makedirs(os.path.join(config, "skills", "sem-skill-md"))
        with open(os.path.join(config, ".claude.json"), "w", encoding="utf-8") as arquivo:
            json.dump({"mcpServers": {"outro": {"command": "npx", "env": {"TOKEN": "segredo-123"}}}}, arquivo)
        resultado = inventario([], config)
        assert resultado["skills_soltas"] == ["minha-skill"] and resultado["mcps"] == ["outro"]
        assert "segredo-123" not in json.dumps(resultado)


def test_pasta_que_nao_existe_nao_quebra():
    with tempfile.TemporaryDirectory() as pasta:
        lista = [{"id": "y@m", "version": "2", "scope": "user", "enabled": False,
                  "installPath": os.path.join(pasta, "sumiu")}]
        resultado = inventario(lista, os.path.join(pasta, "nada"))
        assert resultado["plugins"][0]["skills"] == [] and resultado["plugins"][0]["mcps"] == []
        assert resultado["skills_soltas"] == []


if __name__ == "__main__":
    test_plugin_em_dois_escopos_vira_uma_entrada()
    test_skills_soltas_e_mcps_do_usuario_so_pelo_nome()
    test_pasta_que_nao_existe_nao_quebra()
    print("ALL PASS")
