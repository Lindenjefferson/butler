# Arquivar

Mover um projeto ou uma ideia para o arquivo ("arquiva o projeto X", "arquiva a ideia Y").

1. Preâmbulo do gerente. Leia no `CLAUDE.md` onde fica o arquivo e como arquivar (no método PARA, a pasta `Arquivo`, mantendo a subpasta).
2. Monte o plano e **mostre sempre antes**, porque move nota fora do Inbox:
   - a nota, e a subpasta dela quando houver, de onde para onde, mantendo a subpasta (`Projetos/X.md` vai para `Arquivo/Projetos/X.md`);
   - a troca da seção da nota na nota índice (sai das listas principais, entra na seção de arquivo);
   - numa ideia, o estágio passa a `arquivada`. Se o `type` dela está em `## Estágio pelo MCP` da nota de regras, o estágio mora num quadro: nunca grave `arquivada` no frontmatter. Antes de mover, ache o item com `itens_buscar` do MCP declarado (o `nota_vault` igual ao caminho da nota; ele casa por trecho) e diga no plano para qual status ele vai: o de `papel` `saida` em `quadro_obter` (mais de um: pergunte qual). Sem item no quadro, diga isso e só mova a nota.
3. Com o sim, mova trocando a pasta-pai do arquivo (`addParents` e `removeParents`), sem copiar nem recriar (os `[[links]]` só pelo nome continuam valendo; um link escrito com o caminho da pasta antiga se busca no vault e se corrige um por um), ajuste o índice e o estágio. O estágio que mora num quadro muda com `item_mudar_status`; se o servidor falhar, a nota fica movida e o resumo diz que o estágio não mudou. A pasta de onde a nota saiu fica vazia: tire-a se o `CLAUDE.md` mandar, como no passo 8 da triagem.
4. O repositório do projeto nunca é tocado.
