"""Inventário das ferramentas do Claude Code: plugins, skills e MCPs, só pelo nome.

Uso: python inventario_claude.py <arquivo com a saída de "claude plugin list --json"> [--config PASTA]

`--config` vale `CLAUDE_CONFIG_DIR` ou `~/.claude`. Imprime um JSON com:
- `plugins`: uma entrada por `id`, em ordem alfabética, com `instalacoes` (versão, escopo e se está ativo, uma por
  escopo), as `skills` (subpastas de `skills/` com `SKILL.md`) e os `mcps` (de `.mcp.json` e do `mcpServers` do
  `plugin.json`), lidos na instalação de versão mais alta;
- `skills_soltas`: as skills da pasta de configuração, fora de plugin;
- `mcps`: os MCPs do usuário (`mcpServers` do `.claude.json` da pasta de configuração, ou de `~/.claude.json`).

Só lê. Só nomes saem: nunca comando, URL, `env` ou cabeçalho de um MCP, que guardam tokens. Pasta ou arquivo que
não existe ou não dá para ler vira lista vazia.
"""
import json
import os
import re
import sys


def _json(caminho):
    try:
        with open(caminho, encoding="utf-8-sig") as arquivo:
            dados = json.load(arquivo)
    except (OSError, ValueError):
        return {}
    return dados if isinstance(dados, dict) else {}


def _skills(pasta):
    try:
        nomes = os.listdir(pasta)
    except OSError:
        return []
    return sorted(n for n in nomes if os.path.isfile(os.path.join(pasta, n, "SKILL.md")))


def _nomes_mcp(dados):
    servidores = dados.get("mcpServers", dados)
    return list(servidores) if isinstance(servidores, dict) else []


def _versao(texto):
    return tuple(int(parte) for parte in re.findall(r"\d+", str(texto or "")))


def inventario(plugins, pasta_config):
    por_id = {}
    for item in plugins:
        if isinstance(item, dict) and item.get("id"):
            por_id.setdefault(item["id"], []).append(item)
    saida = []
    for ident in sorted(por_id):
        itens = sorted(por_id[ident], key=lambda i: (_versao(i.get("version")), str(i.get("scope"))))
        raiz = str(itens[-1].get("installPath") or "")
        manifesto = _json(os.path.join(raiz, ".claude-plugin", "plugin.json")).get("mcpServers")
        mcps = set(_nomes_mcp(_json(os.path.join(raiz, ".mcp.json"))))
        mcps |= set(manifesto) if isinstance(manifesto, dict) else set()
        saida.append({"id": ident,
                      "instalacoes": [{"versao": i.get("version"), "escopo": i.get("scope"),
                                       "ativo": i.get("enabled")} for i in itens],
                      "skills": _skills(os.path.join(raiz, "skills")) if raiz else [],
                      "mcps": sorted(mcps)})
    usuario = next((c for c in (os.path.join(pasta_config, ".claude.json"),
                                os.path.join(os.path.expanduser("~"), ".claude.json")) if os.path.isfile(c)), None)
    servidores = _json(usuario).get("mcpServers") if usuario else None
    return {"plugins": saida, "skills_soltas": _skills(os.path.join(pasta_config, "skills")),
            "mcps": sorted(servidores) if isinstance(servidores, dict) else []}


if __name__ == "__main__":
    argumentos = sys.argv[1:]
    config = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    if "--config" in argumentos[:-1]:
        posicao = argumentos.index("--config")
        config = argumentos[posicao + 1]
        del argumentos[posicao:posicao + 2]
    with open(argumentos[0], encoding="utf-8-sig") as arquivo:
        lista = json.load(arquivo)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(inventario(lista if isinstance(lista, list) else [], config), ensure_ascii=False, indent=2))
