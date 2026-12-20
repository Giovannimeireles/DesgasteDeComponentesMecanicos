"""Estilo visual e formatação no padrão brasileiro."""

from __future__ import annotations

import base64
from datetime import date

import streamlit as st

from .predicao import STATUS_ATENCAO, STATUS_CRITICO, STATUS_NORMAL, STATUS_SEM_DADOS

COR_PRIMARIA = "#C2410C"
CORES_STATUS = {
    STATUS_NORMAL: "#2F9E44",
    STATUS_ATENCAO: "#E8890C",
    STATUS_CRITICO: "#C92A2A",
    STATUS_SEM_DADOS: "#868E96",
}
ICONES_STATUS = {STATUS_NORMAL: "🟢", STATUS_ATENCAO: "🟠", STATUS_CRITICO: "🔴", STATUS_SEM_DADOS: "⚪"}

CSS = """
<style>
.block-container {padding-top: 2rem; max-width: 1250px;}
h1, h2, h3 {letter-spacing: -0.01em;}
.cartao {border: 1px solid #E5E7EB; border-radius: 12px; padding: 1rem 1.1rem; background: #FFFFFF;
         box-shadow: 0 1px 2px rgba(16,24,40,.05); height: 100%;}
.cartao .rot {font-size: .78rem; color: #6B7280; text-transform: uppercase; letter-spacing: .04em;}
.cartao .val {font-size: 1.55rem; font-weight: 700; color: #111827; line-height: 1.25; margin-top: .15rem;}
.cartao .sub {font-size: .82rem; color: #6B7280; margin-top: .15rem;}
.selo {display:inline-block; padding: .15rem .6rem; border-radius: 999px; color: #fff; font-weight: 600;
       font-size: .82rem;}
.passo {display:flex; gap:.8rem; align-items:flex-start; margin:.4rem 0 1rem 0;}
.passo .num {flex:0 0 2rem; height:2rem; border-radius:50%; background:#C2410C; color:#fff; font-weight:700;
             display:flex; align-items:center; justify-content:center;}
.ilustracao {background:#F8FAFC; border:1px solid #E5E7EB; border-radius:12px; padding:.6rem; text-align:center;}
.ilustracao img {max-width:100%; height:auto;}
.legenda {font-size:.8rem; color:#6B7280; margin-top:.3rem;}
.hero {background: linear-gradient(120deg,#1F2937 0%,#374151 60%,#C2410C 140%); color:#fff; border-radius:16px;
       padding:1.4rem 1.6rem; margin-bottom:1.2rem;}
.hero h1 {color:#fff; margin:0 0 .3rem 0; font-size:1.9rem;}
.hero p {color:#E5E7EB; margin:0;}
</style>
"""


def aplicar_estilo() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def cabecalho(titulo: str, subtitulo: str = "") -> None:
    st.markdown(f'<div class="hero"><h1>{titulo}</h1><p>{subtitulo}</p></div>', unsafe_allow_html=True)


def cartao(rotulo: str, valor: str, sub: str = "", cor: str | None = None) -> None:
    estilo = f' style="color:{cor}"' if cor else ""
    st.markdown(
        f'<div class="cartao"><div class="rot">{rotulo}</div><div class="val"{estilo}>{valor}</div>'
        f'<div class="sub">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def selo_status(status: str) -> str:
    return f'<span class="selo" style="background:{CORES_STATUS.get(status, "#868E96")}">{status}</span>'


def passo(numero: int, texto: str) -> None:
    st.markdown(f'<div class="passo"><div class="num">{numero}</div><div>{texto}</div></div>',
                unsafe_allow_html=True)


def svg(codigo_svg: str, legenda: str = "") -> None:
    b64 = base64.b64encode(codigo_svg.encode("utf-8")).decode()
    leg = f'<div class="legenda">{legenda}</div>' if legenda else ""
    st.markdown(f'<div class="ilustracao"><img src="data:image/svg+xml;base64,{b64}"/>{leg}</div>',
                unsafe_allow_html=True)


# ----------------------------------------------------------------------------- formatação
def num(valor: float | None, casas: int = 2) -> str:
    if valor is None:
        return "—"
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def data_br(d: date | None) -> str:
    return d.strftime("%d/%m/%Y") if d else "—"


def dias_texto(dias: float | None) -> str:
    if dias is None:
        return "—"
    if dias <= 0:
        return "Limite atingido"
    if dias < 60:
        return f"{dias:.0f} dias"
    if dias < 730:
        return f"{dias / 30.44:.1f} meses".replace(".", ",")
    return f"{dias / 365.25:.1f} anos".replace(".", ",")
