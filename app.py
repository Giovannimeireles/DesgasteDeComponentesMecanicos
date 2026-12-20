"""Desgaste de Ativos — ponto de entrada do aplicativo Streamlit.

Rodar localmente:  streamlit run app.py
"""

import streamlit as st

from desgaste import __version__
from desgaste.estado import armazenamento_temporario, repositorio
from desgaste.ui import aplicar_estilo

st.set_page_config(page_title="Desgaste de Ativos", page_icon="⚙️", layout="wide",
                   menu_items={"About": f"Desgaste de Ativos v{__version__} — previsão de desgaste e alongamento."})
aplicar_estilo()

paginas = {
    "Operação": [
        st.Page("paginas/painel.py", title="Painel", icon=":material/dashboard:", default=True),
        st.Page("paginas/medicoes.py", title="Registrar medição", icon=":material/straighten:"),
        st.Page("paginas/analise.py", title="Análise preditiva", icon=":material/trending_up:"),
    ],
    "Cadastro": [
        st.Page("paginas/ativos.py", title="Ativos", icon=":material/precision_manufacturing:"),
    ],
    "Ajuda": [
        st.Page("paginas/como_usar.py", title="Como usar o app", icon=":material/menu_book:"),
        st.Page("paginas/guia_campo.py", title="Guia de medição em campo", icon=":material/engineering:"),
    ],
    "Sistema": [
        st.Page("paginas/dados.py", title="Dados e backup", icon=":material/database:"),
    ],
}
pagina = st.navigation(paginas)

with st.sidebar:
    st.markdown("### ⚙️ Desgaste de Ativos")
    st.caption("Previsão de desgaste e alongamento de componentes a partir de medições de campo.")
    if armazenamento_temporario():
        st.warning("Armazenamento **temporário**: configure o GitHub em *Dados e backup* para não perder dados.",
                   icon="⚠️")
    else:
        st.caption(f"💾 {repositorio().descricao}")
    st.caption(f"v{__version__}")

pagina.run()
