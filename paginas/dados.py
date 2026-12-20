"""Backup, exportação, importação e configuração do armazenamento."""

import io
import json
from datetime import date

import pandas as pd
import streamlit as st

from desgaste import estado, exemplo
from desgaste.armazenamento import RepositorioGitHub, adicionar_medicao, banco_vazio, mesclar, normalizar
from desgaste.tipos import obter_tipo
from desgaste.ui import cabecalho

cabecalho("Dados e backup", "Onde os dados ficam, como exportar para Excel, importar planilhas e fazer backup.")

repo = estado.repositorio()
banco = estado.dados(forcar=True)
hoje = date.today()

# ---------------------------------------------------------------- armazenamento
st.markdown("### 💾 Armazenamento")
if isinstance(repo, RepositorioGitHub):
    st.success(f"Dados salvos com segurança em **{repo.descricao}**. Cada alteração gera um commit com histórico.",
               icon="✅")
    st.link_button("Ver histórico de alterações no GitHub", f"https://github.com/{repo.repositorio}/commits/{repo.branch}")
elif estado.armazenamento_temporario():
    st.error("O app está na nuvem **sem** o GitHub configurado: os dados serão apagados quando o servidor reiniciar. "
             "Configure o armazenamento seguindo o guia abaixo e faça backup enquanto isso.", icon="⚠️")
else:
    st.info(f"Dados salvos em **{repo.descricao}** (modo local).", icon="🖥️")

with st.expander("Como configurar o armazenamento permanente no GitHub (gratuito)"):
    st.markdown("""
1. No GitHub, crie um repositório **privado** só para os dados, ex.: `DesgasteDeAtivos-dados` (marque *Add a README*).
2. Crie um token em **Settings › Developer settings › Fine-grained tokens**: acesso apenas a esse repositório,
   permissão **Contents: Read and write**.
3. No Streamlit Community Cloud, abra o app › **Settings › Secrets** e cole:

```toml
[armazenamento]
tipo = "github"
token = "github_pat_COLE_AQUI"
repositorio = "SEU_USUARIO/DesgasteDeAtivos-dados"
branch = "main"
arquivo = "banco_desgaste.json"
```
4. Salve. O app reinicia e passa a gravar no GitHub. Detalhes no arquivo `docs/DEPLOY.md` do projeto.
""")

c = st.columns(3)
c[0].metric("Ativos", len(banco["ativos"]))
c[1].metric("Medições", len(banco["medicoes"]))
c[2].metric("Intervenções", sum(1 for m in banco["medicoes"] if m.get("tipo_registro") == "intervencao"))

# ---------------------------------------------------------------- exportar
st.markdown("### ⬇️ Exportar")
tags = {a["id"]: a["tag"] for a in banco["ativos"]}
df_ativos = pd.DataFrame(banco["ativos"])
df_meds = pd.DataFrame([{**m, "tag": tags.get(m["ativo_id"], "?"),
                         "leituras": "; ".join(str(v) for v in m.get("leituras", []))} for m in banco["medicoes"]])
buf = io.BytesIO()
with pd.ExcelWriter(buf, engine="openpyxl") as xw:
    (df_ativos if not df_ativos.empty else pd.DataFrame(columns=["tag"])).to_excel(xw, sheet_name="Ativos", index=False)
    (df_meds if not df_meds.empty else pd.DataFrame(columns=["tag"])).to_excel(xw, sheet_name="Medicoes", index=False)
e1, e2, e3 = st.columns(3)
e1.download_button("Tudo em Excel (.xlsx)", buf.getvalue(), f"desgaste_ativos_{hoje}.xlsx", icon=":material/table:")
e2.download_button("Backup completo (.json)", json.dumps(banco, ensure_ascii=False, indent=2),
                   f"backup_desgaste_{hoje}.json", mime="application/json", icon=":material/backup:")

modelo_campo = pd.DataFrame([{"tag": a["tag"], "componente": a["nome"],
                              "grandeza": f"{obter_tipo(a['tipo']).grandeza} ({a.get('unidade', '')})",
                              "data": "", "valor": "", "tipo_registro": "medicao", "responsavel": "",
                              "observacao": ""} for a in banco["ativos"]]
                            or [{"tag": "EC-01", "componente": "", "grandeza": "", "data": "2026-01-31", "valor": 1.2,
                                 "tipo_registro": "medicao", "responsavel": "", "observacao": ""}])
buf2 = io.BytesIO()
modelo_campo.to_excel(buf2, index=False, sheet_name="Campo")
e3.download_button("Planilha de campo (para imprimir/importar)", buf2.getvalue(), "planilha_de_campo.xlsx",
                   icon=":material/print:")

# ---------------------------------------------------------------- importar
st.markdown("### ⬆️ Importar")
i1, i2 = st.columns(2)
with i1:
    st.markdown("**Medições de uma planilha** (colunas: `tag`, `data`, `valor`; opcionais `tipo_registro`, "
                "`responsavel`, `observacao`). Use a planilha de campo acima.")
    arq = st.file_uploader("Planilha (.xlsx ou .csv)", type=["xlsx", "csv"], key="imp_planilha")
    if arq:
        try:
            df = pd.read_csv(arq, sep=None, engine="python") if arq.name.endswith(".csv") else pd.read_excel(arq)
            df.columns = [str(col).strip().lower() for col in df.columns]
            por_tag = {a["tag"].upper(): a["id"] for a in banco["ativos"]}
            df = df.dropna(subset=["tag", "data", "valor"])
            df = df[df["valor"].astype(str).str.strip() != ""]
            novas, problemas = [], []
            for n, linha in df.iterrows():
                tag = str(linha["tag"]).strip().upper()
                if tag not in por_tag:
                    problemas.append(f"Linha {n + 2}: TAG {tag} não cadastrada")
                    continue
                try:
                    data = pd.to_datetime(linha["data"], dayfirst=True).date().isoformat()
                    valor = float(str(linha["valor"]).replace(",", "."))
                except (ValueError, TypeError):
                    problemas.append(f"Linha {n + 2}: data ou valor inválido")
                    continue
                tipo_reg = str(linha.get("tipo_registro", "medicao") or "medicao").strip().lower()
                novas.append({"ativo_id": por_tag[tag], "data": data, "valor": valor,
                              "tipo_registro": "intervencao" if tipo_reg.startswith("interv") else "medicao",
                              "leituras": [valor], "responsavel": str(linha.get("responsavel", "") or ""),
                              "observacao": str(linha.get("observacao", "") or "")})
            st.write(f"{len(novas)} medições válidas encontradas.")
            for p in problemas[:10]:
                st.warning(p)
            if novas and st.button(f"Importar {len(novas)} medições", type="primary"):
                def op(d):
                    for m in novas:
                        adicionar_medicao(d, m)
                if estado.salvar(op, f"Importa {len(novas)} medições de planilha"):
                    st.success("Importação concluída.")
        except Exception as e:  # noqa: BLE001 - mostra qualquer problema de leitura ao usuário
            st.error(f"Não consegui ler a planilha: {e}")
with i2:
    st.markdown("**Restaurar um backup (.json)** gerado por este app.")
    arq_json = st.file_uploader("Backup (.json)", type=["json"], key="imp_json")
    if arq_json:
        try:
            novo = normalizar(json.load(arq_json))
            st.write(f"Backup com {len(novo['ativos'])} ativos e {len(novo['medicoes'])} medições.")
            modo = st.radio("Como importar?", ["Mesclar (acrescenta o que não existe)", "Substituir tudo"])
            if st.button("Restaurar backup", type="primary"):
                if modo.startswith("Mesclar"):
                    ok = estado.salvar(lambda d: mesclar(d, novo), "Mescla backup")
                else:
                    def substituir(d):
                        d.clear()
                        d.update(novo)
                    ok = estado.salvar(substituir, "Restaura backup completo")
                if ok:
                    st.success("Backup restaurado.")
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            st.error(f"Arquivo inválido: {e}")

# ---------------------------------------------------------------- demonstração e limpeza
st.markdown("### 🧪 Demonstração e limpeza")
d1, d2 = st.columns(2)
with d1:
    st.markdown("Acrescenta 5 ativos fictícios com histórico (útil para apresentar o app).")
    if st.button("Carregar dados de exemplo", icon=":material/science:"):
        if estado.salvar(lambda d: mesclar(d, exemplo.gerar()), "Carrega dados de exemplo"):
            st.success("Dados de exemplo carregados. Veja o Painel.")
    if st.button("Remover dados de exemplo", icon=":material/cleaning_services:"):
        def remover(d):
            ids = {a["id"] for a in d["ativos"] if a.get("observacoes") == "Exemplo fictício"}
            d["ativos"] = [a for a in d["ativos"] if a["id"] not in ids]
            d["medicoes"] = [m for m in d["medicoes"] if m["ativo_id"] not in ids]
        if estado.salvar(remover, "Remove dados de exemplo"):
            st.success("Dados de exemplo removidos.")
with d2:
    with st.expander("⚠️ Apagar todos os dados"):
        st.warning("Apaga todos os ativos e medições. Faça um backup antes.")
        confirma = st.text_input("Digite APAGAR para confirmar")
        if st.button("Apagar tudo", disabled=confirma.strip() != "APAGAR"):
            def zerar(d):
                d.clear()
                d.update(banco_vazio())
            if estado.salvar(zerar, "Apaga todos os dados"):
                st.success("Todos os dados foram apagados.")
