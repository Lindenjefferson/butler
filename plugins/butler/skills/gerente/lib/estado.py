"""O `estado.json`: o que o `situacao` e um leitor de fora veem do vault sem ler o terminal.

Fica na pasta de estado do vault (a do histórico, achada pela configuração da máquina), nunca dentro do vault. Não
guarda conteúdo de nota nem dado sensível: só caminhos, títulos e decisões. É regravado por
`preparar-historico`, `inicio`, `ponto`, `fim`, `aviso`, `desfazer`, `soltar-sessao` e `liberar-trava`, sempre por arquivo temporário e
`os.replace` (quem lê nunca vê o arquivo pela metade). O formato, versão 1:

    {
      "versao": 1,
      "gravado_em": "2026-11-07T08:00:00-03:00",
      "vault": "<caminho do vault>",
      "historico": {"ok": true, "motivo": null},
      "trava": null | {"pedido", "rotulo", "sessao", "inicio", "atualizado", "minutos_parada", "duvidas"?},
      "avisos": {
        "protegidas_com_remocao": ["Pasta/Nota.md"],
        "copias_conflito": ["Pasta/Nota (1).md"],
        "regras_mudaram": ["CLAUDE.md"],
        "fora_do_historico": [{"arquivo": "Inbox/Nota.md", "motivo": "dado sensível" | "binário" | "ilegível (...)" | "<erro do git>"}],
        "nomes_nfd": ["Pasta/Nota.md"]
      },
      "perguntas": [{"pergunta": "...", "proposta": "...", "nota": "Inbox/Nota.md", "desde": "2026-11-07"}],
      "ultimo_pedido": {
        "id", "rotulo", "inicio", "fim",
        "notas": [{"acao": "movida" | "criada" | "alterada" | "apagada" | "renomeada", "de": "...", "para": "..."}]
      }
    }

As `perguntas` do `fim` são as `duvidas` anotadas na trava durante o pedido, mais as do resumo, mais as de um
pedido anterior que ainda não foram respondidas: elas se acumulam de um `fim` para o outro (sem repetir a mesma
pergunta sobre a mesma nota) e saem da lista quando o resumo de um `fim` as traz em `respondidas`, ou quando a nota
que citam deixa de existir no vault (foi fichada, fundida, apagada ou renomeada). `desde` é a data local em que a
pergunta entrou (repetida, fica a mais velha); a de um estado antigo, sem `desde`, ganha a data do primeiro `fim`. A
pergunta com mais de `PRAZO_PERGUNTA_DIAS` dias sai da lista quando o `fim` consegue gravá-la como linha `[eu]` na
seção `## Itens` da nota de pendências; sem a nota, sem a seção, com a nota mudada sem ponto ou com dado sensível na
linha, continua na lista. Uma pergunta gravada como texto solto (de um resumo antigo ou mal formado) é lida como
`{"pergunta": "<texto>"}`; o item que não é texto nem objeto é descartado na leitura. Os `avisos` se acumulam do aviso do início da sessão até o `fim` do pedido seguinte, que os limpa depois de o pedido
os mostrar.

`trava.json` é a fonte da trava; aqui ela é uma cópia. Um leitor que precise da trava exata lê o `trava.json` ao lado.
Campos novos podem entrar sem subir a `versao`; renomear ou tirar um campo sobe a `versao`. `garimpo` e `colhidos`,
que só o painel lia, deixaram de ser gravados em `ultimo_pedido`; eram opcionais, e um arquivo antigo que os tenha
continua lido.
"""
import datetime
import json
import os
import time

ARQUIVO = "estado.json"
VERSAO = 1
PRAZO_PERGUNTA_DIAS = 7


def vencida(pergunta, hoje):
    """A pergunta tem `desde` legível e mais de PRAZO_PERGUNTA_DIAS dias em `hoje` (um datetime.date)."""
    try:
        return (hoje - datetime.date.fromisoformat(pergunta["desde"])).days > PRAZO_PERGUNTA_DIAS
    except (TypeError, KeyError, ValueError):
        return False


def pergunta(item):
    """A pergunta como objeto: o texto solto vira `{"pergunta": texto}`; o vazio ou de outro tipo dá None."""
    if isinstance(item, dict):
        return item
    if isinstance(item, str) and item.strip():
        return {"pergunta": item.strip()}
    return None


def perguntas(itens):
    """As perguntas de uma lista, todas como objeto (ver `pergunta`); o que não é lista dá []."""
    return [p for p in map(pergunta, itens) if p is not None] if isinstance(itens, list) else []


def ler(pasta):
    try:
        with open(os.path.join(pasta, ARQUIVO), encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except (OSError, ValueError):
        return {}
    if not isinstance(dados, dict):
        return {}
    if "perguntas" in dados:
        dados["perguntas"] = perguntas(dados["perguntas"])
    return dados


def gravar(pasta, **campos):
    """Mescla os campos no estado atual e grava. Devolve o estado gravado, ou None se não deu para gravar."""
    dados = ler(pasta)
    dados.update(campos)
    dados["versao"] = VERSAO
    dados["gravado_em"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    dados.setdefault("avisos", {})
    dados.setdefault("perguntas", [])
    try:
        os.makedirs(pasta, exist_ok=True)
        destino = os.path.join(pasta, ARQUIVO)
        temporario = destino + ".novo"
        with open(temporario, "w", encoding="utf-8", newline="\n") as arquivo:
            json.dump(dados, arquivo, ensure_ascii=False, indent=2)
            arquivo.write("\n")
        for tentativa in range(10):
            try:
                os.replace(temporario, destino)
                break
            except PermissionError:
                if tentativa == 9:
                    raise
                time.sleep(0.2)
    except OSError:
        return None
    return dados
