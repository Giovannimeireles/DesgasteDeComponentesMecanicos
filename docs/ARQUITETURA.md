# Arquitetura e guia para alterações

Este documento é para quem vai **manter ou evoluir** o app. Não é preciso ser programador experiente:
a maioria das alterações é em um único arquivo.

## Como as peças se encaixam

```
paginas/*.py  (telas)  ──usa──►  desgaste/estado.py  ──►  desgaste/armazenamento.py  ──►  JSON local ou GitHub
      │                                   
      └──usa──►  desgaste/predicao.py  (cálculo, sem interface)  ──►  desgaste/graficos.py
```

- A **lógica de cálculo** (`desgaste/predicao.py`) não depende do Streamlit: pode ser testada e reaproveitada.
- As **telas** (`paginas/`) só montam a interface e chamam as funções.
- Os **dados** são um único JSON: `{"versao": 1, "ativos": [...], "medicoes": [...]}`.

### Formato dos dados

**Ativo**
```json
{"id": "a1b2c3d4e5", "tag": "EC-01", "nome": "Corrente do elevador", "area": "Moagem",
 "tipo": "alongamento_corrente", "unidade": "%", "nominal": 0.0, "limite": 3.0,
 "alerta_pct": 80, "dias_alerta": 30, "dias_critico": 7, "dias_antecedencia": 15, "horas_dia": 24,
 "passo_nominal": 152.4, "n_passos": 10, "observacoes": ""}
```

**Medição**
```json
{"id": "f6g7h8i9j0", "ativo_id": "a1b2c3d4e5", "data": "2026-12-20", "valor": 1.87,
 "tipo_registro": "medicao", "leituras": [1.71, 1.87, 1.64], "criterio": "Maior valor",
 "responsavel": "João", "observacao": "trecho marcado 1"}
```
`tipo_registro = "intervencao"` inicia um novo ciclo (troca, recuperação, instalação).

## Receitas de alteração

### Adicionar um novo tipo de componente
Abra `desgaste/tipos.py` e acrescente um `TipoDegradacao(...)` na lista `TIPOS`, copiando um existente.
O principal é `sentido`: `"diminui"` (espessura, diâmetro) ou `"aumenta"` (alongamento, folga).
Para mostrar um desenho no guia, crie o SVG em `desgaste/ilustracoes.py` e registre em `ILUSTRACOES_POR_TIPO`.

### Mudar os padrões de alerta (80% de vida, 30 dias, 7 dias, 15 dias de antecedência)
Os padrões estão em `paginas/ativos.py` (formulário) e em `desgaste/predicao.py` (função `analisar`).
Cada ativo também pode ter os próprios valores pela tela *Ativos → Ajustes de alerta*.

### Mudar a regra de escolha do modelo automático
`desgaste/predicao.py`, função `_melhor_ajuste`, e o dicionário `MIN_PONTOS_AUTO`.

### Mudar cores e visual
Tema: `.streamlit/config.toml`. Cartões, cabeçalho e cores de status: `desgaste/ui.py`.

### Criar uma nova tela
1. Crie `paginas/minha_tela.py`.
2. Registre em `app.py` dentro do dicionário `paginas` com `st.Page(...)`.

### Trocar o local de armazenamento
`desgaste/armazenamento.py`: crie uma classe com `ler()` e `escrever()` (como `RepositorioLocal`) e escolha-a em
`criar_repositorio()`. Ex.: banco SQL, SharePoint, Google Sheets.

## Antes de enviar uma alteração
```bash
pytest                 # todos os testes devem passar
streamlit run app.py   # confira a tela que você mexeu
```

## Como a previsão é calculada (resumo técnico)

1. As medições do ativo são ordenadas e divididas em **ciclos** a cada intervenção; só o ciclo atual entra no ajuste.
2. O tempo é medido em **dias desde o início do ciclo**.
3. Ajustes por mínimos quadrados:
   - linear `y = a + b·t` (≥ 2 pontos), com intervalo de confiança de 90% da reta (≥ 3 pontos, distribuição t);
   - quadrático `y = c₀ + c₁·t + c₂·t²` (≥ 4 pontos; no automático ≥ 6);
   - exponencial `|y − nominal| = A·e^(B·t)` (≥ 3 pontos afastados do nominal; no automático ≥ 5).
4. No modo automático, outro modelo substitui o linear apenas se tiver R² ajustado ≥ 0,90 **e** reduzir o erro
   não explicado (1 − R²aj) em pelo menos 40%.
5. A data limite é o primeiro instante após a última medição em que a curva cruza o limite (busca em grade + Brent).
6. Status: **Crítico** se o valor medido já passou do limite ou faltam ≤ `dias_critico`; **Atenção** se faltam
   ≤ `dias_alerta` ou a vida consumida ≥ `alerta_pct`; senão **Normal**.
7. Próxima medição sugerida: ¼ do tempo restante, limitado entre 7 e 60 dias.
