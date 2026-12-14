# Aprender com o uso
<!-- acesso: aprender -->
<!-- /acesso -->

- "Isso eu queria ter visto antes": proponha a linha nova em `## Notas protegidas` (ou a parada que faltou)<!-- so-plugin --> e grave depois do sim<!-- /so-plugin -->.
- "Isso não precisa perguntar", ou "é assim mesmo" para um achado: proponha a exceção com o texto exato que vai gravar em `## Exceções aprendidas`<!-- so-plugin --> e só grave depois do sim<!-- /so-plugin -->. Uma exceção vale para um tipo de mudança num tipo de nota.<!-- so-plugin --> Quando o achado tem `codigo`, escreva a exceção como `` - `<glob das notas>` `<codigo>` — <por quê> ``, que o script passa a calar.<!-- /so-plugin -->
<!-- acesso: liberar_sensivel -->
- Alarme falso de dado sensível: com o usuário dizendo que não é sensível, grave `` - `<digital>` — <arquivo e motivo> `` em `## Liberações de dado sensível`. Binário que pode entrar no histórico: a mesma linha, com a `digital` do arquivo; se o usuário liberar uma pasta inteira de anexos, `` - `<pasta>/**` — <motivo> `` libera os binários dela (nunca um dado sensível num texto).
<!-- /acesso -->
- Jeito de conduzir ou de mostrar que o usuário pedir para as próximas vezes ("quero o plano assim", "não precisa perguntar isso de novo", "mostra sempre a árvore completa"): proponha a linha exata <!-- so-plugin -->e grave <!-- /so-plugin -->em `## Preferências`<!-- so-plugin --> depois do sim (crie a seção se a nota de regras não a tiver)<!-- /so-plugin -->. Nunca na memória do Claude, que é de uma conta e de uma máquina: o que vale para o vault mora no vault. Se o pedido for uma regra do vault (pasta, frontmatter), ela é do `CLAUDE.md`, também com o sim. Preferência muda o jeito, nunca dispensa uma parada da seção 4 do gerente.
- "O que dá para melhorar pelo nosso uso?", "baseado no uso de hoje…": <!-- acesso: so_no_pc -->é leitura, sem preâmbulo. Rode `B diario --resumo` e `B pedidos` e responda com o que se repetiu (negações da guarda, erros de uso por comando, `fim` recusado).<!-- /acesso --> Não implemente nada: mudar o plugin é pedido à parte, fora do vault.
