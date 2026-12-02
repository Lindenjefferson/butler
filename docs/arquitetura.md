# Arquitetura

Como as peças do plugin Butler se encaixam: hooks, o `butler.py` (o "gerente" que não depende de um modelo), a `lib/` que ele chama e o histórico git fora do vault.

## Diagrama

![Arquitetura do Butler](diagramas/arquitetura-visao-geral.svg)

Mostra o caminho de um pedido — sessão → hooks/skills → `butler.py` → `lib/` → histórico git e pasta de estado, os dois fora do vault — e os caminhos só-leitura da skill `consultar` e do agente `pesquisador`, que nunca passam pela trava (o agente nem tem ferramenta de escrita). Não detalha as demais skills (`triagem`, `garimpo`, `fila`, `explorar`, `preparar`, `atualizar`, `programas`, `projeto`, `redigir`, `ideia`, `pendencias`, `novidades`) além de onde entram no fluxo, nem os módulos de apoio da `lib/` (`notas.py`, `estado.py`).

A mesma imagem está no [README](../README.md#componentes), por isso o diagrama acompanha o código: a mudança que acrescenta, tira ou renomeia uma peça que ele mostra atualiza, no mesmo PR, a fonte [`arquitetura-visao-geral.diagrama.json`](diagramas/arquitetura-visao-geral.diagrama.json) e a imagem.

Para regerar: a skill `archify` finaliza a fonte (`finalize architecture <fonte> <saída.html> --repo-root . --quality showcase`, com a saída em `.archify/`, fora do git), e a imagem vem da exportação "SVG · Claro" do próprio visualizador. A Archify roda fora deste repositório: o candidato não é código do plugin.
