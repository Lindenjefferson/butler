# Como é um pedido

O caminho de um pedido do começo ao resumo, para quem chega pelo [README](../README.md) e ainda não leu o [`gerente`](../plugins/butler/skills/gerente/SKILL.md), que é a fonte de cada passo.

## 1. Preparar o vault (uma vez por máquina)

Na pasta do vault, com o plugin instalado, você digita:

> prepara este vault

(ou `/butler:preparar`). O `preparar` cria o histórico git fora do vault (por padrão em `%LOCALAPPDATA%\Butler\<vault>-<código>`), grava a primeira foto do vault, cria `Sistema/Regras do Butler.md` com as notas que ele sugere proteger e a nota de pendências, e propõe as mudanças no `CLAUDE.md` do vault. Nada no `CLAUDE.md` muda sem o seu sim.

Num computador novo, o mesmo pedido cria um histórico novo para aquela máquina: o vault chega pelo sincronizador, o histórico não.

## 2. Abrir uma sessão

Ao abrir o Claude Code na pasta do vault, o hook do início da sessão diz em uma linha que este é um vault do Butler e o que mudou desde a última vez (por exemplo, "Butler: Inbox com 4 notas · 2 pendências · 3 arquivo(s) mudaram por fora · cópia de conflito nova: Casa/Geladeira (1).md · histórico ok"). Fora de um vault do Butler, ele fica calado.

## 3. Pedir

> tria o Inbox

O `gerente` mede o pedido. Uma pergunta ("o que eu sei sobre o carro?") é respondida direto. Uma anotação é feita e dita em uma linha. A triagem tem o próprio modo, com plano, descrito na [`triagem`](../plugins/butler/skills/triagem/SKILL.md).

## 4. O plano do primeiro grupo

A triagem lê as notas do Inbox, numera todas e mostra as primeiras, até 10, sem mexer em nada:

> **Grupo 1 de 2** (notas 1 a 10 de 14)
>
> ### 1 - Furadeira nova
> - **Status:** ✅ move — ferramenta da casa
> - **Resumo:** furadeira de impacto comprada para a reforma.
> - **Destino:** `Casa/Ferramentas/Furadeira nova.md`
>
> ### 2 - Receita de pão
> - **Status:** ❓ precisa de você — é sua ou do casal? Eu poria "casal".
> - **Resumo:** pão de fermentação natural.
> - **Destino:** `Casa/Receitas/Receita de pão.md`
>
> ### 3 - Vídeo sobre produtividade
> - **Status:** 🗑️ descarte recomendado — o garimpo deu veredito "não"
> - ...
>
> **Recomendação de descarte:** 3 — veredito "não". É só recomendação: descarto apenas as que você citar.
>
> Responda **ok** para aplicar o que está com ✅, ou diga o que muda.

## 5. O "ok" e o grupo aplicado

> ok, a 2 é do casal, descarta a 3

Um "ok" puro aplica só as ✅. Descarte, união de notas e item com ❓ só entram quando você os cita: a recomendação do Butler nunca vale como aprovação.

Com a resposta, o grupo vira um pedido próprio. Antes de tocar em qualquer nota, o preâmbulo:

- pega a trava, para que outra sessão (ou o painel) não escreva no vault ao mesmo tempo;
- grava num ponto próprio tudo o que mudou por fora, para que o desfazer nunca leve junto uma edição sua no Obsidian;
- avisa em uma linha se uma nota protegida perdeu dados por fora, se há cópia de conflito, se um arquivo tem cara de dado sensível.

Depois, nota por nota, a `triagem` confere a nota contra as regras do vault, move, completa o frontmatter e o "Veja também", atualiza o índice e grava um ponto de retorno só daquela nota. O que você não respondeu fica no Inbox.

## 6. O resumo e o grupo seguinte

Cada grupo termina no mesmo formato:

- **O que mudou**, nota por nota: de onde para onde, o que foi completado;
- **O que ficou esperando você**;
- **Como desfazer**: "diga *desfaz a triagem do Inbox, grupo 1*".

Na mesma resposta vem o plano do grupo seguinte, até a lista acabar ou você dizer "para". Se você mudar de assunto sem responder uma dúvida, ela vira uma linha da nota de pendências, e "ficou algo pendente?" a traz de volta.

Quem pede "tria o Inbox sem confirmar" (ou grava isso em `## Preferências`) tem a triagem direta: todas as notas de uma vez, sem plano, com as dúvidas juntas no fim.

## 7. Desfazer, se precisar

> desfaz a última triagem

O `gerente` acha o pedido no histórico e tira só o que ele mudou. Se depois você editou outro trecho de uma das notas, essa edição fica; se editou o mesmo trecho, ele mostra as duas versões e pergunta.

> volta a nota do carro como estava ontem

Se ninguém mexeu na nota depois daquela data, volta direto. Se mexeu, mostra a diferença e o que se perderia, e só aplica depois do seu sim.

## 8. Aprender

Se o resumo mostrar algo que você queria ter visto antes, diga isso: o Butler propõe uma linha nova em "Notas protegidas". Se uma pergunta for desnecessária, "isso não precisa perguntar" vira uma exceção. Um jeito de conduzir que você quer sempre ("quero o plano assim") vira uma linha em "Preferências". As três só entram na nota de regras depois do seu sim, e você pode editá-las no Obsidian quando quiser.
