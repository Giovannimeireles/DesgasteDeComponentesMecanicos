# ⚙️ Desgaste de Ativos

Aplicativo web que **prevê quando um componente vai atingir o limite de desgaste ou alongamento**, a partir de
medições manuais feitas em campo.

O mecânico ou inspetor mede a peça, digita o valor no celular, e o app mostra **quanto tempo falta**, **até quando
programar a troca** e **quando medir de novo**.

> 🔗 **Link do app: https://desgaste-ativos.giovanni-meireles.workers.dev**
>
> Este repositório guarda o **código-fonte** do app, para consulta e futuras modificações.
> Quem usa no dia a dia só precisa do link acima: abre no navegador do celular ou do computador, sem instalar nada.

| Lista de peças | Medir | Como medir |
|---|---|---|
| ![](docs/img/lista.png) | ![](docs/img/medir.png) | ![](docs/img/como_medir.png) |

## Como funciona para quem usa

1. Abre o link e vê a **lista de peças**, cada uma com uma cor e uma palavra: 🟢 **OK** · 🟠 **Trocar em breve** · 🔴 **TROCAR JÁ** · ⚪ **Meça de novo**.
2. **Toca na peça**: aparece a previsão numa frase e o **gráfico** (assim que houver 2 medidas).
3. Informa a **data da medida** (sempre obrigatória), o **horímetro** (se a peça conta horas) e a **medida**, e toca em **Salvar**.

Tudo numa tela só. Dentro de cada peça, links discretos: **Como medir?** (ilustração do método), **Troquei a peça**
(pede a data da troca e recomeça a contagem), **Ver medidas** (histórico, com opção de apagar uma medida errada) e **Editar**.

**Tempo da previsão — escolhido por peça no cadastro, e sempre mostrado na tela:**
- **Dias corridos** (calendário): conta também os dias com a máquina parada. Para equipamento que roda quase sempre.
- **Horas de operação** (horímetro): máquina parada não conta. Para equipamento que roda por turno ou para com frequência.
  O app mostra *"Faltam 3.284 h de operação, cerca de 06/06/2027 se a máquina continuar rodando ~18 h por dia"*.

- Tipos: espessura, diâmetro, corrente (o mecânico digita o comprimento de 10 passos e o app calcula o alongamento),
  folga e qualquer outra medida com limite.
- Uma medida já fica salva; a partir da segunda, aparece a previsão.
- **Baixar planilha (Excel)** no rodapé: todas as peças e medidas para os gestores.
- Exemplo com dados fictícios para apresentação: abra o link com `?exemplo` no final.

## Onde fica hospedado

| Parte | Serviço | Custo |
|---|---|---|
| Site + servidor | Cloudflare Workers | Gratuito (sem "hibernar", abre na hora) |
| Banco de dados | Cloudflare D1 | Gratuito (com backup automático de 7 dias) |
| Código-fonte | GitHub (este repositório) | Gratuito |

Opcional: um **código de acesso** para a equipe, configurado no painel do Cloudflare.

## Estrutura

```
app/index.html               tela do app (HTML + JavaScript, sem bibliotecas externas)
app/worker.js                servidor: entrega a tela e guarda os dados no banco D1
publicar/worker-completo.js  os dois juntos num arquivo só, para colar no painel do Cloudflare
scripts/montar.mjs           gera o arquivo acima depois de qualquer alteração
wrangler.toml                configuração para publicar pelo terminal (opcional)
docs/PUBLICAR.md             como publicar e atualizar
docs/COMO_FUNCIONA.md        como o cálculo funciona e onde mexer para alterar o app
legado/                      primeira versão (script Python de terminal)
```

## Testar sem internet

Abra `app/index.html` direto no navegador (duplo clique). Funciona igual, mas os dados ficam salvos só naquele
computador — bom para testar alterações.

---

> As previsões são estimativas estatísticas baseadas nas medições informadas. Elas apoiam, mas não substituem, o
> julgamento técnico, as recomendações do fabricante e o plano de manutenção.

Desenvolvido por **Giovanni Meireles**.
