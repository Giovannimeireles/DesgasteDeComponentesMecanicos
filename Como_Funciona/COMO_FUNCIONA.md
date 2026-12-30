# Como o app funciona

Este texto explica, sem pressa, o que o app faz com as medidas. Não é preciso saber estatística. Quem quiser só usar o app pode ir direto ao [guia de utilização](Guia_de_Utilizacao.pdf).

**Neste texto:** [a ideia](#1-a-ideia-em-uma-figura) · [desgaste](#2-de-medida-para-desgaste) · [a melhor linha](#3-como-achar-a-melhor-linha) · [reta ou curva](#4-reta-ou-curva) · [a data](#5-quando-a-peça-chega-no-limite) · [o pior caso](#6-o-pior-caso) · [exemplo resolvido](#7-um-exemplo-do-começo-ao-fim) · [dias ou horas](#8-dias-ou-horas-de-uso) · [troca de peça](#9-quando-a-peça-é-trocada) · [cores](#10-o-que-define-a-cor) · [como ler o gráfico](#11-como-ler-o-gráfico) · [para quem vai mexer no código](#12-para-quem-vai-mexer-no-código)

---

## 1. A ideia em uma figura

![Medidas, tendência e limite](img/fig1_ideia.png)

Você mede a peça de vez em quando. O app liga os pontos, continua a linha para a frente e vê **em que dia ela encosta no limite**. O resto deste texto explica como fazer isso direito.

## 2. De medida para desgaste

Uma chapa **afina**. Uma folga **cresce**. Uma corrente **alonga**. Para usar a mesma conta em todos os casos, o app não trabalha com a medida, e sim com o **desgaste**: quanto a peça já andou desde que era nova.

> **desgaste (w)** = diferença entre a medida atual e a medida da peça nova<br>
> **caminho total (L)** = diferença entre o limite e a medida da peça nova

| Peça | Nova | Agora | Limite | Desgaste w | Caminho L | Vida gasta (w ÷ L) |
|---|---|---|---|---|---|---|
| Chapa | 30 mm | 27 mm | 24 mm | 3 mm | 6 mm | 50% |
| Folga de bucha | 0,2 mm | 0,5 mm | 0,8 mm | 0,3 mm | 0,6 mm | 50% |

As duas estão exatamente na metade da vida, mesmo com medidas tão diferentes.

**E a corrente?** Mede-se o comprimento de vários passos. O app transforma em porcentagem:

```math
\text{alongamento} = \frac{\text{comprimento medido} - \text{passos} \times \text{passo novo}}{\text{passos} \times \text{passo novo}} \times 100
```

Exemplo: 10 passos de 152,4 mm deveriam dar 1.524 mm. Se a trena mostra 1.554 mm, a corrente alongou 1,97%.

## 3. Como achar a melhor linha

Nenhuma medida é perfeita, então os pontos nunca caem certinhos em cima de uma linha. Qual linha usar? A que **erra menos**.

![Mínimos quadrados](img/fig2_minimos_quadrados.png)

Os traços laranja são os erros: a distância entre cada medida e a linha. O app eleva cada erro ao quadrado, para que erros grandes pesem mais, e soma tudo. A melhor linha é a que dá **a menor soma**. Esse método se chama **mínimos quadrados** e é o mesmo que o Excel usa na "linha de tendência".

```math
\text{soma dos erros} = \sum \left(w_{\text{medido}} - w_{\text{linha}}\right)^2
```

## 4. Reta ou curva?

Nem toda peça gasta no mesmo ritmo. Existem três comportamentos:

![Reta, acelerando e desacelerando](img/fig3_formatos.png)

- **Reta:** todo mês gasta a mesma coisa.
- **Acelerando:** gasta cada vez mais rápido. Acontece quando some a camada endurecida ou quando a folga começa a gerar impacto. É o mais perigoso, porque a reta avisa tarde demais.
- **Desacelerando:** gasta rápido no começo e depois acalma, como uma peça nova se assentando.

### Como o app decide

Com **3 medidas ou mais**, o app faz o que você faria com uma régua: liga a primeira à última e olha se as do meio ficam fora da linha. Essa distância é a **barriga**.

![A barriga da curva](img/fig8_barriga.png)

É curva quando a barriga passa nos dois testes:

1. é maior que **5% do desgaste** já medido;
2. é maior que um **erro normal de instrumento**: 1% do caminho L, no máximo 0,1 mm (em corrente, pelo menos 1 mm na trena).

Com 4 medidas ou mais há um terceiro teste: a curva precisa errar **bem menos** que a reta, no máximo 60% do erro dela. Se a última medida "melhorou", o app não aceita desaceleração, porque isso costuma ser erro de medição.

> **Por que no mínimo 3 medidas?** Por 2 pontos sempre passa uma reta, então é impossível saber se há curva. O terceiro ponto é o primeiro que pode revelar uma.

### A fórmula

As três tendências cabem em uma fórmula só:

```math
w(t) = a + b\,t + c\,t^{\,p}
```

- **t** é o tempo desde a primeira medida, em dias ou horas;
- **a** é o desgaste no começo da contagem;
- **b** é a parte constante do ritmo;
- **c** é a força da curva. Na reta, c = 0;
- **p** é o formato: 2 (ou 3) acelerando, 1/2 (ou 1/3) desacelerando.

O app só aceita b e c positivos ou zero. Isso garante que a linha **nunca volte para trás**, já que peça gasta não engorda sozinha.

## 5. Quando a peça chega no limite

Basta achar o tempo em que o desgaste da linha fica igual ao caminho total: **w(t) = L**. Na reta, isso é uma divisão:

```math
\text{tempo restante} = \frac{\text{o que falta gastar}}{\text{ritmo de desgaste}}
```

Se faltam 3 mm e a peça gasta 0,5 mm por mês, restam 6 meses. Na curva, o ritmo muda o tempo todo, então o app procura o ponto por tentativas, dividindo o intervalo ao meio até acertar.

A escolha da linha faz muita diferença:

![Reta e curva com as mesmas medidas](img/fig4_reta_curva.png)

Com as mesmas seis medidas, a reta avisaria 360 horas depois do momento certo.

## 6. O pior caso

Toda previsão tem erro. Por isso o app calcula duas datas:

- **Previsão:** o que deve acontecer se tudo continuar igual;
- **Pior caso:** a data mais cedo que faz sentido esperar. **É por ela que o app avisa.**

![Previsão e pior caso](img/fig5_pior_caso.png)

O pior caso é o **menor** destes três tempos:

| Conta | Por que existe |
|---|---|
| previsão ÷ 1,5 (até 4 medidas) ou ÷ 1,25 (5 ou mais) | poucas medidas pedem mais folga |
| o que falta ÷ **ritmo recente** | se a peça piorou agora, isso conta |
| o que falta ÷ **ritmo médio** | não confia que o desgaste vá acalmar |

A **faixa laranja** do gráfico é a área entre o pior caso e a previsão: a peça deve chegar no limite em algum ponto dali.

## 7. Um exemplo do começo ao fim

Peça nova: **100 mm**. Trocar em: **50 mm**. Três medidas:

| Horas de uso | Medida | Desgaste w |
|---|---|---|
| 0 | 100 mm | 0 |
| 100 | 99 mm | 1 |
| 200 | 96 mm | 4 |

**Passo 1, caminho total.** L = 100 − 50 = **50 mm**.

**Passo 2, é curva?** A linha reta entre a primeira e a última medida passaria por 2 mm de desgaste em 100 h. O medido foi 1 mm. Barriga = 2 − 1 = **1 mm**, ou 25% dos 4 mm já gastos. Passa de 5% e de 0,1 mm: **é curva, e está acelerando**.

**Passo 3, a linha.** Os mínimos quadrados dão a = 0, b = 0 e c = 0,0001, com p = 2:

```math
w(t) = 0{,}0001\,t^2
```

Conferindo: em 100 h dá 1 mm e em 200 h dá 4 mm. Certo.

**Passo 4, o limite.** Quando w chega a 50?

```math
0{,}0001\,t^2 = 50 \ \Rightarrow\ t = \sqrt{500\,000} \approx 707 \text{ h}
```

Já se passaram 200 h, então a **previsão** é de mais **507 h**.

**Passo 5, o pior caso.**

- previsão com folga: 507 ÷ 1,5 = **338 h** ← a menor
- ritmo recente: gastou 3 mm nas últimas 100 h; faltam 46 mm → 1.533 h
- ritmo médio: 4 mm em 200 h; faltam 46 mm → 2.300 h

O app mostra: *"Troque em até 338 h de uso"*. Repare que a conta pelo ritmo médio, que muita gente faria de cabeça, diria 2.300 h e a peça passaria do limite muito antes.

## 8. Dias ou horas de uso?

O desgaste só acontece com a máquina rodando. Se ela para muito, contar em dias distorce a linha:

![Dias e horas](img/fig7_dias_horas.png)

- **Por dias:** mais simples. Só pede a data. Bom para máquina que quase não para.
- **Por horas de uso:** mais preciso. Além da data, pede quantas horas a máquina trabalhou desde a última medida.

**Não é preciso ter horímetro.** A primeira medida é sempre a **hora 0**, não importa se a máquina tem 50 ou 50.000 horas. Nas seguintes, o app já sugere um número (dias × horas por dia que a máquina costuma rodar) e você só corrige se houve parada. Quem tem horímetro pode digitar a leitura anterior e a atual, e o app subtrai.

Para mostrar uma data, o app usa o ritmo da própria máquina. Se ela rodou 700 h em 50 dias, são 14 h por dia; então 280 h de uso são cerca de 20 dias.

## 9. Quando a peça é trocada

![Ciclos](img/fig6_ciclos.png)

Ao tocar em **Troquei a peça**, a contagem recomeça. As medidas antigas continuam guardadas, mas não entram na conta da peça nova. Enquanto a peça nova tem só uma medida, o app faz uma estimativa provisória pelo ritmo da anterior. Se a anterior gastava cada vez mais rápido, ele usa também a duração total prevista para ela, para não avisar tarde.

## 10. O que define a cor

| Cor | Quando aparece |
|---|---|
| 🔴 **TROCAR JÁ** | passou do limite; ou a previsão é de até 7 dias; ou o pior caso é de até 7 dias e metade da vida já se foi |
| 🟠 **Trocar em breve** | o pior caso é de até 30 dias; ou 80% da vida já se foi |
| 🟢 **OK** | nenhuma das anteriores |
| ⚪ **Meça de novo** | só há uma medida, ou passou da data de medir |

Se a peça ainda gastou menos de 5% do caminho, o app mostra "previsão inicial" e não muda a cor só pela data, porque é cedo para ter certeza.

**Próxima medida:** um quarto do tempo até o pior caso, entre 7 e 60 dias.

## 11. Como ler o gráfico

| No gráfico | Significa |
|---|---|
| Pontos azuis | as medidas que você registrou |
| Linha azul tracejada | a previsão |
| Linha laranja | o pior caso |
| Faixa laranja | onde a peça deve chegar no limite, entre o pior caso e a previsão |
| Linha vermelha | o limite de troca |
| Eixo de baixo | o tempo, em datas ou horas de uso |
| Eixo da esquerda | a medida, com a unidade |

Em **Detalhes técnicos** aparecem a equação com os números da peça, o ritmo de desgaste e o **R²**, que mede quanto a linha explica as medidas: 1 é encaixe perfeito, perto de 0 é nenhum. Com 3 medidas, uma curva quase sempre encaixa, então um R² alto ali não prova nada.

## 12. Para quem vai mexer no código

```
celular ou computador ──► app/worker.js (servidor) ──► banco de dados
                           entrega a tela, guarda e devolve os dados
```

Toda a tela, a conta e o gráfico ficam em `app/index.html`, em blocos com título. O servidor não faz conta.

| Quero mudar... | Onde |
|---|---|
| tipos de peça | `TIPOS` e `COMO_MEDIR`; e a lista `tipo` de `CAMPOS`, em `app/worker.js` |
| sensibilidade da curva, folgas do pior caso | `REGRA`, no começo do `MOTOR DE PREVISÃO` |
| prazos das cores (7 e 30 dias, 80%) | função `situacao` |
| cores da tela | variáveis no começo do `<style>` |
| exemplos | bloco `EXEMPLO` |

**Dados guardados**

- **Peça:** `id, nome, tipo, base ("dias" ou "horas"), h_dia, unidade, nominal, limite, passo, n_passos`
- **Medida:** `id, ativo_id, data, valor, horimetro (horas desde a hora 0), intervencao ("SIM" = peça trocada)`
- Apagar não destrói na hora: o registro ganha a marca `excluido_em` e deixa de aparecer.

**Depois de mudar:** abra `app/index.html` com dois cliques para testar, rode `node testes/teste_motor.js` e depois `node scripts/montar.mjs`.

Para criar outro app a partir deste, veja [MODELO_PARA_NOVOS_APPS.md](MODELO_PARA_NOVOS_APPS.md).
