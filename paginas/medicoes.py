"""Registro de medições de campo e histórico do ativo."""

from datetime import date

import numpy as np
import pandas as pd
import streamlit as st

from desgaste import estado
from desgaste.armazenamento import adicionar_medicao, atualizar_medicao, excluir_medicao
from desgaste.predicao import analisar
from desgaste.tipos import alongamento_corrente, diametro_por_circunferencia, obter_tipo
from desgaste.ui import ICONES_STATUS, cabecalho, data_br, dias_texto, num

cabecalho("Registrar medição", "Lance o valor medido em campo. Uma medição já fica guardada — "
                               "a previsão aparece assim que houver pelo menos dois pontos.")

ativo = estado.seletor_ativo("ativo_medicao")
if ativo is None:
    st.info("Cadastre um ativo antes de registrar medições.")
    st.page_link("paginas/ativos.py", label="Ir para Ativos", icon=":material/add_circle:")
    st.stop()

tipo = obter_tipo(ativo["tipo"])
un = ativo.get("unidade") or tipo.unidade
historico = sorted(estado.medicoes(ativo["id"]), key=lambda m: m["data"])
ultimo = historico[-1] if historico else None

c = st.columns(4)
c[0].metric(tipo.rotulo_nominal, f"{num(ativo['nominal'], 3)} {un}")
c[1].metric(tipo.rotulo_limite, f"{num(ativo['limite'], 3)} {un}")
c[2].metric("Última medição", f"{num(ultimo['valor'], 3)} {un}" if ultimo else "—",
            data_br(date.fromisoformat(ultimo["data"])) if ultimo else None, delta_color="off")
c[3].metric("Medições registradas", len(historico))

st.markdown("#### Nova medição")
col_esq, col_dir = st.columns([3, 2])
with col_esq:
    d1, d2 = st.columns(2)
    data_med = d1.date_input("Data da medição", date.today(), max_value=date.today(), format="DD/MM/YYYY")
    registro = d2.radio("Tipo de registro", ["Medição de rotina", "Intervenção (troca / recuperação)"],
                        help="Use **Intervenção** quando a peça for trocada ou recuperada (ex.: solda). "
                             "Informe o valor medido logo após a intervenção — o app inicia um novo ciclo.")
    intervencao = registro.startswith("Intervenção")

    modo = "direto"
    if tipo.usa_calculo_corrente and not intervencao:
        modo = st.radio("Como você mediu?", ["comprimento", "direto"], horizontal=True,
                        format_func=lambda m: {"comprimento": "Comprimento sobre N passos (o app calcula o %)",
                                               "direto": "Já tenho o alongamento em %"}[m])
    elif tipo.chave == "diametro":
        modo = st.radio("Como você mediu?", ["direto", "circunferencia"], horizontal=True,
                        format_func=lambda m: {"direto": "Diâmetro (paquímetro, micrômetro, fita Pi)",
                                               "circunferencia": "Circunferência com trena comum"}[m])

    passo, n_passos = None, None
    if modo == "comprimento":
        p1, p2 = st.columns(2)
        passo = p1.number_input("Passo nominal (mm)", min_value=0.1, value=float(ativo.get("passo_nominal") or 152.4))
        n_passos = p2.number_input("Nº de passos medidos (N)", min_value=1, step=1, value=int(ativo.get("n_passos") or 10))
        rot = f"Comprimento L medido sobre {n_passos} passos (mm)"
        ajuda = f"Referência sem desgaste: {num(passo * n_passos, 1)} mm"
    elif modo == "circunferencia":
        rot, ajuda = "Circunferência medida (mm)", "O app converte: D = C ÷ π"
    else:
        rot, ajuda = f"{tipo.grandeza} medido(a) ({un})", None

    texto = st.text_input(f"{rot} — uma ou mais leituras", placeholder="ex.: 23,4; 23,1; 23,6", help=(
        (ajuda + ". " if ajuda else "") + "Várias leituras do mesmo ponto/componente? Separe por ponto e vírgula."))
    criterio_padrao = 0 if tipo.sentido == "diminui" else 1
    criterio = st.radio("Valor a registrar quando houver várias leituras",
                        ["Menor valor", "Maior valor", "Média"], index=criterio_padrao, horizontal=True,
                        help="O mais conservador é o **menor** para espessura/diâmetro e o **maior** para "
                             "alongamento/folga (o pior caso).")
    r1, r2 = st.columns(2)
    responsavel = r1.text_input("Responsável pela medição", st.session_state.get("ultimo_responsavel", ""))
    obs = r2.text_input("Observação", placeholder="ex.: ponto 3, lado acionado, após limpeza")

valor, leituras, erro = None, [], None
try:
    brutas = estado.ler_numeros(texto)
    if modo == "comprimento":
        leituras = [alongamento_corrente(x, int(n_passos), passo) for x in brutas]
    elif modo == "circunferencia":
        leituras = [diametro_por_circunferencia(x) for x in brutas]
    else:
        leituras = brutas
    if leituras:
        valor = {"Menor valor": min, "Maior valor": max, "Média": lambda v: float(np.mean(v))}[criterio](leituras)
except ValueError as e:
    erro = str(e)

with col_dir:
    st.markdown("##### Prévia")
    if erro:
        st.error(erro)
    elif valor is None:
        st.info("Digite a(s) leitura(s) para ver a prévia.")
    else:
        st.metric("Valor que será registrado", f"{num(valor, 3)} {un}")
        if len(leituras) > 1:
            st.caption("Leituras convertidas: " + "; ".join(num(v, 3) for v in leituras) +
                       f" · dispersão {num(max(leituras) - min(leituras), 3)} {un}")
        faixa = ativo["limite"] - ativo["nominal"]
        consumo = (valor - ativo["nominal"]) / faixa * 100 if faixa else 0
        st.progress(min(max(consumo / 100, 0.0), 1.0), text=f"Vida consumida: {num(consumo, 0)}%")
        # verificações de coerência
        sinal = 1 if tipo.sentido == "aumenta" else -1
        if sinal * (valor - ativo["limite"]) >= 0:
            st.error("Valor no limite ou além dele — componente deve ser trocado/recuperado.", icon="🚨")
        if sinal * (valor - ativo["nominal"]) < -abs(faixa) * 0.05:
            st.warning("Valor 'melhor que novo'. Confira a leitura e a unidade.", icon="🧐")
        if ultimo and not intervencao and sinal * (valor - ultimo["valor"]) < -abs(faixa) * 0.05:
            st.warning("Valor melhor que a última medição. Se houve troca/recuperação, marque **Intervenção**.",
                       icon="🔁")
        if ultimo and abs(valor - ultimo["valor"]) > abs(faixa) * 0.5:
            st.warning("Variação muito grande desde a última medição. Confira antes de salvar.", icon="⚠️")
        if any(m["data"] == data_med.isoformat() for m in historico):
            st.info("Já existe medição nesta data. Ela será mantida; as duas entram no cálculo.", icon="ℹ️")

if st.button("Salvar medição", type="primary", icon=":material/save:", disabled=valor is None):
    nova = {"ativo_id": ativo["id"], "data": data_med.isoformat(), "valor": round(float(valor), 4),
            "tipo_registro": "intervencao" if intervencao else "medicao", "leituras": [round(v, 4) for v in leituras],
            "criterio": criterio, "responsavel": responsavel.strip(), "observacao": obs.strip()}
    if modo == "comprimento":
        nova.update({"calculo": "comprimento", "brutas_mm": brutas, "passo_mm": passo, "n_passos": int(n_passos)})
    if modo == "circunferencia":
        nova.update({"calculo": "circunferencia", "brutas_mm": brutas})
    if estado.salvar(lambda d: adicionar_medicao(d, nova), f"Medição {ativo['tag']} em {data_med.isoformat()}"):
        st.session_state["ultimo_responsavel"] = responsavel.strip()
        r = analisar(ativo, estado.medicoes(ativo["id"]))
        st.success(f"Medição salva! {ICONES_STATUS.get(r.status, '')} **{r.status}** — {r.mensagem}", icon="✅")
        if r.data_limite:
            st.markdown(f"Previsão de atingir o limite: **{data_br(r.data_limite)}** "
                        f"({dias_texto(r.dias_restantes)}). Próxima medição sugerida: **{data_br(r.proxima_medicao)}**.")
        st.page_link("paginas/analise.py", label="Ver gráfico e análise completa", icon=":material/trending_up:")

# ---------------------------------------------------------------- histórico
st.markdown("---")
st.markdown("#### Histórico de medições")
historico = sorted(estado.medicoes(ativo["id"]), key=lambda m: m["data"], reverse=True)
if not historico:
    st.caption("Nenhuma medição ainda.")
    st.stop()

df = pd.DataFrame([{
    "Data": date.fromisoformat(m["data"]), "Valor": m["valor"],
    "Registro": "🔧 Intervenção" if m.get("tipo_registro") == "intervencao" else "📏 Medição",
    "Leituras": "; ".join(num(v, 3) for v in m.get("leituras", [])), "Responsável": m.get("responsavel", ""),
    "Observação": m.get("observacao", ""),
} for m in historico])
st.dataframe(df, hide_index=True, column_config={
    "Data": st.column_config.DateColumn(format="DD/MM/YYYY"),
    "Valor": st.column_config.NumberColumn(f"Valor ({un})", format="%.3f"),
})

with st.expander("✏️ Corrigir ou excluir uma medição"):
    ids = [m["id"] for m in historico]
    por_id = {m["id"]: m for m in historico}
    mid = st.selectbox("Medição", ids, format_func=lambda i: f"{data_br(date.fromisoformat(por_id[i]['data']))} — "
                                                             f"{num(por_id[i]['valor'], 3)} {un}")
    m = por_id[mid]
    with st.form(f"edita_{mid}"):
        e1, e2, e3 = st.columns(3)
        nova_data = e1.date_input("Data", date.fromisoformat(m["data"]), format="DD/MM/YYYY")
        novo_valor = e2.number_input(f"Valor ({un})", value=float(m["valor"]), format="%.4f")
        novo_tipo = e3.selectbox("Registro", ["medicao", "intervencao"],
                                 index=1 if m.get("tipo_registro") == "intervencao" else 0,
                                 format_func=lambda t: "Intervenção" if t == "intervencao" else "Medição")
        nova_obs = st.text_input("Observação", m.get("observacao", ""))
        salvar, excluir = st.columns(2)
        ok = salvar.form_submit_button("Salvar correção", icon=":material/save:")
        apagar = excluir.form_submit_button("Excluir medição", icon=":material/delete:")
    if ok:
        campos = {"data": nova_data.isoformat(), "valor": novo_valor, "tipo_registro": novo_tipo, "observacao": nova_obs}
        if estado.salvar(lambda d: atualizar_medicao(d, mid, campos), f"Corrige medição de {ativo['tag']}"):
            st.rerun()
    if apagar:
        if estado.salvar(lambda d: excluir_medicao(d, mid), f"Exclui medição de {ativo['tag']}"):
            st.rerun()
