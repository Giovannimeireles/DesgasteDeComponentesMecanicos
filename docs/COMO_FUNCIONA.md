# Como funciona e onde mexer

## Peças do sistema
```
Celular / PC  ──►  app/worker.js (Cloudflare)  ──►  banco D1
                     │  entrega app/index.html
                     └─ API: /api/dados · /api/salvar · /api/excluir
```
Toda a lógica (cálculo, tela, gráfico) está em `app/index.html`, em JavaScript puro, organizada em blocos
com títulos (`TIPOS`, `MOTOR DE PREVISÃO`, `GRÁFICO`, `TELA ÚNICA`). O servidor só guarda e devolve os dados.

Princípio da interface: **uma tela só** — lista de peças → toca na peça → digita a medida → salva. Qualquer recurso
novo deve ficar escondido atrás de um link dentro da peça, nunca na frente do mecânico.

## Dados
**Peça (ativo):** `id, nome, tipo, base ("dias" ou "horas"), unidade, nominal, limite, passo, n_passos` (opcionais: `antecedencia` = 15 dias, `alerta_pct` = 80%)
**Medida:** `id, ativo_id, data (AAAA-MM-DD), horimetro (h, só na base horas), valor, intervencao ("SIM" = peça trocada), leituras`

No banco, cada registro é guardado como JSON numa coluna `dados`: um campo novo não exige mudar o banco.

## Como a previsão é calculada
1. As medições do componente são ordenadas por data e divididas em **ciclos**: cada troca/recuperação começa um ciclo.
   Só o ciclo atual entra na conta.
2. Eixo do tempo: **dias corridos** desde o início do ciclo ou **horas de operação** (horímetro − horímetro inicial),
   conforme a base da peça. Na base horas, a data aproximada vem do ritmo de uso medido
   (horas rodadas ÷ dias corridos entre a primeira e a última medida do ciclo).
   Ajuste por **mínimos quadrados** de uma reta (valor × tempo). Com 4 ou mais medidas, uma curva de 2º grau é usada
   se for claramente melhor (R² ajustado ≥ 0,90 e erro não explicado 40% menor) **e** passar na trava de segurança:
   a curva precisa continuar desgastando até chegar ao limite (sem "virar") e não pode prever o limite em menos de
   20% do tempo previsto pela reta. Caso contrário, fica a reta. A tela mostra qual foi usada ("Tendência: ...").
3. **Data limite** = quando a curva cruza o limite. **Faixa provável** = intervalo de confiança de 90% da reta
   (a partir de 3 medições).
4. Com só 1 medição depois de uma troca, usa o ritmo do ciclo anterior.
5. **Situação:** TROCAR JÁ (limite atingido ou ≤ 7 dias) · Trocar em breve (≤ 30 dias ou vida consumida ≥ 80%) ·
   OK · Meça de novo (só 1 medida).
6. **Próxima medição:** ¼ do tempo restante, entre 7 e 60 dias.

## Receitas
| Quero... | Onde |
|---|---|
| Novo tipo de peça | `TIPOS` e `COMO_MEDIR` em `app/index.html` |
| Mudar prazos de "TROCAR JÁ" / "Trocar em breve" | função `analisar` em `app/index.html` |
| Mudar cores | variáveis no início do `<style>` (`--acc`, `--ok`, `--at`, `--cr`) |
| Trocar ilustrações | objeto `SVG` em `app/index.html` (desenhos SVG) |
| Exigir código de acesso | variável `CODIGO_ACESSO` no Cloudflare (ver PUBLICAR.md) |

Depois de alterar: `node scripts/montar.mjs` e publicar (ver PUBLICAR.md). Para testar antes, abra
`app/index.html` direto no navegador.
