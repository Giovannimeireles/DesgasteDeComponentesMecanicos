# Como funciona e onde mexer

## Peças do sistema
```
Celular / PC  ──►  app/worker.js (Cloudflare)  ──►  banco D1
                     │  entrega app/index.html
                     └─ API: /api/dados · /api/salvar · /api/excluir
```
Toda a lógica (cálculo, telas, gráfico) está em `app/index.html`, em JavaScript puro, organizada em blocos
com títulos (`TIPOS`, `MOTOR DE PREVISÃO`, `GRÁFICO`, `TELA: ...`). O servidor só guarda e devolve os dados.

## Dados
**Componente (ativo):** `id, tag, nome, local, tipo, unidade, nominal, limite, passo, n_passos, antecedencia, alerta_pct, obs`
**Medição:** `id, ativo_id, data (AAAA-MM-DD), valor, intervencao ("SIM" = troca/recuperação), leituras, responsavel, obs`

No banco, cada registro é guardado como JSON numa coluna `dados`: um campo novo não exige mudar o banco.

## Como a previsão é calculada
1. As medições do componente são ordenadas por data e divididas em **ciclos**: cada troca/recuperação começa um ciclo.
   Só o ciclo atual entra na conta.
2. Ajuste por **mínimos quadrados** de uma reta (valor × dias). Com 6 ou mais medições, uma curva de 2º grau é usada
   se explicar os dados claramente melhor (R² ajustado ≥ 0,90 e erro 40% menor).
3. **Data limite** = quando a curva cruza o limite. **Faixa provável** = intervalo de confiança de 90% da reta
   (a partir de 3 medições).
4. Com só 1 medição depois de uma troca, usa o ritmo do ciclo anterior.
5. **Situação:** Trocar já (limite atingido ou ≤ 7 dias) · Programar troca (≤ 30 dias, ou ≤ antecedência, ou vida
   consumida ≥ alerta) · Em dia · Aguardando medição.
6. **Próxima medição:** ¼ do tempo restante, entre 7 e 60 dias.
7. **Várias leituras:** registra a menor (grandezas que diminuem) ou a maior (que aumentam).

## Receitas
| Quero... | Onde |
|---|---|
| Novo tipo de componente | `TIPOS` e `COMO_MEDIR` em `app/index.html` |
| Mudar prazos de "Trocar já" / "Programar troca" | função `analisar` em `app/index.html` |
| Mudar cores | variáveis no início do `<style>` (`--acc`, `--ok`, `--at`, `--cr`) |
| Trocar ilustrações | objeto `SVG` em `app/index.html` (desenhos SVG) |
| Exigir código de acesso | variável `CODIGO_ACESSO` no Cloudflare (ver PUBLICAR.md) |

Depois de alterar: `node scripts/montar.mjs` e publicar (ver PUBLICAR.md). Para testar antes, abra
`app/index.html` direto no navegador.
