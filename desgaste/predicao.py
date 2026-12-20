"""Motor de predição: ajusta uma curva às medições e estima quando o limite será atingido.

Este módulo não depende do Streamlit — pode ser usado em scripts, notebooks e testes.

Conceitos
---------
- **Ciclo**: período entre duas intervenções (instalação, troca, recuperação por solda...).
  Só as medições do ciclo atual entram no ajuste, porque após uma intervenção a peça
  "recomeça" a se degradar.
- **Eixo do tempo**: dias corridos desde o início do ciclo. Horas de operação são obtidas
  multiplicando pelo regime do ativo (horas/dia).
- **Modelos**: linear (taxa constante), quadrático (aceleração/desaceleração) e
  exponencial (degradação que se acelera). No modo automático o linear é preferido e só é
  trocado se outro modelo explicar os dados claramente melhor (R² ajustado).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Callable

import numpy as np
from scipy import optimize, stats

from .tipos import obter_tipo

HORIZONTE_MAX_DIAS = 3650 * 2  # não projeta além de 20 anos
NIVEL_CONFIANCA = 0.90

MODELOS = {
    "auto": "Automático (recomendado)",
    "linear": "Linear — taxa constante",
    "quadratico": "Quadrático — taxa variável",
    "exponencial": "Exponencial — degradação acelerada",
}
MIN_PONTOS = {"linear": 2, "quadratico": 4, "exponencial": 3}
MIN_PONTOS_AUTO = {"quadratico": 6, "exponencial": 5}  # no modo automático exige mais pontos

STATUS_NORMAL = "Normal"
STATUS_ATENCAO = "Atenção"
STATUS_CRITICO = "Crítico"
STATUS_SEM_DADOS = "Dados insuficientes"


# ----------------------------------------------------------------------------- ajustes
@dataclass
class Ajuste:
    modelo: str
    f: Callable[[np.ndarray], np.ndarray]
    r2: float
    r2_ajustado: float
    n: int
    descricao: str
    banda: Callable[[np.ndarray], tuple[np.ndarray, np.ndarray]] | None = None


def _qualidade(y: np.ndarray, yhat: np.ndarray, k: int) -> tuple[float, float]:
    n = len(y)
    ss_res = float(np.sum((y - yhat) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-12 else 1.0
    gl = n - k - 1
    r2_aj = 1.0 - (1.0 - r2) * (n - 1) / gl if gl > 0 else r2
    return r2, r2_aj


def ajustar_linear(x: np.ndarray, y: np.ndarray) -> Ajuste | None:
    if len(x) < 2 or np.ptp(x) == 0:
        return None
    b, a = np.polyfit(x, y, 1)

    def f(t):
        return a + b * np.asarray(t, dtype=float)

    r2, r2_aj = _qualidade(y, f(x), 1)
    banda = None
    n = len(x)
    if n >= 3:
        s = float(np.sqrt(np.sum((y - f(x)) ** 2) / (n - 2)))
        xm = x.mean()
        sxx = float(np.sum((x - xm) ** 2))
        tcrit = float(stats.t.ppf(0.5 + NIVEL_CONFIANCA / 2, n - 2))

        def banda(t):
            t = np.asarray(t, dtype=float)
            meia = tcrit * s * np.sqrt(1.0 / n + (t - xm) ** 2 / sxx)
            return f(t) - meia, f(t) + meia

    return Ajuste("linear", f, r2, r2_aj, n, f"y = {a:.4g} {b:+.4g}·t", banda)


def ajustar_quadratico(x: np.ndarray, y: np.ndarray) -> Ajuste | None:
    if len(x) < MIN_PONTOS["quadratico"] or len(np.unique(x)) < 3:
        return None
    c2, c1, c0 = np.polyfit(x, y, 2)

    def f(t):
        t = np.asarray(t, dtype=float)
        return c0 + c1 * t + c2 * t**2

    r2, r2_aj = _qualidade(y, f(x), 2)
    return Ajuste("quadratico", f, r2, r2_aj, len(x), f"y = {c0:.4g} {c1:+.4g}·t {c2:+.4g}·t²")


def ajustar_exponencial(x: np.ndarray, y: np.ndarray, nominal: float, sentido: str) -> Ajuste | None:
    """Ajusta |y − nominal| = A·e^(B·t). Exige que todas as medições já tenham se afastado do nominal."""
    if len(x) < MIN_PONTOS["exponencial"]:
        return None
    sinal = 1.0 if sentido == "aumenta" else -1.0
    d = sinal * (y - nominal)
    if np.any(d <= 1e-9) or np.ptp(x) == 0:
        return None
    B, lnA = np.polyfit(x, np.log(d), 1)
    A = float(np.exp(lnA))

    def f(t):
        t = np.clip(np.asarray(t, dtype=float), -1e6, 1e6)
        return nominal + sinal * A * np.exp(np.clip(B * t, -50, 50))

    r2, r2_aj = _qualidade(y, f(x), 1)
    return Ajuste("exponencial", f, r2, r2_aj, len(x), f"|y − nominal| = {A:.4g}·e^({B:.4g}·t)")


def tempo_ate_limite(
    f: Callable[[np.ndarray], np.ndarray], limite: float, sentido: str, inicio: float,
    horizonte: float = HORIZONTE_MAX_DIAS,
) -> float | None:
    """Primeiro instante t ≥ ``inicio`` em que a curva atinge o limite (ou ``None``)."""
    sinal = 1.0 if sentido == "aumenta" else -1.0

    def h(t):
        return sinal * (np.asarray(f(t), dtype=float) - limite)

    grade = np.linspace(inicio, inicio + horizonte, 6000)
    valores = h(grade)
    if valores[0] >= 0:
        return float(inicio)
    idx = np.flatnonzero(valores >= 0)
    if idx.size == 0:
        return None
    i = int(idx[0])
    try:
        return float(optimize.brentq(lambda t: float(h(t)), grade[i - 1], grade[i]))
    except ValueError:
        return float(grade[i])


# ----------------------------------------------------------------------------- análise
@dataclass
class Resultado:
    status: str
    mensagem: str
    tipo: str
    sentido: str
    unidade: str
    nominal: float
    limite: float
    nivel_alerta: float
    n_pontos: int = 0
    modelo: str | None = None
    ajuste: Ajuste | None = None
    inicio_ciclo: date | None = None
    data_ultima: date | None = None
    valor_atual: float | None = None
    vida_consumida: float | None = None  # 0 = novo, 1 = no limite
    taxa_dia: float | None = None  # unidade/dia, positivo = degradando
    dias_restantes: float | None = None  # a partir de hoje
    horas_restantes: float | None = None
    data_limite: date | None = None
    data_otimista: date | None = None
    data_pessimista: date | None = None
    data_programar: date | None = None
    proxima_medicao: date | None = None
    usou_taxa_historica: bool = False
    alternativas: dict[str, dict] = field(default_factory=dict)
    ciclos: list[list[dict]] = field(default_factory=list)


def _data(v) -> date:
    if isinstance(v, date):
        return v
    return date.fromisoformat(str(v)[:10])


def separar_ciclos(medicoes: list[dict]) -> list[list[dict]]:
    """Divide as medições em ciclos. Uma intervenção sempre inicia um ciclo novo."""
    ordenadas = sorted(medicoes, key=lambda m: (_data(m["data"]), m.get("criado_em", "")))
    ciclos: list[list[dict]] = []
    for m in ordenadas:
        if not ciclos or m.get("tipo_registro") == "intervencao":
            ciclos.append([m])
        else:
            ciclos[-1].append(m)
    return ciclos


def vida_consumida(valor: float, nominal: float, limite: float) -> float:
    faixa = limite - nominal
    if abs(faixa) < 1e-12:
        return 0.0
    return (valor - nominal) / faixa


def nivel_alerta(nominal: float, limite: float, alerta_pct: float) -> float:
    return nominal + (limite - nominal) * alerta_pct / 100.0


def _melhor_ajuste(x, y, nominal, sentido, modelo) -> tuple[Ajuste | None, dict]:
    candidatos = {
        "linear": ajustar_linear(x, y),
        "quadratico": ajustar_quadratico(x, y),
        "exponencial": ajustar_exponencial(x, y, nominal, sentido),
    }
    disponiveis = {k: v for k, v in candidatos.items() if v is not None}
    if modelo != "auto":
        return disponiveis.get(modelo) or disponiveis.get("linear"), disponiveis
    escolhido = disponiveis.get("linear")
    for nome in ("quadratico", "exponencial"):
        alt = disponiveis.get(nome)
        if alt is None or escolhido is None:
            continue
        # só troca se reduzir bem o erro não explicado, com ajuste de boa qualidade e pontos suficientes
        if len(x) < MIN_PONTOS_AUTO[nome] or alt.r2_ajustado < 0.90:
            continue
        if (1 - alt.r2_ajustado) < 0.6 * (1 - escolhido.r2_ajustado) - 1e-6:
            escolhido = alt
    return escolhido, disponiveis


def analisar(ativo: dict, medicoes: list[dict], modelo: str = "auto", hoje: date | None = None) -> Resultado:
    """Analisa um ativo e devolve status, previsão de data limite e dados para o gráfico."""
    hoje = hoje or date.today()
    tipo = obter_tipo(ativo.get("tipo", ""))
    sentido = tipo.sentido
    nominal = float(ativo["nominal"])
    limite = float(ativo["limite"])
    alerta_pct = float(ativo.get("alerta_pct", 80))
    horas_dia = float(ativo.get("horas_dia", 24) or 24)
    antecedencia = int(ativo.get("dias_antecedencia", 15) or 0)
    dias_alerta = int(ativo.get("dias_alerta", 30) or 30)
    dias_critico = int(ativo.get("dias_critico", 7) or 7)

    res = Resultado(
        status=STATUS_SEM_DADOS, mensagem="Nenhuma medição registrada ainda.", tipo=tipo.chave,
        sentido=sentido, unidade=ativo.get("unidade") or tipo.unidade, nominal=nominal, limite=limite,
        nivel_alerta=nivel_alerta(nominal, limite, alerta_pct),
    )
    meds = [m for m in medicoes if m.get("ativo_id") == ativo.get("id")]
    if not meds:
        return res

    ciclos = separar_ciclos(meds)
    res.ciclos = ciclos
    atual = ciclos[-1]
    t0 = _data(atual[0]["data"])
    x = np.array([(_data(m["data"]) - t0).days for m in atual], dtype=float)
    y = np.array([float(m["valor"]) for m in atual], dtype=float)
    res.inicio_ciclo = t0
    res.n_pontos = len(atual)
    res.data_ultima = _data(atual[-1]["data"])
    res.valor_atual = float(y[-1])
    res.vida_consumida = vida_consumida(res.valor_atual, nominal, limite)
    sinal = 1.0 if sentido == "aumenta" else -1.0

    # ---- ajuste
    ajuste, disponiveis = _melhor_ajuste(x, y, nominal, sentido, modelo)
    if ajuste is None and len(ciclos) > 1:
        # Só 1 ponto no ciclo atual: usa a taxa média do ciclo anterior (ideia do script original)
        ant = ciclos[-2]
        xa = np.array([(_data(m["data"]) - _data(ant[0]["data"])).days for m in ant], dtype=float)
        ya = np.array([float(m["valor"]) for m in ant], dtype=float)
        aj_ant = ajustar_linear(xa, ya)
        if aj_ant is not None:
            taxa = float(aj_ant.f(1.0) - aj_ant.f(0.0))
            y0, x0 = float(y[-1]), float(x[-1])

            def f_hist(t, taxa=taxa, y0=y0, x0=x0):
                return y0 + taxa * (np.asarray(t, dtype=float) - x0)

            ajuste = Ajuste("linear", f_hist, float("nan"), float("nan"), 1,
                            f"taxa do ciclo anterior: {taxa:+.4g} {res.unidade}/dia")
            res.usou_taxa_historica = True

    if ajuste is None:
        res.mensagem = (
            "Medição salva. É preciso pelo menos 2 medições em datas diferentes neste ciclo "
            "para calcular a tendência."
        )
        res.proxima_medicao = res.data_ultima + timedelta(days=30)
        if sinal * (res.valor_atual - limite) >= 0:
            res.status, res.mensagem = STATUS_CRITICO, "O último valor medido já ultrapassou o limite!"
        return res

    res.ajuste = ajuste
    res.modelo = ajuste.modelo
    x_ult = float(x[-1])
    res.taxa_dia = sinal * float(ajuste.f(x_ult + 0.5) - ajuste.f(x_ult - 0.5))

    for nome, aj in disponiveis.items():
        tl = tempo_ate_limite(aj.f, limite, sentido, x_ult)
        res.alternativas[nome] = {
            "r2": aj.r2, "r2_ajustado": aj.r2_ajustado, "equacao": aj.descricao,
            "data_limite": (t0 + timedelta(days=tl)) if tl is not None else None,
        }

    t_lim = tempo_ate_limite(ajuste.f, limite, sentido, x_ult)
    if t_lim is not None:
        res.data_limite = t0 + timedelta(days=t_lim)
        res.dias_restantes = (t0 - hoje).days + t_lim
        res.horas_restantes = max(res.dias_restantes, 0) * horas_dia
        res.data_programar = res.data_limite - timedelta(days=antecedencia)
        if ajuste.banda is not None:
            inf, sup = (lambda t: ajuste.banda(t)[0]), (lambda t: ajuste.banda(t)[1])
            # banda "pior" chega antes no limite; banda "melhor" chega depois
            pior, melhor = (sup, inf) if sentido == "aumenta" else (inf, sup)
            tp = tempo_ate_limite(pior, limite, sentido, x_ult)
            to = tempo_ate_limite(melhor, limite, sentido, x_ult)
            res.data_pessimista = t0 + timedelta(days=tp) if tp is not None else None
            res.data_otimista = t0 + timedelta(days=to) if to is not None else None

    # ---- status
    ultrapassou = sinal * (res.valor_atual - limite) >= 0
    if ultrapassou:
        res.status = STATUS_CRITICO
        res.mensagem = "O último valor medido já atingiu ou ultrapassou o limite. Programe a intervenção imediatamente."
    elif res.dias_restantes is None:
        res.status = STATUS_NORMAL if res.vida_consumida < alerta_pct / 100 else STATUS_ATENCAO
        res.mensagem = "Sem tendência de degradação nas medições atuais — continue acompanhando."
    elif res.dias_restantes <= dias_critico:
        res.status = STATUS_CRITICO
        res.mensagem = "Previsão de atingir o limite em poucos dias."
    elif res.dias_restantes <= dias_alerta or res.vida_consumida >= alerta_pct / 100:
        res.status = STATUS_ATENCAO
        res.mensagem = "Componente se aproximando do limite. Programe a intervenção."
    else:
        res.status = STATUS_NORMAL
        res.mensagem = "Componente dentro da vida útil esperada."
    if res.usou_taxa_historica:
        res.mensagem += " (Previsão baseada na taxa do ciclo anterior — registre nova medição para confirmar.)"

    # ---- próxima medição sugerida: ~4 medições até o limite, entre 7 e 60 dias
    if res.dias_restantes is not None and res.dias_restantes > 0:
        intervalo = int(np.clip(res.dias_restantes / 4, 7, 60))
    else:
        intervalo = 7 if ultrapassou else 30
    res.proxima_medicao = max(res.data_ultima + timedelta(days=intervalo), hoje if ultrapassou else res.data_ultima)
    return res
