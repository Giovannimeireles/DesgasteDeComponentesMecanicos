# Desgaste de Componentes Mecânicos

Aplicativo web que **avisa quando uma peça vai chegar no limite de desgaste ou de alongamento**, usando medidas simples feitas em campo com paquímetro, trena, ultrassom ou calibrador de folga.

### 🔗 Abrir o app: **https://app.desgaste-componentes-mecanicos.workers.dev**

Funciona no navegador do celular e do computador. Não precisa instalar nada.

📘 [Guia de utilização em PDF](Como_Funciona/Guia_de_Utilizacao.pdf) · 📄 [Apresentação do app em PDF](Como_Funciona/Apresentacao_do_App.pdf) · 🧮 [Como a conta funciona, passo a passo](Como_Funciona/COMO_FUNCIONA.md) · 🧩 [Como criar outros apps a partir deste](Como_Funciona/MODELO_PARA_NOVOS_APPS.md)

| Lista de peças | Previsão da peça | Gráfico |
|---|---|---|
| ![Lista de peças com a situação de cada uma](Como_Funciona/img/tela_lista.png) | ![Tela da peça com a data para programar a troca](Como_Funciona/img/tela_peca.png) | ![Gráfico com medidas, previsão e pior caso](Como_Funciona/img/tela_grafico.png) |

## Para que serve

Muitos componentes não têm sensor: dente de engrenagem, corrente, rolete, martelo de britador, bucha, chapa de desgaste. Normalmente alguém mede, anota e troca "no olho". O app guarda essas medidas e responde a três perguntas:

1. **Até quando** programar a troca?
2. O desgaste está **constante, acelerando ou desacelerando**?
3. **Quando medir de novo?**

## Como usar

1. **Cadastre a peça:** nome, medida da peça nova e medida em que ela deve ser trocada (o limite).
2. **Registre as medidas:** data e valor. O ideal é ter **no mínimo 3 medidas** por peça.
3. **Siga a cor:**

| Cor | O que fazer |
|---|---|
| 🟢 **OK** | Meça de novo na data indicada |
| 🟠 **Trocar em breve** | Programe a troca e compre a peça |
| 🔴 **TROCAR JÁ** | Passou do limite ou falta muito pouco |
| ⚪ **Meça de novo** | Ainda faltam medidas para calcular |

Tudo o que é registrado fica salvo na internet e aparece em qualquer aparelho que abrir o link.

## A matemática por trás do app

A versão curta está aqui. A versão explicada, com figuras e um exemplo resolvido à mão, está em [Como_Funciona](Como_Funciona/COMO_FUNCIONA.md).

**1. Transformar medida em desgaste.** O desgaste $w$ é quanto a peça já andou da medida nova em direção ao limite. A mesma conta vale para peça que afina, folga que cresce e corrente que alonga.

```math
w = |\text{medida} - \text{nova}| \qquad\qquad L = |\text{limite} - \text{nova}|
```

A peça é nova quando $w = 0$ e chega no limite quando $w = L$.

**2. Encontrar a linha que melhor passa pelas medidas**, pelo método dos **mínimos quadrados**: entre todas as linhas possíveis, fica a que deixa a menor soma dos erros ao quadrado.

```math
w(t) = a + b\,t + c\,t^{\,p} \qquad\text{com } b \ge 0 \text{ e } c \ge 0
```

| Tendência | Valor de $c$ e $p$ | O que significa |
|---|---|---|
| **Reta** | $c = 0$ | gasta sempre no mesmo ritmo |
| **Acelerando** | $p = 2$ (ou 3) | gasta cada vez mais rápido |
| **Desacelerando** | $p = 1/2$ (ou 1/3) | gasta cada vez mais devagar |

![Os três formatos de desgaste](Como_Funciona/img/fig3_formatos.png)

**3. Decidir se é reta ou curva**, a partir de **3 medidas**. O app liga a primeira à última medida e vê quanto as do meio fogem dessa linha. Se fogem mais de 5% do desgaste já medido, e mais do que um erro normal de instrumento, é curva.

**4. Achar quando chega no limite.** O tempo previsto $t_f$ é aquele em que $w(t_f) = L$. O tempo restante é $t_f$ menos o tempo da última medida.

**5. Calcular o pior caso.** Previsão nenhuma é exata, então o app avisa pela data mais cedo entre três contas:

```math
T_{\text{pior}} = \min\left(\frac{T_{\text{previsto}}}{F},\ \ \frac{L - w}{\text{ritmo recente}},\ \ \frac{L - w}{\text{ritmo médio}}\right) \qquad F = \begin{cases}1{,}5 & \text{até 4 medidas}\\ 1{,}25 & \text{5 ou mais}\end{cases}
```

![Previsão e pior caso](Como_Funciona/img/fig5_pior_caso.png)

**Exemplo com números.** Peça nova com 100 mm, trocar em 50 mm. Medidas a cada 100 h: 100, 99, 96, 91, 84 e 75 mm. O app reconhece que o desgaste está acelerando e prevê o limite em **707 h** de uso. Uma reta simples diria 1.067 h, tarde demais.

### Dias ou horas?

| | Por dias | Por horas de uso |
|---|---|---|
| Conta | todos os dias, até com a máquina parada | só a máquina trabalhando |
| Melhor para | máquina que quase não para | máquina que para com frequência |
| Precisão | boa | **melhor** |

Por horas não é preciso ter horímetro. A **primeira medida vira a hora 0**, e depois basta informar quantas horas a máquina trabalhou desde a última medida.

## Limitações

Por transparência, o que o app **não** faz ou faz com restrições:

- **É uma estimativa.** O app projeta para o futuro o que as medidas mostraram até agora. O pior caso é uma margem de segurança, não uma garantia.
- **Depende da qualidade da medida.** Medir em pontos diferentes, com peça suja ou instrumento descalibrado muda a previsão.
- **Poucas medidas, pouca certeza.** Com 1 medida não há previsão (só uma estimativa pelo ritmo da peça anterior, se houver). Com 2, só dá para supor uma reta. Com 3 ou 4, um erro de medição pode parecer curva; com 5 ou mais, isso fica bem mais raro.
- **Não adivinha mudanças.** Se mudar a carga, o material, a velocidade ou a lubrificação, o ritmo muda. Meça de novo antes da data.
- **Não prevê quebra repentina,** como trinca, fadiga, travamento ou impacto.
- **O limite é informado por quem cadastra.** Se o valor estiver errado, o aviso também estará. Use o do fabricante ou o do plano de manutenção.
- **As regras de curva foram testadas com dados simulados e um caso de referência.** Elas devem ser revistas conforme aparecerem mais medidas de campo.
- **Não há login por pessoa.** Quem abre o link vê e edita a mesma lista. Não registre informação sigilosa.
- **Precisa de internet para salvar.** Os serviços de hospedagem são de terceiros, têm limite de uso diário e podem ter instabilidade. Baixe a planilha de tempos em tempos como cópia.

O app **apoia** a decisão. Ele não substitui a inspeção, a recomendação do fabricante, o plano de manutenção nem as regras de segurança. Antes de medir: máquina parada, bloqueada e etiquetada.

## Onde cada parte roda

| Parte | Serviço |
|---|---|
| Página e servidor | Cloudflare Workers |
| Banco de dados | Cloudflare D1 |
| Código-fonte | GitHub |

## O que tem neste repositório

```
app/index.html                tela, conta e gráfico (HTML e JavaScript, sem bibliotecas externas)
app/worker.js                 servidor: entrega a tela, guarda e devolve os dados
app/app-completo.js           os dois juntos num arquivo só (gerado, não edite)
testes/teste_motor.js         testes automáticos da conta de previsão
scripts/montar.mjs            gera o app-completo.js
scripts/figuras.py            gera as figuras da documentação
scripts/gerar_pdfs.py         gera os dois PDFs a partir das telas do app
Como_Funciona/                explicação da conta, guia em PDF e modelo para novos apps
Versão 1.0 (antiga)/          primeira versão, em Python, usada no terminal
```

## Testar no seu computador

Baixe o repositório (**Code › Download ZIP**) e abra `app/index.html` com dois cliques. Tudo funciona, mas os dados ficam só no seu computador. É o jeito seguro de experimentar mudanças.

Para conferir a conta depois de mexer nela: `node testes/teste_motor.js`.

---

**Sobre as previsões:** as datas mostradas são calculadas a partir das medidas que as pessoas registram. Quanto mais medidas, e mais bem feitas, mais confiável é a data. Use o resultado como apoio, junto com a avaliação de quem conhece a máquina.

Desenvolvido por **Giovanni Meireles**.
