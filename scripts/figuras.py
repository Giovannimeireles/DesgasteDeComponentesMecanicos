"""Gera as figuras didáticas de Como_Funciona/img.   Uso: python scripts/figuras.py
Requer: numpy e matplotlib."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

AZUL, VERDE, VERM, LARANJA, CINZA, TX = "#181897", "#8CC919", "#C62828", "#E07B00", "#8A90A0", "#1B1F3B"
VERDE_ESC = "#4E7A00"
SAIDA = Path(__file__).resolve().parent.parent / "Como_Funciona" / "img"
SAIDA.mkdir(parents=True, exist_ok=True)
nomes = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams.update({
    "font.family": next((n for n in ("Inter", "Roboto", "Open Sans", "DejaVu Sans") if n in nomes), "sans-serif"),
    "font.size": 12, "axes.edgecolor": CINZA, "axes.labelcolor": TX, "xtick.color": TX, "ytick.color": TX,
    "text.color": TX, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#E7E9F1", "axes.axisbelow": True, "figure.facecolor": "white", "savefig.dpi": 150,
    "axes.titleweight": "bold", "axes.titlesize": 14, "axes.titlelocation": "left"})


def salvar(fig, nome):
    fig.tight_layout()
    fig.savefig(SAIDA / f"{nome}.png")
    plt.close(fig)


def limite(ax, y, x, texto="limite"):
    ax.axhline(y, color=VERM, lw=2)
    ax.text(x, y, f" {texto}", color=VERM, va="bottom", weight="bold")


def curva(t, w, p):
    """Mesma conta do app: w(t) = a + b·t + c·t^p por mínimos quadrados."""
    M = np.column_stack([np.ones_like(t), t, t**p])
    return np.linalg.lstsq(M, w, rcond=None)[0]


# 1 ---------------------------------------------------------------- a ideia
fig, ax = plt.subplots(figsize=(8.4, 4.4))
t = np.array([0, 30, 60, 90.0]); y = np.array([30, 29.1, 28.0, 27.1])
ax.plot([0, 200], [30, 30 - 0.0325 * 200], "--", color=AZUL, lw=2.4)
ax.plot(t, y, "o", ms=11, color=AZUL, mec="white", mew=1.5)
limite(ax, 24, 1, "limite = 24 mm (hora de trocar)")
xl = 6 / 0.0325
ax.plot(xl, 24, "X", ms=15, color=VERM, mec="white")
ax.annotate("1. você mede a peça", (30, 29.1), (38, 30.3), color=AZUL, weight="bold", arrowprops=dict(arrowstyle="->", color=AZUL))
ax.annotate("2. o app encontra\na tendência", (125, 25.95), (128, 27.6), color=AZUL, weight="bold", arrowprops=dict(arrowstyle="->", color=AZUL))
ax.annotate("3. e avisa quando\nela chega no limite", (xl, 24), (138, 22.2), color=VERM, weight="bold", arrowprops=dict(arrowstyle="->", color=VERM))
ax.set(xlim=(-4, 205), ylim=(21.7, 31), xlabel="Tempo (dias)", ylabel="Espessura da peça (mm)", title="A ideia do app em uma figura")
salvar(fig, "fig1_ideia")

# 2 ---------------------------------------------------------------- mínimos quadrados
fig, axs = plt.subplots(1, 2, figsize=(10.4, 4.2), sharey=True)
t = np.array([0, 20, 40, 60, 80.0]); y = np.array([30, 29.3, 27.7, 27.4, 25.9])
b, a = np.polyfit(t, y, 1)
for ax, (a0, b0), tit, cor in ((axs[0], (29.0, -0.02), "Linha ruim: erros grandes", CINZA), (axs[1], (a, b), "Melhor linha: erros pequenos", AZUL)):
    ax.plot(t, a0 + b0 * t, color=cor, lw=2.6)
    for ti, yi in zip(t, y):
        ax.plot([ti, ti], [yi, a0 + b0 * ti], color=LARANJA, lw=4, solid_capstyle="butt")
    ax.plot(t, y, "o", ms=10, color=TX, mec="white")
    ax.set_title(tit); ax.set_xlabel("Tempo (dias)")
    ax.text(2, 25.35, f"soma dos erros² = {((y - a0 - b0 * t) ** 2).sum():.2f}".replace(".", ","), color=LARANJA, weight="bold")
axs[0].set_ylabel("Espessura (mm)"); axs[0].set_ylim(25, 30.6)
salvar(fig, "fig2_minimos_quadrados")

# 3 ---------------------------------------------------------------- os três formatos
fig, axs = plt.subplots(1, 3, figsize=(11, 3.9), sharey=True)
x = np.linspace(0, 100, 200); u = x / 100
for ax, y, tit, txt, cor in zip(axs, (30 - 6 * u, 30 - 6 * u**2, 30 - 6 * u**.5), ("Reta", "Acelerando", "Desacelerando"),
        ("gasta sempre\nno mesmo ritmo", "gasta cada vez\nmais rápido\n(o mais perigoso)", "gasta rápido no começo\ne depois acalma"), (AZUL, VERM, VERDE_ESC)):
    ax.plot(x, y, color=cor, lw=3)
    ax.set_title(tit, color=cor); ax.set_xlabel("Tempo")
    ax.text(*((3, 24.2) if tit == "Acelerando" else (40, 29.95)), txt, color=cor, va="bottom" if tit == "Acelerando" else "top")
    ax.set_xticks([]); ax.set_yticks([])
axs[0].set_ylabel("Espessura")
salvar(fig, "fig3_formatos")

# 4 ---------------------------------------------------------------- reta x curva com o mesmo dado
fig, ax = plt.subplots(figsize=(8.4, 4.6))
t = np.array([0, 100, 200, 300, 400, 500.0]); y = np.array([100, 99, 96, 91, 84, 75.0])
a, b, c = curva(t, 100 - y, 2); r = np.polyfit(t, y, 1)
x = np.linspace(0, 1130, 400)
xr = (50 - r[1]) / r[0]; xc = (50 / c) ** .5
ax.plot(x, np.polyval(r, x), "--", color=CINZA, lw=2, label="reta")
ax.plot(x, 100 - (a + b * x + c * x**2), color=AZUL, lw=3, label="curva")
ax.plot(t, y, "o", ms=10, color=TX, mec="white", label="medidas")
limite(ax, 50, 5, "limite = 50 mm")
ax.plot([xc, xr], [50, 50], "X", ms=14, color=VERM, mec="white")
ax.annotate(f"curva: {xc:.0f} h", (xc, 50), (xc - 215, 42), color=AZUL, weight="bold")
ax.annotate(f"reta: {xr:.0f} h\n(aviso tarde demais)", (xr, 50), (xr - 130, 63), color="#5D6374", weight="bold")
ax.set(xlim=(-15, 1130), ylim=(38, 105), xlabel="Horas de uso (h)", ylabel="Espessura (mm)", title="Por que a curva importa")
ax.legend(frameon=False, loc="upper right")
salvar(fig, "fig4_reta_curva")
print("curva", a, b, c, xc, "reta", xr)

# 8 ---------------------------------------------------------------- como o app decide se é curva
fig, axs = plt.subplots(1, 2, figsize=(10.4, 4.1), sharey=True)
for ax, meio, tit, cor in ((axs[0], 28.02, "Quase nada de barriga: reta", AZUL), (axs[1], 29.0, "Barriga grande: curva", VERM)):
    t = np.array([0, 50, 100.0]); y = np.array([30, meio, 26])
    ax.plot([0, 100], [30, 26], "--", color=CINZA, lw=1.8)
    if meio >= 29:
        a, b, c = curva(t, 30 - y, 2); x = np.linspace(0, 100, 100); ax.plot(x, 30 - (a + b * x + c * x**2), color=cor, lw=3)
        ax.annotate("", (50, 29.0), (50, 28), arrowprops=dict(arrowstyle="<->", color=LARANJA, lw=2.5))
        ax.text(47, 27.15, "barriga = 1 mm\n(25% do desgaste)", color="#B35F00", weight="bold", ha="right"); ax.annotate("", (49.4, 28.4), (36, 27.75), arrowprops=dict(arrowstyle="-", color=LARANJA))
    else:
        ax.plot([0, 100], [30, 26], color=cor, lw=3); ax.text(53, 28.35, "barriga = 0,02 mm\n(erro de medição)", color="#5D6374")
    ax.plot(t, y, "o", ms=11, color=TX, mec="white"); ax.set_title(tit, color=cor); ax.set_xlabel("Tempo (dias)")
axs[0].set_ylabel("Espessura (mm)")
salvar(fig, "fig8_barriga")

# 5 ---------------------------------------------------------------- pior cenário
fig, ax = plt.subplots(figsize=(8.4, 4.6))
t = np.array([0, 30, 60, 90.0]); y = np.array([30, 29.2, 28.1, 27.0])
b, a = np.polyfit(t, y, 1); xl = 90; ylast = a + b * xl
tl = (24 - a) / b; tp = xl + (tl - xl) / 1.5
x = np.linspace(xl, tl * 1.12, 50)
ax.plot([0, tl * 1.12], [a, a + b * tl * 1.12], "--", color=AZUL, lw=2.4)
ax.plot(x, ylast + b * 1.5 * (x - xl), color=LARANJA, lw=2)
ax.fill_between(x, a + b * x, ylast + b * 1.5 * (x - xl), color=LARANJA, alpha=.25)
ax.plot(t, y, "o", ms=10, color=TX, mec="white")
limite(ax, 24, 1, "limite")
ax.plot(tp, 24, "D", ms=11, color=LARANJA, mec="white"); ax.plot(tl, 24, "X", ms=14, color=AZUL, mec="white")
ax.annotate("pior caso\n(o app avisa\npor esta data)", (tp, 24), (tp - 50, 22.1), color="#B35F00", weight="bold", arrowprops=dict(arrowstyle="->", color=LARANJA))
ax.annotate("previsão", (tl, 24), (tl + 4, 24.9), color=AZUL, weight="bold", arrowprops=dict(arrowstyle="->", color=AZUL))
ax.set(xlim=(-3, tl * 1.12), ylim=(21.9, 30.6), xlabel="Tempo (dias)", ylabel="Espessura (mm)", title="Previsão e pior caso")
salvar(fig, "fig5_pior_caso")

# 6 ---------------------------------------------------------------- ciclos
fig, ax = plt.subplots(figsize=(8.4, 3.9))
t1 = np.array([0, 30, 60, 90, 120.0]); y1 = 30 - .05 * t1 + np.array([0, .1, -.1, .1, 0]); t2 = np.array([128, 158, 188.0]); y2 = 30 - .05 * (t2 - 128) + np.array([0, -.1, .1])
ax.plot(t1, y1, "o-", color=CINZA, ms=9, lw=1.6); ax.plot(t2, y2, "o-", color=AZUL, ms=9, lw=2.4)
ax.plot([188, 250], [27, 23.9], "--", color=AZUL, lw=2.2)
ax.plot([120, 128], [24, 30], ":", color=VERDE_ESC, lw=2.5)
ax.annotate("peça trocada:\na conta recomeça", (124, 27.5), (12, 24.5), color=VERDE_ESC, weight="bold", arrowprops=dict(arrowstyle="->", color=VERDE_ESC))
ax.text(8, 30.3, "peça antiga (não entra mais na conta)", color="#5D6374"); ax.text(140, 30.3, "peça nova", color=AZUL, weight="bold")
limite(ax, 24, 200, "limite"); ax.set(xlim=(-4, 252), ylim=(23.2, 31.2), xlabel="Tempo (dias)", ylabel="Espessura (mm)", title="Troquei a peça: começa um novo ciclo")
salvar(fig, "fig6_ciclos")

# 7 ---------------------------------------------------------------- dias x horas
fig, axs = plt.subplots(1, 2, figsize=(10.8, 4), sharey=True)
dias = np.array([0, 15, 30, 60, 75, 90.0]); horas = np.array([0, 240, 480, 480, 720, 960.0]); y = 30 - horas * .0042
axs[0].axvspan(30, 60, color="#E7E9F1"); axs[0].text(45, 29.7, "máquina\nparada", ha="center", va="top", color="#5D6374")
axs[0].plot(dias, y, "o-", color=CINZA, ms=9, lw=2); axs[0].set(title="Contando em dias", xlabel="Dias corridos", ylabel="Espessura (mm)")
axs[1].plot(horas, y, "o-", color=VERDE_ESC, ms=9, lw=2.6); axs[1].set(title="Contando em horas de uso", xlabel="Horas de uso desde a 1ª medida (h)")
axs[0].text(1, 26.3, "a parada\nentorta a linha", color="#5D6374"); axs[1].text(20, 26.3, "o ritmo real\naparece", color=VERDE_ESC, weight="bold")
salvar(fig, "fig7_dias_horas")
