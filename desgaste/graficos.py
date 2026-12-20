"""Gráficos Plotly da análise preditiva."""

from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from .predicao import Resultado, _data
from .tipos import obter_tipo

COR_MEDIDO = "#1F2937"
COR_TENDENCIA = "#C2410C"
COR_LIMITE = "#C92A2A"
COR_ALERTA = "#E8890C"
COR_NOMINAL = "#94A3B8"


def grafico_tendencia(res: Resultado, hoje: date | None = None, mostrar_ciclos_anteriores: bool = True) -> go.Figure:
    hoje = hoje or date.today()
    tipo = obter_tipo(res.tipo)
    un = res.unidade
    fig = go.Figure()

    if mostrar_ciclos_anteriores:
        for i, ciclo in enumerate(res.ciclos[:-1], start=1):
            fig.add_trace(go.Scatter(
                x=[_data(m["data"]) for m in ciclo], y=[m["valor"] for m in ciclo], mode="lines+markers",
                name=f"Ciclo anterior {i}", line=dict(color="#CBD5E1", width=1.5), marker=dict(size=6),
                hovertemplate="%{x|%d/%m/%Y}<br>%{y:.3f} " + un + "<extra>ciclo anterior</extra>",
            ))

    atual = res.ciclos[-1] if res.ciclos else []
    if res.ajuste is not None and res.inicio_ciclo is not None:
        t0 = res.inicio_ciclo
        x_ult = (res.data_ultima - t0).days
        alvo = (res.data_limite - t0).days if res.data_limite else x_ult + 90
        t_max = max(alvo * 1.15, x_ult + 30, (hoje - t0).days + 15)
        t_max = min(t_max, x_ult + 3650)
        tt = np.linspace(0, t_max, 300)
        datas = pd.to_datetime(t0) + pd.to_timedelta(tt, unit="D")

        if res.ajuste.banda is not None:
            inf, sup = res.ajuste.banda(tt)
            fig.add_trace(go.Scatter(x=datas, y=sup, mode="lines", line=dict(width=0), showlegend=False,
                                     hoverinfo="skip"))
            fig.add_trace(go.Scatter(x=datas, y=inf, mode="lines", line=dict(width=0), fill="tonexty",
                                     fillcolor="rgba(194,65,12,0.12)", name="Faixa de confiança (90%)",
                                     hoverinfo="skip"))
        fig.add_trace(go.Scatter(
            x=datas, y=res.ajuste.f(tt), mode="lines", name=f"Tendência ({res.modelo})",
            line=dict(color=COR_TENDENCIA, width=2.5, dash="dash"),
            hovertemplate="%{x|%d/%m/%Y}<br>%{y:.3f} " + un + "<extra>tendência</extra>",
        ))

    normais = [m for m in atual if m.get("tipo_registro") != "intervencao"]
    interv = [m for m in atual if m.get("tipo_registro") == "intervencao"]
    if normais:
        fig.add_trace(go.Scatter(
            x=[_data(m["data"]) for m in normais], y=[m["valor"] for m in normais], mode="markers",
            name="Medições", marker=dict(color=COR_MEDIDO, size=10, line=dict(color="#fff", width=1.5)),
            customdata=[m.get("responsavel", "") or "" for m in normais],
            hovertemplate="%{x|%d/%m/%Y}<br><b>%{y:.3f} " + un + "</b><br>%{customdata}<extra></extra>",
        ))
    if interv:
        fig.add_trace(go.Scatter(
            x=[_data(m["data"]) for m in interv], y=[m["valor"] for m in interv], mode="markers",
            name="Intervenção / instalação", marker=dict(color="#2563EB", size=13, symbol="diamond"),
            hovertemplate="%{x|%d/%m/%Y}<br>%{y:.3f} " + un + "<extra>intervenção</extra>",
        ))

    fig.add_hline(y=res.limite, line=dict(color=COR_LIMITE, width=2),
                  annotation_text=f"Limite: {res.limite:g} {un}", annotation_position="top left",
                  annotation_font_color=COR_LIMITE)
    fig.add_hline(y=res.nivel_alerta, line=dict(color=COR_ALERTA, width=1.5, dash="dot"),
                  annotation_text="Nível de alerta", annotation_position="bottom left",
                  annotation_font_color=COR_ALERTA)
    fig.add_hline(y=res.nominal, line=dict(color=COR_NOMINAL, width=1, dash="dot"),
                  annotation_text="Nominal", annotation_position="bottom right",
                  annotation_font_color=COR_NOMINAL)

    fig.add_vline(x=pd.Timestamp(hoje).timestamp() * 1000, line=dict(color="#64748B", width=1, dash="dot"),
                  annotation_text="Hoje", annotation_position="top")
    if res.data_limite:
        fig.add_trace(go.Scatter(
            x=[res.data_limite], y=[res.limite], mode="markers+text", name="Previsão de atingir o limite",
            marker=dict(color=COR_LIMITE, size=15, symbol="x"), text=[res.data_limite.strftime("%d/%m/%Y")],
            textposition="top center", textfont=dict(color=COR_LIMITE, size=13),
            hovertemplate="Limite previsto em %{x|%d/%m/%Y}<extra></extra>",
        ))

    fig.update_layout(
        height=480, margin=dict(l=10, r=10, t=30, b=10), plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
        legend=dict(orientation="h", yanchor="bottom", y=-0.32, x=0), hovermode="closest",
        xaxis=dict(title="Data", gridcolor="#EEF2F6", tickformat="%d/%m/%y"),
        yaxis=dict(title=f"{tipo.grandeza} ({un})", gridcolor="#EEF2F6"),
        separators=",.",
    )
    return fig


def grafico_vida_ativos(linhas: list[dict]) -> go.Figure:
    """Barras horizontais com a vida consumida (%) de cada ativo."""
    from .ui import CORES_STATUS

    linhas = sorted(linhas, key=lambda l: l["vida"])
    fig = go.Figure(go.Bar(
        x=[min(l["vida"], 120) for l in linhas], y=[l["tag"] for l in linhas], orientation="h",
        marker_color=[CORES_STATUS.get(l["status"], "#868E96") for l in linhas],
        text=[f"{l['vida']:.0f}%" for l in linhas], textposition="outside",
        hovertemplate="%{y}: %{x:.0f}% da vida consumida<extra></extra>",
    ))
    fig.add_vline(x=100, line=dict(color="#C92A2A", width=1.5, dash="dot"))
    fig.update_layout(height=max(220, 42 * len(linhas) + 60), margin=dict(l=10, r=30, t=10, b=10),
                      xaxis=dict(title="Vida consumida (%)", range=[0, 125], gridcolor="#EEF2F6"),
                      plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF", showlegend=False)
    return fig
