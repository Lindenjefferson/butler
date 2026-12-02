---
name: programas
description: Atualiza dois inventários da máquina em que a sessão está, num vault do Butler, o de programas (a nota e o JSON do winget, no Windows) e o das ferramentas do Claude Code (plugins, skills e MCPs). Use quando o usuário pedir "atualiza os programas", "o que mudou nos programas instalados", "atualiza o inventário do Claude Code", "lista as skills e plugins instalados", "quais MCPs eu tenho?", ou depois de instalar ou desinstalar um programa, um plugin ou uma skill.
---

# Inventários da máquina

Cada inventário é um Lote do `butler:gerente` (preâmbulo, paradas, pontos e resumo vêm de lá; `B` é o comando de lá).

## Programas (winget)

Só existe no Windows, porque depende do `winget`.

### Antes

1. A regra das notas de programas está no `CLAUDE.md` do vault (formato da linha, nomes das fontes, seções na ordem, o que fica de fora, o JSON, o que fazer com programa desinstalado). Leia inteira: esta skill não repete nenhuma regra dela.
2. **Só roda na máquina inventariada:** a nota certa é a do computador desta sessão (o nome da máquina está na nota, no título ou no `source`). Se não houver nota para esta máquina, criar uma é pedido à parte: pergunte.
3. A nota é protegida e de formato rígido.
4. Preâmbulo do gerente. Numa máquina sem histórico (um notebook, por exemplo), o modo é o de mostrar antes.

### Levantar

1. `winget export -o <arquivo temporário> --include-versions --accept-source-agreements` numa pasta temporária, nunca por cima do JSON do vault. Se o winget não existir ou o export falhar, pare: diga o erro em uma linha e não mude a nota nem o JSON. Um levantamento só pelo registro do Windows deixaria o JSON sem a fonte de reinstalação.
2. `sh "${CLAUDE_PLUGIN_ROOT}/hooks/python.sh" "${CLAUDE_PLUGIN_ROOT}/skills/programas/comparar_winget.py" "<JSON do vault>" "<export novo>"` devolve `novos`, `sumidos` e `versao_mudou`.
3. O export só vê o que o winget conhece. Para o resto (instalado pelo site, sem instalador, da loja), rode o `auditar-programas.ps1` da skill `programas-sem-uso`, se ela existir nesta máquina: o `programas.csv` traz as chaves Uninstall e os programas portáteis, e a seção da Store do `programas.txt` traz os apps da loja. O UAC que ele pede serve só às datas de uso; recusado, o levantamento continua valendo. Sem essa skill, use o registro do Windows (chaves Uninstall), `Get-AppxPackage` e as pastas de programas portáteis.
4. **Um `sumido` não quer dizer desinstalado:** o export deixa de fora o programa cuja versão instalada não está no catálogo. Confira se ele ainda está na máquina antes de tratar como desinstalado.

### Aplicar

- **Programa novo:** entra no fim da seção certa, com a fonte que de fato reinstala o programa nesta máquina. Só acréscimo: segue direto.
- **Seção ou fonte que você não sabe decidir:** pergunta no fim, com o que você faria.
- **Programa desinstalado, troca de fonte ou troca de versão registrada:** é troca numa nota protegida. Mostre as diferenças antes, todas juntas, e só aplique com o sim. O desinstalado vai para a seção de não instalados com a explicação que a regra pede; a linha nunca é apagada.
- **O JSON:** o export novo substitui o do vault, mas um programa fora do catálogo continua no JSON com a entrada anterior e a versão corrigida à mão, como a regra manda. Toda entrada que estava no JSON antigo e sumiu do novo é mostrada junto com as diferenças da nota.
- Atualize o `updated` e o `source` da nota.
- `B ponto` com a nota e o JSON.

### Resumo

No formato do gerente: os programas que entraram, os que foram para não instalados, as fontes e versões trocadas, as entradas do JSON mantidas à mão e o que ficou como pergunta.

## Ferramentas do Claude Code

Vale em qualquer sistema.

1. A regra da nota (onde fica, o formato da linha) é a do `CLAUDE.md` do vault. Sem regra, pergunte uma vez onde a nota fica, use o formato abaixo e proponha gravar a regra no `CLAUDE.md`, com o sim.
2. `claude plugin list --json > <arquivo temporário>`, fora do vault. Depois `sh "${CLAUDE_PLUGIN_ROOT}/hooks/python.sh" "${CLAUDE_PLUGIN_ROOT}/skills/programas/inventario_claude.py" "<arquivo temporário>"`, que devolve `plugins` (com as instalações por escopo, as skills e os MCPs de cada um), `skills_soltas` e `mcps`.
3. O script só vê o que está em arquivo. `claude mcp list` mostra também os conectores da conta e os MCPs do projeto: acrescente os nomes que faltarem, marcados como conector ou projeto. Só o nome: nunca copie comando, URL com chave, `env` ou cabeçalho.
4. Compare com a nota. Item novo entra direto. Item que saiu (desinstalado) ou versão trocada: se a nota for protegida, mostre as diferenças juntas e aplique com o sim; se não for, aplique e liste no resumo.
5. Atualize o `updated` e o `source`, `B ponto` com a nota, e o resumo no formato do gerente: o que entrou, o que saiu, as versões trocadas e o plugin instalado em mais de um escopo com versões diferentes.

Formato sem regra no vault, uma linha por item, em ordem alfabética:

    ## Plugins
    - `<id>` — <versão> (<escopo>) — skills: <a, b> — MCP: <x>
    ## Skills soltas
    - `<nome>`
    ## MCPs
    - `<nome>` — <usuário, projeto ou conector>
