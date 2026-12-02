# Aprender com o uso

- "Isso eu queria ter visto antes": proponha a linha nova em `## Notas protegidas` (ou a parada que faltou) e grave depois do sim.
- "Isso não precisa perguntar", ou "é assim mesmo" para um achado: proponha a exceção com o texto exato que vai gravar em `## Exceções aprendidas` e só grave depois do sim. Uma exceção vale para um tipo de mudança num tipo de nota. Quando o achado tem `codigo`, escreva a exceção como `` - `<glob das notas>` `<codigo>` — <por quê> ``, que o script passa a calar.
- Alarme falso de dado sensível: com o usuário dizendo que não é sensível, grave `` - `<digital>` — <arquivo e motivo> `` em `## Liberações de dado sensível`. Binário que pode entrar no histórico: a mesma linha, com a `digital` do arquivo; se o usuário liberar uma pasta inteira de anexos, `` - `<pasta>/**` — <motivo> `` libera os binários dela (nunca um dado sensível num texto).
