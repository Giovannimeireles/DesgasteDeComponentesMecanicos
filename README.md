# ⚙️ Desgaste de Ativos

**Aplicativo web para prever quando um componente mecânico vai atingir o limite de desgaste ou alongamento,
a partir de medições manuais feitas em campo.**

O técnico mede a peça na inspeção (espessura de dente, alongamento de corrente, diâmetro de rolete, folga de bucha...),
lança o valor no app, e o app traça a curva de tendência e informa **quando o limite será atingido**,
**até quando programar a intervenção** e **quando fazer a próxima medição**.

Ele foi feito para componentes que **não têm monitoramento preditivo instrumentado**: a inspeção manual de rotina vira
uma previsão de troca.

| Painel geral | Análise preditiva |
|---|---|
| ![Painel](docs/img/painel.png) | ![Análise](docs/img/analise.png) |

---

## O que o app faz

- **6 tipos de degradação** (e fácil adicionar outros):
  | Tipo | A medida... | Exemplos |
  |---|---|---|
  | Desgaste de espessura | diminui | dentes de engrenagem, liners de moinho, chapas de chute, martelos de britador |
  | Desgaste de diâmetro | diminui | roletes, rolos de prensa, eixos, polias |
  | Alongamento de corrente | aumenta (%) | elevador de canecas, redler, correntes de transmissão |
  | Curso do esticador (alongamento de correia) | aumenta | correias transportadoras |
  | Aumento de folga | aumenta | buchas, mancais de deslizamento, backlash |
  | Outro (aumenta / diminui) | — | qualquer grandeza medida com unidade própria |
- **Armazena tudo**: fez uma medição hoje e ainda não tem outra? Ela fica salva. Na próxima inspeção você lança o novo
  valor e a previsão aparece.
- **Ciclos de vida**: marque trocas e recuperações (ex.: solda) como *Intervenção* e o app recomeça a contagem
  sem misturar com a peça anterior. Com só 1 ponto no ciclo novo, usa a taxa do ciclo anterior como estimativa.
- **Três modelos de tendência**: linear, quadrático e exponencial, com seleção automática pelo R² ajustado.
- **Faixa de confiança de 90%** da data prevista (otimista × pessimista).
- **Status por ativo**: Normal / Atenção / Crítico, com prazos configuráveis.
- **Calculadoras de campo**: alongamento de corrente a partir do comprimento sobre N passos; diâmetro a partir
  da circunferência; várias leituras por medição (usa o pior caso ou a média).
- **Painel geral** com filtros, vida consumida de cada ativo e agenda de ações (medir / programar).
- **Simulação** de recuperação/troca: "se eu recuperar hoje, quanto dura?"
- **Exportação** para Excel, relatório por ativo, gráfico interativo em HTML e backup JSON.
- **Importação** de medições a partir de planilha (planilha de campo para imprimir já vem pronta).
- **Manual de uso** e **guia de medição em campo** com ilustrações (paquímetro de dente, ultrassom, corrente,
  fita Pi, calibrador de lâminas, esticador) e regras de segurança (LOTO).

![Guia de campo](docs/img/guia_campo.png)

---

## Como usar (resumo)

1. **Ativos** → cadastre o componente: TAG, tipo, valor nominal (novo) e limite de condenação.
2. **Meça em campo** seguindo o *Guia de medição em campo* do app.
3. **Registrar medição** → lance o valor (uma ou várias leituras separadas por `;`).
4. **Análise preditiva** → veja a curva, a data prevista e até quando programar a intervenção.

O passo a passo completo, com ilustrações, está dentro do próprio app (menu **Ajuda**).

---

## Rodar no seu computador

Pré-requisito: [Python 3.10+](https://www.python.org/downloads/).

```bash
git clone https://github.com/Giovannimeireles/DesgasteDeAtivos.git
cd DesgasteDeAtivos
pip install -r requirements.txt
streamlit run app.py
```

O navegador abre em `http://localhost:8501`. Localmente, os dados ficam em `dados/banco_desgaste.json`.

## Publicar na internet (grátis)

O app é publicado no **Streamlit Community Cloud** (gratuito, atualiza sozinho a cada alteração no GitHub) e os dados
ficam num **repositório GitHub privado** (gratuito, com histórico de todas as alterações).

👉 Passo a passo completo em **[docs/DEPLOY.md](docs/DEPLOY.md)**.

---

## Estrutura do projeto

```
DesgasteDeAtivos/
├── app.py                    # ponto de entrada: menu e navegação
├── paginas/                  # uma tela do app por arquivo
│   ├── painel.py             #   visão geral de todos os ativos
│   ├── medicoes.py           #   registrar / corrigir medições
│   ├── analise.py            #   gráfico de tendência e previsão
│   ├── ativos.py             #   cadastro de ativos
│   ├── como_usar.py          #   manual do app
│   ├── guia_campo.py         #   guia de medição com ilustrações
│   └── dados.py              #   backup, Excel, importação
├── desgaste/                 # lógica (independente da interface)
│   ├── tipos.py              #   tipos de degradação e calculadoras
│   ├── predicao.py           #   ajuste de curvas e cálculo da data limite
│   ├── armazenamento.py      #   salvar em arquivo local ou no GitHub
│   ├── estado.py             #   cache e ligação com as telas
│   ├── graficos.py           #   gráficos Plotly
│   ├── ilustracoes.py        #   desenhos SVG
│   ├── exemplo.py            #   dados fictícios de demonstração
│   └── ui.py                 #   estilo e formatação pt-BR
├── tests/                    # testes automáticos (pytest)
├── docs/                     # DEPLOY.md, ARQUITETURA.md, imagens
├── legado/                   # primeira versão (script de terminal)
├── .streamlit/config.toml    # tema visual
└── requirements.txt          # dependências
```

Quer alterar alguma coisa (novo tipo de componente, regras de alerta, textos)? Veja
**[docs/ARQUITETURA.md](docs/ARQUITETURA.md)** — explica onde mexer em cada caso.

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

## Histórico de versões

- **v2.0.0** — app web completo: múltiplos tipos de degradação, armazenamento persistente, ciclos de intervenção,
  três modelos de tendência com faixa de confiança, painel, guias ilustrados, Excel e backup.
- **v1.0.0** — script de terminal para desgaste de dente de engrenagem (preservado em `legado/`).

---

> ⚠️ As previsões são estimativas estatísticas baseadas nas medições informadas. Elas apoiam, mas não substituem,
> o julgamento técnico, as recomendações do fabricante e o plano de manutenção da unidade.

Desenvolvido por **Giovanni Meireles**.
