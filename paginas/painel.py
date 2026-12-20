"""Painel geral: situação de todos os ativos."""

from datetime import date

import pandas as pd
import streamlit as st

from desgaste import estado, exemplo
from desgaste.armazenamento import mesclar
from desgaste.graficos import grafico_vida_ativos
from desgaste.predicao import STATUS_ATENCAO, STATUS_CRITICO, STATUS_NORMAL, STATUS_SEM_DADOS
from desgaste.tipos import obter_tipo
from desgaste.ui import CORES_STATUS, ICONES_STATUS, cabecalho, cartao, data_br, num

cabecalho("Painel de desgaste dos ativos",
          "Situação de cada componente monitorado, previsão de atingir o limite e próximas ações.")

hoje = date.today()
analises = estado.analisar_todos(hoje)

if not analises:
    st.info("Nenhum ativo cadastrado ainda. Comece cadastrando um componente ou carregue dados de exemplo "
            "para conhecer o app.", icon="👋")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.page_link("paginas/ativos.py", label="Cadastrar meu primeiro ativo", icon=":material/add_circle:")
    with c2:
        st.page_link("paginas/como_usar.py", label="Ler o passo a passo", icon=":material/menu_book:")
    with c3:
        if st.button("Carregar dados de exemplo", icon=":material/science:"):
            if estado.salvar(lambda d: mesclar(d, exemplo.gerar()), "Carrega dados de exemplo"):
                st.rerun()
    st.stop()

# ---------------------------------------------------------------- indicadores
contagem = {s: 0 for s in (STATUS_NORMAL, STATUS_ATENCAO, STATUS_CRITICO, STATUS_SEM_DADOS)}
for _, r in analises:
    contagem[r.status] = contagem.get(r.status, 0) + 1
prox_30 = sum(1 for _, r in analises if r.data_programar and (r.data_programar - hoje).days <= 30)
med_atrasadas = sum(1 for _, r in analises if r.proxima_medicao and r.proxima_medicao < hoje)

c = st.columns(5)
with c[0]:
    cartao("Ativos monitorados", str(len(analises)), f"{len(estado.medicoes())} medições registradas")
with c[1]:
    cartao("Críticos", str(contagem[STATUS_CRITICO]), "agir imediatamente", CORES_STATUS[STATUS_CRITICO])
with c[2]:
    cartao("Em atenção", str(contagem[STATUS_ATENCAO]), "programar intervenção", CORES_STATUS[STATUS_ATENCAO])
with c[3]:
    cartao("Intervenções ≤ 30 dias", str(prox_30), "pela data de programação")
with c[4]:
    cartao("Medições atrasadas", str(med_atrasadas), "passou da data sugerida",
           CORES_STATUS[STATUS_ATENCAO] if med_atrasadas else None)

st.write("")

# ---------------------------------------------------------------- tabela
linhas = []
for a, r in analises:
    t = obter_tipo(a.get("tipo"))
    linhas.append({
        "id": a["id"],
        "Status": f"{ICONES_STATUS.get(r.status, '')} {r.status}",
        "TAG": a.get("tag"),
        "Componente": a.get("nome"),
        "Área": a.get("area", ""),
        "Tipo": t.nome,
        "Atual": f"{num(r.valor_atual, 2)} {r.unidade}" if r.valor_atual is not None else "—",
        "Vida consumida": max(0.0, (r.vida_consumida or 0) * 100),
        "Dias restantes": None if r.dias_restantes is None else max(0, round(r.dias_restantes)),
        "Limite previsto": r.data_limite,
        "Programar até": r.data_programar,
        "Próxima medição": r.proxima_medicao,
        "_ordem": {STATUS_CRITICO: 0, STATUS_ATENCAO: 1, STATUS_NORMAL: 2}.get(r.status, 3),
    })
df = pd.DataFrame(linhas)

f1, f2, f3 = st.columns([2, 2, 3])
areas = sorted({x for x in df["Área"] if x})
filtro_area = f1.multiselect("Filtrar por área", areas, placeholder="Todas as áreas")
filtro_status = f2.multiselect("Filtrar por status", list(contagem.keys()), placeholder="Todos os status")
busca = f3.text_input("Buscar TAG ou componente", placeholder="ex.: EC-01, corrente, moinho...")
if filtro_area:
    df = df[df["Área"].isin(filtro_area)]
if filtro_status:
    df = df[df["Status"].str.contains("|".join(filtro_status))]
if busca:
    alvo = busca.lower()
    df = df[df["TAG"].str.lower().str.contains(alvo) | df["Componente"].str.lower().str.contains(alvo)]
df = df.sort_values(["_ordem", "Dias restantes"], na_position="last")

st.markdown("##### Ativos (clique em uma linha para abrir a análise)")
evento = st.dataframe(
    df.drop(columns=["id", "_ordem"]), hide_index=True,
    on_select="rerun", selection_mode="single-row",
    column_config={
        "Vida consumida": st.column_config.ProgressColumn("Vida consumida", format="%.0f%%", min_value=0,
                                                          max_value=100),
        "Limite previsto": st.column_config.DateColumn(format="DD/MM/YYYY"),
        "Programar até": st.column_config.DateColumn(format="DD/MM/YYYY"),
        "Próxima medição": st.column_config.DateColumn(format="DD/MM/YYYY"),
        "Dias restantes": st.column_config.NumberColumn(format="%d"),
    },
)
selecionadas = evento.selection.rows if evento and evento.selection else []
if selecionadas:
    escolhido = df.iloc[selecionadas[0]]
    st.session_state["ativo_selecionado"] = escolhido["id"]
    b1, b2, _ = st.columns([1, 1, 3])
    if b1.button(f"Abrir análise de {escolhido['TAG']}", type="primary", icon=":material/trending_up:"):
        st.switch_page("paginas/analise.py")
    if b2.button("Registrar medição", icon=":material/straighten:"):
        st.switch_page("paginas/medicoes.py")

# ---------------------------------------------------------------- gráfico e agenda
g1, g2 = st.columns([3, 2])
with g1:
    st.markdown("##### Vida consumida por ativo")
    dados_barras = [{"tag": a["tag"], "vida": max(0, (r.vida_consumida or 0) * 100), "status": r.status}
                    for a, r in analises if a["id"] in set(df["id"])]
    if dados_barras:
        st.plotly_chart(grafico_vida_ativos(dados_barras))
with g2:
    st.markdown("##### Agenda das próximas ações")
    agenda = []
    for a, r in analises:
        if r.data_programar:
            agenda.append((r.data_programar, "🛠️", f"Programar intervenção — **{a['tag']}**"))
        if r.proxima_medicao:
            agenda.append((r.proxima_medicao, "📏", f"Medir — **{a['tag']}**"))
    agenda.sort(key=lambda x: x[0])
    for d, icone, texto in agenda[:10]:
        atraso = " · <span style='color:#C92A2A'>atrasado</span>" if d < hoje else ""
        st.markdown(f"{icone} `{data_br(d)}` {texto}{atraso}", unsafe_allow_html=True)
    if not agenda:
        st.caption("Sem ações previstas ainda.")
