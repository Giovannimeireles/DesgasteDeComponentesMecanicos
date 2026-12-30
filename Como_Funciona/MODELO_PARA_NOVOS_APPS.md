# Como usar este projeto para criar outros apps

Este projeto serve de **molde** para qualquer app do tipo *"anoto um número em campo, ele fica salvo e o app me diz algo útil"*.
Exemplos: temperatura de mancal, vibração, vazamento de óleo, consumo de graxa, nível de tanque, checklist de inspeção.

## O que já vem pronto

| Peça pronta | Para que serve | Onde está |
|---|---|---|
| Tela única para celular | lista, abre um item, registra um valor | `app/index.html` |
| Servidor com 3 comandos | ler, salvar e excluir | `app/worker.js` |
| Banco de dados flexível | guarda cada registro como texto JSON; campo novo não exige mudar o banco | `app/worker.js` |
| Gráfico com eixos, legenda e limite | desenhado pelo próprio app, sem biblioteca externa | bloco `GRÁFICO` de `app/index.html` |
| Motor de previsão | recebe tempos e valores, devolve quando chega no limite | bloco `MOTOR DE PREVISÃO` de `app/index.html` |
| Exemplos fictícios | demonstrar sem mexer nos dados reais | bloco `EXEMPLO` de `app/index.html` |
| Testes automáticos da conta | conferir se nada quebrou depois de uma mudança | `testes/teste_motor.js` |
| Montagem em um arquivo só | junta tela e servidor para publicar | `scripts/montar.mjs` |

## Passo a passo

1. **Copie o repositório.** No GitHub, botão verde **Code › Download ZIP**, ou **Fork** se você tiver conta.
2. **Abra `app/index.html` com dois cliques.** O app funciona direto no navegador, sem internet e sem servidor. Nesse modo os dados ficam só no seu computador, ideal para testar.
3. **Troque o que você mede.** No bloco `TIPOS`, cada linha é um tipo de medida:
   ```js
   temperatura: {nome:'Temperatura', un:'°C', sentido:1, ex:'Mancal, motor, redutor'},
   ```
   `sentido: 1` quer dizer que o valor **sobe** até o limite; `-1`, que **desce**; `0`, que pode ser qualquer um dos dois.

   Acrescente o nome do tipo novo (aqui, `temperatura`) também na lista `tipo` do bloco `CAMPOS`, em `app/worker.js`. Sem isso, o servidor recusa a peça.
4. **Troque os textos de ajuda** no bloco `COMO_MEDIR` e as cores no começo do `<style>`.
5. **Troque a conta, se precisar.** Se o novo app não prevê nada (um checklist, por exemplo), basta não chamar o motor.
6. **Junte tudo:** `node scripts/montar.mjs` cria `app/app-completo.js`.
7. **Publique.** Qualquer serviço que rode JavaScript no servidor e tenha um banco SQL serve. Este app usa Cloudflare Workers e D1.

## Como as partes conversam

```
 celular ou computador            servidor                    banco de dados
 ┌───────────────────┐   pede    ┌───────────────┐   busca   ┌──────────────┐
 │  app/index.html   │ ────────► │ app/worker.js │ ────────► │ peças        │
 │  tela, conta,     │ ◄──────── │ só guarda e   │ ◄──────── │ medidas      │
 │  gráfico          │  devolve  │ devolve       │  devolve  │              │
 └───────────────────┘           └───────────────┘           └──────────────┘
```

| Comando | O que faz |
|---|---|
| `GET /api/dados` | devolve tudo: `{ativos: [...], medicoes: [...]}` |
| `POST /api/salvar` com `{aba, obj}` | cria ou atualiza um registro (`aba` = `Ativos` ou `Medicoes`) |
| `POST /api/excluir` com `{aba, id}` | manda um registro para a lixeira (some da tela, mas não é destruído) |
| `GET /api/saude` | diz se o app e o banco estão no ar |

## Reaproveitar só a conta, em Python

Um resumo da conta do app, em poucas linhas, para usar em planilhas, notebooks ou outros sistemas:

```python
import numpy as np

def prever(tempo, valor, nova, limite):
    """Versão resumida da conta do app. Devolve (tendência, tempo em que chega no limite)."""
    t = np.array(tempo, float) - tempo[0]
    w, L = np.abs(np.array(valor, float) - nova), abs(limite - nova)
    barriga = (w[0] + (w[-1] - w[0]) * t / t[-1] - w)[1:-1]          # quanto o meio foge da reta
    maior = max(barriga, key=abs) if len(barriga) else 0
    eh_curva = abs(maior) > max(0.05 * abs(w[-1] - w[0]), min(0.1, 0.01 * L))
    p = 1 if not eh_curva else (2 if maior > 0 else 0.5)
    colunas = [np.ones_like(t), t] + ([t**p] if eh_curva else [])
    k = np.linalg.lstsq(np.column_stack(colunas), w, rcond=None)[0]  # mínimos quadrados
    f = lambda x: k[0] + k[1] * x + (k[2] * x**p if eh_curva else 0)
    x = np.linspace(t[-1], t[-1] * 50, 200_000)
    chegou = x[f(x) >= L]
    nome = {1: "reta", 2: "acelerando", 0.5: "desacelerando"}[p]
    return nome, (float(chegou[0]) if len(chegou) else None)

print(prever([0, 100, 200, 300, 400, 500], [100, 99, 96, 91, 84, 75], nova=100, limite=50))
# ('acelerando', 707...)
```

## Dicas de quem já fez

- **Uma tarefa por tela.** Se o mecânico precisa ler um manual para registrar um número, a tela está complicada.
- **Recursos extras ficam em botões secundários**, nunca na frente do que se usa todo dia.
- **Sempre mostre a unidade** (mm, %, h) no campo e no gráfico.
- **Teste com dados fictícios** antes de colocar dados reais.
- **Faça cópias:** baixe a planilha de tempos em tempos.
