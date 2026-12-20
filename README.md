# ⚙️ Desgaste de Ativos

Aplicativo web que **prevê quando um componente vai atingir o limite de desgaste ou alongamento**, a partir de
medições manuais feitas em campo.

O mecânico ou inspetor mede a peça, digita o valor no celular, e o app mostra **quanto tempo falta**, **até quando
programar a troca** e **quando medir de novo**.

> 🔗 **Link do app:** _(preencher após a publicação — ver [docs/PUBLICAR.md](docs/PUBLICAR.md))_
>
> Este repositório guarda o **código-fonte** do app, para consulta e futuras modificações.
> Quem usa no dia a dia só precisa do link acima: abre no navegador do celular ou do computador, sem instalar nada.

| Início | Componente | Medir | Como medir |
|---|---|---|---|
| ![](docs/img/inicio.png) | ![](docs/img/componente.png) | ![](docs/img/medir.png) | ![](docs/img/como_medir.png) |

## O que o app faz

- **Tipos de medição:** espessura (dentes de engrenagem, liners, chapas, martelos), diâmetro (roletes, rolos, eixos),
  alongamento de corrente, curso do esticador de correia, folga (buchas, mancais) e qualquer outra medida com limite.
- **Guarda as medições:** uma medição já fica salva. A partir da segunda, aparece a previsão.
- **Trocas e recuperações** (ex.: solda) reiniciam a contagem, sem misturar com a peça anterior.
- **Corrente:** o mecânico digita o comprimento sobre N passos e o app calcula o alongamento em %.
- **Várias leituras** numa medição: o app registra o pior caso.
- **Cores simples:** 🟢 Em dia · 🟠 Programar troca · 🔴 Trocar já · ⚪ Aguardando medição.
- **Ajuda dentro do app:** passo a passo de uso e guia ilustrado de como medir cada tipo de componente.
- **Exporta para o Excel** a situação dos componentes e todas as medições.
- **Exemplo de demonstração** com dados fictícios (não mistura com os dados reais).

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
