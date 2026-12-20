"""Cadastro, edição e exclusão de ativos."""

from datetime import date

import pandas as pd
import streamlit as st

from desgaste import estado
from desgaste.armazenamento import adicionar_ativo, adicionar_medicao, atualizar_ativo, excluir_ativo
from desgaste.ilustracoes import ILUSTRACOES_POR_TIPO
from desgaste.tipos import TIPOS, obter_tipo
from desgaste.ui import cabecalho, svg

cabecalho("Ativos monitorados", "Cadastre cada componente que será acompanhado: o que medir, valor novo e limite.")


def formulario(prefixo: str, ativo: dict | None = None) -> dict | None:
    """Mostra o formulário de ativo e devolve os campos quando o usuário clica em salvar."""
    a = ativo or {}
    chaves = list(TIPOS)
    tipo_chave = st.selectbox(
        "Tipo de degradação", chaves, index=chaves.index(a.get("tipo", "espessura")) if a.get("tipo") in chaves else 0,
        format_func=lambda k: TIPOS[k].nome, key=f"{prefixo}_tipo",
        help="Define se a medida diminui (espessura, diâmetro) ou aumenta (alongamento, folga) com o uso.",
    )
    tipo = TIPOS[tipo_chave]
    info, ilus = st.columns([3, 2])
    with info:
        seta = "⬇️ diminui" if tipo.sentido == "diminui" else "⬆️ aumenta"
        st.markdown(f"**A medida {seta} com o uso.**  \n**Exemplos:** {tipo.exemplos}  \n"
                    f"**Instrumento:** {tipo.instrumento}")
    with ilus:
        figs = ILUSTRACOES_POR_TIPO.get(tipo_chave)
        if figs:
            svg(figs[0][0], figs[0][1])

    with st.form(f"{prefixo}_form", clear_on_submit=ativo is None):
        c1, c2 = st.columns(2)
        tag = c1.text_input("TAG / código do ativo *", a.get("tag", ""), placeholder="ex.: EC-01")
        nome = c2.text_input("Descrição do componente *", a.get("nome", ""),
                             placeholder="ex.: Corrente do elevador de canecas")
        c3, c4, c5 = st.columns(3)
        area = c3.text_input("Área / setor", a.get("area", ""), placeholder="ex.: Moagem de cimento")
        componente = c4.text_input("Família do componente", a.get("componente", ""), placeholder="ex.: Corrente")
        editavel = tipo_chave.startswith("personalizado")
        unidade = c5.text_input("Unidade", a.get("unidade", tipo.unidade) if a.get("tipo") == tipo_chave else tipo.unidade,
                                disabled=not editavel, help="Editável apenas nos tipos 'Outro'.")

        c6, c7 = st.columns(2)
        mesmo_tipo = a.get("tipo") == tipo_chave
        nominal = c6.number_input(f"{tipo.rotulo_nominal} ({unidade}) *",
                                  value=float(a["nominal"]) if mesmo_tipo else tipo.nominal_padrao, format="%.3f")
        limite = c7.number_input(f"{tipo.rotulo_limite} ({unidade}) *",
                                 value=float(a["limite"]) if mesmo_tipo else tipo.limite_padrao, format="%.3f",
                                 help="Valor de condenação: ao atingir, o componente deve ser trocado ou recuperado.")
        passo_nominal, n_passos = None, None
        if tipo.usa_calculo_corrente:
            c8, c9 = st.columns(2)
            passo_nominal = c8.number_input("Passo nominal da corrente (mm)", min_value=0.0,
                                            value=float(a.get("passo_nominal") or 152.4), format="%.2f",
                                            help="Distância entre centros de pinos de uma corrente nova (catálogo).")
            n_passos = c9.number_input("Nº de passos medidos (padrão)", min_value=1, step=1,
                                       value=int(a.get("n_passos") or 10))

        with st.expander("Ajustes de alerta e operação (opcional)"):
            d1, d2, d3 = st.columns(3)
            alerta_pct = d1.slider("Alerta ao consumir (%) da vida", 50, 95, int(a.get("alerta_pct", 80)), step=5)
            dias_alerta = d2.number_input("Atenção se faltar menos de (dias)", 1, 365, int(a.get("dias_alerta", 30)))
            dias_critico = d3.number_input("Crítico se faltar menos de (dias)", 1, 180, int(a.get("dias_critico", 7)))
            d4, d5 = st.columns(2)
            antecedencia = d4.number_input("Antecedência para programar a intervenção (dias)", 0, 365,
                                           int(a.get("dias_antecedencia", 15)),
                                           help="Tempo para comprar peça, programar parada, mobilizar equipe.")
            horas_dia = d5.number_input("Regime de operação (horas/dia)", 1.0, 24.0, float(a.get("horas_dia", 24)),
                                        step=1.0, help="Usado para converter dias em horas de operação.")
            obs = st.text_area("Observações", a.get("observacoes", ""),
                               placeholder="Fabricante, desenho, critério de descarte, ponto de medição...")

        inst, data_inst = False, date.today()
        if ativo is None:
            st.markdown("---")
            inst = st.checkbox("Registrar o valor nominal como ponto inicial (data de instalação conhecida)",
                               value=True, help="Dá ao app um ponto de partida: com apenas mais uma medição já "
                                                "é possível calcular a tendência.")
            data_inst = st.date_input("Data de instalação / última troca", date.today(), format="DD/MM/YYYY")

        enviado = st.form_submit_button("Salvar ativo", type="primary", icon=":material/save:")

    if not enviado:
        return None
    erros = []
    if not tag.strip() or not nome.strip():
        erros.append("Preencha TAG e descrição.")
    outros = [x for x in estado.ativos() if x["id"] != a.get("id")]
    if any(x.get("tag", "").strip().lower() == tag.strip().lower() for x in outros):
        erros.append(f"Já existe um ativo com a TAG {tag}.")
    if tipo.sentido == "diminui" and not limite < nominal:
        erros.append("Para este tipo, o limite deve ser MENOR que o valor nominal.")
    if tipo.sentido == "aumenta" and not limite > nominal:
        erros.append("Para este tipo, o limite deve ser MAIOR que o valor nominal.")
    for e in erros:
        st.error(e)
    if erros:
        return None
    return {
        "tag": tag.strip().upper(), "nome": nome.strip(), "area": area.strip(), "componente": componente.strip(),
        "tipo": tipo_chave, "unidade": unidade if editavel else tipo.unidade, "nominal": nominal, "limite": limite,
        "passo_nominal": passo_nominal, "n_passos": int(n_passos) if n_passos else None,
        "alerta_pct": alerta_pct, "dias_alerta": int(dias_alerta), "dias_critico": int(dias_critico),
        "dias_antecedencia": int(antecedencia), "horas_dia": float(horas_dia), "observacoes": obs,
        "_instalacao": data_inst if inst else None,
    }


aba_novo, aba_editar, aba_lista = st.tabs(["➕ Cadastrar novo", "✏️ Editar / excluir", "📋 Lista de ativos"])

with aba_novo:
    campos = formulario("novo")
    if campos:
        instalacao = campos.pop("_instalacao")

        def op(d, campos=campos, instalacao=instalacao):
            novo = adicionar_ativo(d, campos)
            if instalacao:
                adicionar_medicao(d, {"ativo_id": novo["id"], "data": instalacao.isoformat(),
                                      "valor": campos["nominal"], "tipo_registro": "intervencao",
                                      "observacao": "Instalação (valor nominal)", "responsavel": "",
                                      "leituras": [campos["nominal"]]})
            st.session_state["ativo_selecionado"] = novo["id"]

        if estado.salvar(op, f"Cadastra ativo {campos['tag']}"):
            st.success(f"Ativo **{campos['tag']}** cadastrado! Agora registre as medições de campo.", icon="✅")
            st.page_link("paginas/medicoes.py", label="Registrar medição agora", icon=":material/straighten:")

with aba_editar:
    ativo = estado.seletor_ativo("ativo_editar", "Escolha o ativo")
    if ativo is None:
        st.info("Nenhum ativo cadastrado.")
    else:
        campos = formulario(f"ed_{ativo['id']}", ativo)
        if campos:
            campos.pop("_instalacao", None)
            if estado.salvar(lambda d: atualizar_ativo(d, ativo["id"], campos), f"Atualiza ativo {campos['tag']}"):
                st.success("Alterações salvas.", icon="✅")
        with st.expander("🗑️ Excluir este ativo"):
            n = len(estado.medicoes(ativo["id"]))
            st.warning(f"Isto apaga o ativo **{ativo['tag']}** e suas **{n} medições**. Não dá para desfazer "
                       "(a não ser por backup ou pelo histórico do GitHub).")
            confirma = st.text_input(f"Digite {ativo['tag']} para confirmar", key=f"conf_{ativo['id']}")
            if st.button("Excluir definitivamente", disabled=confirma.strip().upper() != ativo["tag"].upper()):
                if estado.salvar(lambda d: excluir_ativo(d, ativo["id"]), f"Exclui ativo {ativo['tag']}"):
                    st.session_state.pop("ativo_selecionado", None)
                    st.rerun()

with aba_lista:
    lista = estado.ativos()
    if lista:
        st.dataframe(pd.DataFrame([{
            "TAG": a["tag"], "Componente": a["nome"], "Área": a.get("area", ""), "Tipo": obter_tipo(a["tipo"]).nome,
            "Nominal": a["nominal"], "Limite": a["limite"], "Unidade": a.get("unidade", ""),
            "Medições": len(estado.medicoes(a["id"])),
        } for a in lista]), hide_index=True)
    else:
        st.info("Nenhum ativo cadastrado.")
