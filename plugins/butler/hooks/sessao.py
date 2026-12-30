"""Hooks de sessão do Butler.

`sessao.py inicio` (SessionStart): numa pasta que é um vault do Butler (preparado nesta máquina, ou com a nota de
regras), roda o `aviso` do gerente, que grava as mudanças de fora quando a trava está livre, e devolve:
- ao usuário, a linha do aviso (`systemMessage`), que inclui quantos links quebrados o vault tem agora;
- à sessão, a mesma linha, o id da sessão e a regra de entrada: pedido que altera o vault passa pela skill
  `butler:gerente`; consulta não (`additionalContext`).
Fora de um vault do Butler, não imprime nada. Uma falha do aviso nunca impede a sessão de abrir: vira uma linha
dizendo que o Butler não respondeu.

`sessao.py fim` (SessionEnd): solta a trava que for desta sessão, no vault da pasta e nos outros vaults desta
máquina (a sessão pode ter escrito num vault de outra pasta). A trava de outra sessão fica.

`sessao.py guarda` (PreToolUse de Write, Edit, MultiEdit e NotebookEdit): confere a escrita num arquivo de um vault
do Butler (o vault é achado pelo caminho do arquivo, não pela pasta da sessão, com a mesma busca do `butler.py`).
- Nota de outro dono (`## Notas de outro dono` da nota de regras, ver lib/regras.py): nega sempre, com ou sem pedido,
  e diz por onde mudar.
- Sem pedido em andamento, ou com o pedido de outra sessão, nega (`deny`) e diz para começar pelo
  `butler:gerente`. Uma trava sem sessão (um `inicio` sem `--sessao`) não diz de quem é: não nega. Cada negação
  fica no diário (ver lib/diario.py), com o motivo e o arquivo.
- Com o pedido desta sessão, segue: fora a nota de outro dono, a guarda não confere o conteúdo da escrita. Nota protegida e perda de
  informação continuam sendo paradas da skill `butler:gerente`, pelo próprio julgamento dela.
Fora de um vault, ou com qualquer erro, não diz nada: a guarda nunca impede uma escrita fora do Butler.
Só as ferramentas do Claude passam por aqui: escritas pelo Bash (o `butler.py`, um `mv`), não.

Lê do stdin o JSON que o Claude Code manda aos hooks (`session_id`, `cwd`, `source`, `tool_name`, `tool_input`).
"""
import contextlib
import io
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "skills", "gerente"))

ENTRADA = ("Este é um vault do Butler. Todo pedido que altera o vault passa pela skill butler:gerente antes de "
           "qualquer escrita; consulta sobre o que há no vault é respondida direto (ou pela butler:consultar), sem o "
           "gerente. Id desta sessão para o --sessao do butler.py: {sessao}.")


def _ler_entrada():
    try:
        dados = json.loads(sys.stdin.read() or "{}")
        return dados if isinstance(dados, dict) else {}
    except ValueError:
        return {}


def _rodar(argv):
    import butler  # noqa: E402

    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        try:
            butler.main(argv)
        except SystemExit:
            pass
    try:
        return json.loads(buffer.getvalue() or "{}")
    except ValueError:
        return {}


def _imprimir(dados):
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(dados, ensure_ascii=False))


def inicio(entrada):
    pasta = entrada.get("cwd") or os.getcwd()
    sessao = entrada.get("session_id") or ""
    try:
        resposta = _rodar(["aviso", "--vault", pasta, "--sessao", sessao])
    except Exception as erro:  # o aviso nunca impede a sessão de abrir
        resposta = {"vault_do_butler": True, "linha": f"Butler: o aviso do início da sessão falhou ({erro})"}
    if not resposta.get("vault_do_butler"):
        return
    linha = resposta.get("linha") or "Butler: sem aviso"
    _imprimir({"systemMessage": linha,
               "hookSpecificOutput": {"hookEventName": "SessionStart",
                                      "additionalContext": linha + "\n" + ENTRADA.format(sessao=sessao or "?")}})


FERRAMENTAS = ("Write", "Edit", "MultiEdit", "NotebookEdit")
ENTRADA_GERENTE = ("Escrita no vault do Butler sem um pedido desta sessão em andamento. Correção ou acréscimo depois "
                   "do `fim` é pedido novo: rode o preâmbulo da skill butler:gerente (`inicio --sessao <id desta "
                   "sessão>`) antes de escrever.")


def _decisao(decisao, motivo):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decisao,
                                   "permissionDecisionReason": motivo}}


def _conferir_escrita(entrada):
    from lib import config, diario, regras, trava  # noqa: E402

    ferramenta = entrada.get("tool_name")
    dados = entrada.get("tool_input") or {}
    sessao = entrada.get("session_id")
    caminho = dados.get("file_path") or dados.get("notebook_path")
    if ferramenta not in FERRAMENTAS or not caminho or not sessao:
        return None
    absoluto = os.path.abspath(os.path.join(entrada.get("cwd") or os.getcwd(), caminho))
    vault = config.achar_vault(os.path.dirname(absoluto))
    if not vault:
        return None
    pasta = config.pasta_de_estado(vault)
    atual = trava.ler(pasta)

    relativo = os.path.relpath(absoluto, vault).replace(os.sep, "/")

    def negar(motivo):
        diario.registrar(pasta, quando=trava.agora(), evento="guarda_negou", motivo=motivo, sessao=sessao,
                         ferramenta=ferramenta, arquivo=relativo)

    dono = regras.de_outro_dono(vault, relativo, regras.ler(vault), dados.get("content"))
    if dono:
        negar("outro_dono")
        return _decisao("deny", f"{relativo} é de outro dono: {dono}. O Butler não escreve nesta nota; mude pela origem.")

    if atual is None or atual.get("corrompida") or str(atual.get("sessao", "")).startswith(trava.AVISO):
        negar("sem_pedido")
        return _decisao("deny", ENTRADA_GERENTE)
    dona = atual.get("sessao") or ""
    if dona and dona != sessao:
        negar("outra_sessao")
        return _decisao("deny", f"Outro pedido está em andamento neste vault ({atual.get('rotulo', '?')}), de outra "
                                "sessão. Pergunte ao usuário se espera ou para, como o preâmbulo do butler:gerente "
                                "manda; nunca force.")
    return None


def guarda(entrada):
    try:
        resposta = _conferir_escrita(entrada)
    except Exception:  # a guarda nunca impede uma escrita por erro dela mesma
        return
    if resposta:
        _imprimir(resposta)


def fim(entrada):
    sessao = entrada.get("session_id")
    if not sessao:
        return
    from lib import config  # noqa: E402

    # A sessão pode ter pegado a trava de um vault de outra pasta (com `--vault`): confere todos os desta máquina.
    for pasta in {entrada.get("cwd") or os.getcwd(), *config.ler()["vaults"]}:
        try:
            _rodar(["soltar-sessao", "--vault", pasta, "--sessao", sessao])
        except Exception:
            pass


if __name__ == "__main__":
    acao = sys.argv[1] if len(sys.argv) > 1 else ""
    dados = _ler_entrada()
    if acao == "inicio":
        inicio(dados)
    elif acao == "fim":
        fim(dados)
    elif acao == "guarda":
        guarda(dados)
