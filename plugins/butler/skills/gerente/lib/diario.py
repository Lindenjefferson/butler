"""Diário de pedidos, só de acréscimo, fora do vault.

O histórico git (`B pedidos`, `B mostrar`) registra o que virou nota. O que NÃO virou nota — a trava achada
ocupada, uma trava abandonada por prazo, um `fim` recusado por `sem_ponto` — não deixa rastro em lugar nenhum:
numa conversa sem ninguém olhando a resposta na hora (um serviço de pé), isso se perde. `diario.jsonl`, na pasta
de estado (fora do vault, nunca sincronizado), guarda uma linha JSON por evento, só de acréscimo:

    {"quando": "2026-11-13T10:00:00-03:00", "evento": "inicio" | "trava_ocupada" | "trava_abandonada_por_prazo" |
     "fim" | "fim_recusado_sem_ponto", "pedido", "rotulo", "sessao", ...os campos que fizerem sentido no evento}
    {"quando", "evento": "guarda_negou", "motivo": "sem_pedido" | "outra_sessao" | "outro_dono", "sessao",
     "ferramenta", "arquivo"}  (`arquivo` relativo ao vault, com `/`)
    {"quando", "evento": "erro_de_uso", "comando": <subcomando ou null>, "tipo": "argumentos" | "execucao",
     "opcoes": ["--token", ...]}  (só o nome das opções: nunca um valor nem a mensagem, que podem ter dado sensível)

Não é um histórico para desfazer (isso é o `historico.py`); é só para alguém conferir depois o que aconteceu sem
estar olhando. `resumo` conta o arquivo inteiro por tipo de evento. Gravar uma linha nunca derruba o pedido: um erro de disco aqui só é ignorado.
"""
import collections
import json
import os

ARQUIVO = "diario.jsonl"


def registrar(pasta, **campos):
    try:
        os.makedirs(pasta, exist_ok=True)
        with open(os.path.join(pasta, ARQUIVO), "a", encoding="utf-8", newline="\n") as arquivo:
            arquivo.write(json.dumps(campos, ensure_ascii=False) + "\n")
    except OSError:
        pass


def ler(pasta, limite=50):
    """Os últimos `limite` eventos (`None`: todos), do mais velho ao mais novo. Linha ilegível é pulada."""
    try:
        with open(os.path.join(pasta, ARQUIVO), encoding="utf-8") as arquivo:
            linhas = arquivo.readlines()
    except OSError:
        return []
    eventos = []
    for linha in linhas if limite is None else linhas[-limite:]:
        try:
            eventos.append(json.loads(linha))
        except ValueError:
            continue
    return eventos


def resumo(pasta):
    """Contagem do diário inteiro por evento; `detalhes` conta a negação por motivo e o erro de uso por comando."""
    eventos = [e for e in ler(pasta, limite=None) if isinstance(e, dict)]
    detalhes = {"guarda_negou": collections.Counter(), "erro_de_uso": collections.Counter()}
    for evento in eventos:
        if evento.get("evento") == "guarda_negou":
            detalhes["guarda_negou"][evento.get("motivo") or "?"] += 1
        elif evento.get("evento") == "erro_de_uso":
            detalhes["erro_de_uso"][evento.get("comando") or "?"] += 1
    return {"eventos": len(eventos), "desde": eventos[0].get("quando") if eventos else None,
            "ate": eventos[-1].get("quando") if eventos else None,
            "por_tipo": dict(collections.Counter(e.get("evento") for e in eventos)),
            "detalhes": {chave: dict(contagem) for chave, contagem in detalhes.items() if contagem}}
