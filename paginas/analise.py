"""Análise preditiva de um ativo: curva de tendência, data prevista e simulações."""

import io
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from desgaste import estado
from desgaste.graficos import grafico_tendencia
from desgaste.predicao import MODELOS, analisar
from desgaste.tipos import obter_tipo
from desgaste.ui import CORES_STATUS, cabecalho, cartao, data_br, dias_texto, num, selo_status

cabecalho("Análise preditiva", "Tendência de degradação, previsão de atingir o limite e data para programar a intervenção.")

c1, c2, c3 = st.columns([3, 2, 1.3])
with c1:
    ativo = estado.seletor_ativo("ativo_analise")
if ativo is None:
    st.info("Cadastre um ativo e registre medições para ver a análise.")
    st.stop()
modelo = c2.selectbox("Modelo de tendência", list(MODELOS), format_func=MODELOS.get,
                      help="No automático, o app usa o linear e só troca se outro modelo explicar os dados "
                           "claramente melhor.")
with c3:
    st.write("")
    ciclos_ant = st.toggle("Ciclos anteriores", value=True)

hoje = date.today()
tipo = obter_tipo(ativo["tipo"])
meds = estado.medicoes(ativo["id"])
r = analisar(ativo, meds, modelo=modelo, hoje=hoje)
un = r.unidade

st.markdown(f"### {ativo['tag']} — {ativo['nome']} &nbsp; {selo_status(r.status)}", unsafe_allow_html=True)
st.caption(f"{tipo.nome} · {ativo.get('area', '')} · regime {num(ativo.get('horas_dia', 24), 0)} h/dia")
{"Crítico": st.error, "Atenção": st.warning, "Normal": st.success}.get(r.status, st.info)(r.mensagem)

if not meds:
    st.page_link("paginas/medicoes.py", label="Registrar a primeira medição", icon=":material/straighten:")
    st.stop()

# ---------------------------------------------------------------- indicadores
k = st.columns(4)
with k[0]:
    cartao("Valor atual", f"{num(r.valor_atual, 3)} {un}", f"medido em {data_br(r.data_ultima)}")
with k[1]:
    cor = CORES_STATUS.get(r.status)
    cartao("Vida consumida", f"{num((r.vida_consumida or 0) * 100, 0)}%",
           f"nominal {num(r.nominal, 2)} → limite {num(r.limite, 2)} {un}", cor)
with k[2]:
    if r.taxa_dia is not None:
        cartao("Taxa de degradação", f"{num(r.taxa_dia * 30.44, 3)} {un}/mês",
               f"{num(r.taxa_dia, 4)} {un}/dia · {num(r.taxa_dia / max(ativo.get('horas_dia', 24), 1) * 1000, 3)} {un}/1000 h")
    else:
        cartao("Taxa de degradação", "—", "precisa de 2 medições no ciclo")
with k[3]:
    sub = f"≈ {num(r.horas_restantes, 0)} h de operação" if r.horas_restantes is not None else ""
    cartao("Tempo até o limite", dias_texto(r.dias_restantes), sub, cor)

st.write("")
k = st.columns(3)
with k[0]:
    faixa = ""
    if r.data_pessimista or r.data_otimista:
        faixa = f"faixa provável: {data_br(r.data_pessimista)} a {data_br(r.data_otimista)}"
    cartao("Data prevista para atingir o limite", data_br(r.data_limite), faixa)
with k[1]:
    vencida = r.data_programar is not None and r.data_programar < hoje
    cartao("Programar intervenção até", data_br(r.data_programar),
           "prazo de programação já passou — programe agora!" if vencida
           else f"{ativo.get('dias_antecedencia', 15)} dias de antecedência", "#C92A2A" if vencida else None)
with k[2]:
    atrasada = r.proxima_medicao and r.proxima_medicao < hoje
    cartao("Próxima medição sugerida", data_br(r.proxima_medicao), "atrasada!" if atrasada else
           "intervalo ajustado ao tempo restante", "#C92A2A" if atrasada else None)

# ---------------------------------------------------------------- gráfico
st.plotly_chart(grafico_tendencia(r, hoje, ciclos_ant))
if r.n_pontos < 4 and r.ajuste is not None:
    st.caption("ℹ️ Com poucas medições a previsão ainda é preliminar. Ela fica mais confiável a cada nova medição.")

# ---------------------------------------------------------------- detalhes
e1, e2 = st.columns(2)
with e1:
    with st.expander("📐 Detalhes do modelo e comparação"):
        if r.ajuste is None:
            st.write("Ainda não há ajuste.")
        else:
            st.markdown(f"**Modelo usado:** {MODELOS.get(r.modelo, r.modelo)}  \n"
                        f"**Equação** (t = dias desde {data_br(r.inicio_ciclo)}): `{r.ajuste.descricao}`  \n"
                        f"**Pontos no ciclo atual:** {r.n_pontos}")
            if r.alternativas:
                st.dataframe(pd.DataFrame([{
                    "Modelo": MODELOS.get(n, n), "R²": round(v["r2"], 4), "R² ajustado": round(v["r2_ajustado"], 4),
                    "Data limite": data_br(v["data_limite"]),
                } for n, v in r.alternativas.items()]), hide_index=True)
            st.caption("R² perto de 1 = a curva passa bem pelos pontos. O R² ajustado penaliza modelos com mais "
                       "parâmetros, evitando 'decorar' o ruído da medição.")
with e2:
    with st.expander("🔧 Simular intervenção (troca ou recuperação hoje)"):
        st.caption("Estime quanto tempo a peça dura se for recuperada/trocada, usando a taxa atual de degradação.")
        if r.taxa_dia and r.taxa_dia > 0:
            novo = st.number_input(f"Valor após a intervenção ({un})", value=float(r.nominal), format="%.3f")
            sinal = 1 if r.sentido == "aumenta" else -1
            margem = sinal * (r.limite - novo)
            if margem <= 0:
                st.error("Esse valor já está além do limite.")
            else:
                dias = margem / r.taxa_dia
                st.metric("Duração estimada", dias_texto(dias),
                          f"≈ {num(dias * ativo.get('horas_dia', 24), 0)} h · até {data_br(hoje + timedelta(days=dias))}",
                          delta_color="off")
                st.caption(f"Margem: {num(margem, 3)} {un} ÷ taxa {num(r.taxa_dia, 4)} {un}/dia.")
        else:
            st.info("É preciso uma taxa de degradação positiva (pelo menos 2 medições no ciclo).")

# ---------------------------------------------------------------- exportação
st.markdown("##### Exportar")
tabela = pd.DataFrame([{
    "Data": m["data"], "Valor": m["valor"], "Registro": m.get("tipo_registro", "medicao"),
    "Leituras": "; ".join(str(v) for v in m.get("leituras", [])), "Responsável": m.get("responsavel", ""),
    "Observação": m.get("observacao", ""),
} for m in sorted(meds, key=lambda m: m["data"])])
resumo = pd.DataFrame([
    ("TAG", ativo["tag"]), ("Componente", ativo["nome"]), ("Tipo", tipo.nome), ("Unidade", un),
    ("Nominal", r.nominal), ("Limite", r.limite), ("Status", r.status), ("Valor atual", r.valor_atual),
    ("Vida consumida (%)", round((r.vida_consumida or 0) * 100, 1)), ("Modelo", r.modelo or "—"),
    ("Taxa (un/dia)", r.taxa_dia), ("Data prevista do limite", data_br(r.data_limite)),
    ("Programar até", data_br(r.data_programar)), ("Próxima medição", data_br(r.proxima_medicao)),
    ("Gerado em", data_br(hoje)),
], columns=["Item", "Valor"])
buf = io.BytesIO()
with pd.ExcelWriter(buf, engine="openpyxl") as xw:
    resumo.to_excel(xw, sheet_name="Resumo", index=False)
    tabela.to_excel(xw, sheet_name="Medicoes", index=False)
b1, b2, _ = st.columns([1, 1, 2])
b1.download_button("Relatório do ativo (Excel)", buf.getvalue(), f"relatorio_{ativo['tag']}_{hoje}.xlsx",
                   icon=":material/download:")
b2.download_button("Gráfico interativo (HTML)", grafico_tendencia(r, hoje, ciclos_ant).to_html(include_plotlyjs="cdn"),
                   f"grafico_{ativo['tag']}_{hoje}.html", mime="text/html", icon=":material/insert_chart:")
