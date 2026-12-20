"""Ponte entre o armazenamento e as páginas Streamlit (cache + mensagens de erro)."""

from __future__ import annotations

import time
from typing import Callable

import streamlit as st

from .armazenamento import ErroArmazenamento, RepositorioBase, RepositorioLocal, criar_repositorio

VALIDADE_CACHE_S = 30  # recarrega do armazenamento a cada 30 s (ver medições de colegas)


def _config_secrets() -> dict:
    try:
        return dict(st.secrets.get("armazenamento", {}))
    except Exception:  # sem arquivo de secrets
        return {}


@st.cache_resource
def repositorio() -> RepositorioBase:
    return criar_repositorio(_config_secrets())


def armazenamento_temporario() -> bool:
    """True quando o app roda na nuvem sem GitHub configurado (dados se perdem ao reiniciar)."""
    import os

    na_nuvem = os.environ.get("HOSTNAME", "").startswith("streamlit") or os.path.exists("/mount/src")
    return na_nuvem and isinstance(repositorio(), RepositorioLocal)


def dados(forcar: bool = False) -> dict:
    cache = st.session_state.get("_banco")
    if forcar or cache is None or time.time() - cache["t"] > VALIDADE_CACHE_S:
        try:
            banco, _ = repositorio().ler()
        except ErroArmazenamento as e:
            st.error(f"Erro ao carregar os dados: {e}")
            banco = cache["d"] if cache else {"versao": 1, "ativos": [], "medicoes": []}
        st.session_state["_banco"] = {"d": banco, "t": time.time()}
    return st.session_state["_banco"]["d"]


def salvar(operacao: Callable[[dict], None], mensagem: str) -> bool:
    try:
        with st.spinner("Salvando..."):
            banco = repositorio().atualizar(operacao, mensagem)
        st.session_state["_banco"] = {"d": banco, "t": time.time()}
        return True
    except (ErroArmazenamento, OSError) as e:
        st.error(f"Não foi possível salvar: {e}")
        return False


def ativos() -> list[dict]:
    return sorted(dados()["ativos"], key=lambda a: (a.get("area", ""), a.get("tag", "")))


def medicoes(ativo_id: str | None = None) -> list[dict]:
    ms = dados()["medicoes"]
    return [m for m in ms if ativo_id is None or m["ativo_id"] == ativo_id]


def ativo_por_id(ativo_id: str) -> dict | None:
    return next((a for a in dados()["ativos"] if a["id"] == ativo_id), None)


def rotulo_ativo(a: dict) -> str:
    return f"{a.get('tag', '?')} — {a.get('nome', '')}"


def seletor_ativo(chave: str, rotulo: str = "Ativo") -> dict | None:
    """Selectbox de ativos que lembra a escolha entre páginas."""
    lista = ativos()
    if not lista:
        return None
    ids = [a["id"] for a in lista]
    atual = st.session_state.get("ativo_selecionado")
    indice = ids.index(atual) if atual in ids else 0
    escolhido = st.selectbox(rotulo, ids, index=indice, key=chave,
                             format_func=lambda i: rotulo_ativo(ativo_por_id(i)))
    st.session_state["ativo_selecionado"] = escolhido
    return ativo_por_id(escolhido)


def analisar_todos(hoje=None) -> list[tuple[dict, "object"]]:
    from .predicao import analisar

    banco = dados()
    return [(a, analisar(a, banco["medicoes"], hoje=hoje)) for a in ativos()]


def ler_numeros(texto: str) -> list[float]:
    """Converte '23,4; 23,1  23,6' em [23.4, 23.1, 23.6]. Aceita vírgula ou ponto como decimal."""
    import re

    valores = []
    for parte in re.split(r"[;\s/|]+", (texto or "").strip()):
        if not parte:
            continue
        if parte.count(",") > 1:
            raise ValueError(f"Valor inválido: '{parte}'. Separe leituras com ponto e vírgula (;).")
        valores.append(float(parte.replace(",", ".")))
    return valores
