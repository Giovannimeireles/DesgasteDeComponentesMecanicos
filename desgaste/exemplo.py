"""Dados de exemplo para demonstração (fictícios)."""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np

from .armazenamento import agora_iso, novo_id


def _serie(ativo_id, inicio, dias, valores, intervencao_inicial=True, resp="Equipe preditiva"):
    meds = []
    for i, (d, v) in enumerate(zip(dias, valores)):
        meds.append({
            "id": novo_id(), "ativo_id": ativo_id, "data": (inicio + timedelta(days=int(d))).isoformat(),
            "valor": round(float(v), 3),
            "tipo_registro": "intervencao" if (i == 0 and intervencao_inicial) else "medicao",
            "responsavel": resp, "observacao": "Instalação (valor nominal)" if (i == 0 and intervencao_inicial) else "",
            "leituras": [round(float(v), 3)], "criado_em": agora_iso(),
        })
    return meds


def gerar(hoje: date | None = None) -> dict:
    hoje = hoje or date.today()
    rng = np.random.default_rng(7)
    ativos, meds = [], []

    def ativo(**k):
        a = {"id": novo_id(), "criado_em": agora_iso(), "alerta_pct": 80, "dias_alerta": 30, "dias_critico": 7,
             "dias_antecedencia": 15, "horas_dia": 24, "observacoes": "Exemplo fictício", **k}
        ativos.append(a)
        return a

    # 1) Corrente de elevador de canecas — alongamento quase linear
    a = ativo(tag="EC-01", nome="Corrente do elevador de canecas", area="Moagem de cimento",
              componente="Corrente", tipo="alongamento_corrente", unidade="%", nominal=0.0, limite=3.0,
              passo_nominal=152.4, n_passos=10)
    dias = np.arange(0, 300, 30)
    inicio = hoje - timedelta(days=int(dias[-1]) + 5)
    meds += _serie(a["id"], inicio, dias, 0.0065 * dias + rng.normal(0, 0.04, len(dias)) * (dias > 0))

    # 2) Dente da coroa do moinho — desgaste de espessura acelerando
    a = ativo(tag="MC-02", nome="Coroa do moinho de cimento (dente)", area="Moagem de cimento",
              componente="Engrenagem", tipo="espessura", unidade="mm", nominal=28.0, limite=22.0)
    dias = np.arange(0, 721, 60)
    inicio = hoje - timedelta(days=int(dias[-1]) + 10)
    meds += _serie(a["id"], inicio, dias, 28 - 0.0035 * dias - 0.0000035 * dias**2 + rng.normal(0, 0.05, len(dias)) * (dias > 0))

    # 3) Rolete de carga — diâmetro
    a = ativo(tag="TC-05", nome="Rolete de carga do TC-05", area="Expedição", componente="Rolete",
              tipo="diametro", unidade="mm", nominal=127.0, limite=121.0, horas_dia=16)
    dias = np.arange(0, 181, 30)
    inicio = hoje - timedelta(days=int(dias[-1]) + 3)
    meds += _serie(a["id"], inicio, dias, 127 - 0.030 * dias + rng.normal(0, 0.08, len(dias)) * (dias > 0))

    # 4) Martelo de britador — dois ciclos (recuperado por solda)
    a = ativo(tag="BR-01", nome="Martelos do britador de calcário", area="Britagem", componente="Martelo",
              tipo="espessura", unidade="mm", nominal=90.0, limite=60.0, horas_dia=18)
    inicio = hoje - timedelta(days=200)
    d1 = np.arange(0, 121, 20)
    meds += _serie(a["id"], inicio, d1, 90 - 0.21 * d1 + rng.normal(0, 0.4, len(d1)) * (d1 > 0))
    d2 = np.array([0, 25, 50, 70])
    ciclo2 = _serie(a["id"], inicio + timedelta(days=125), d2, 86 - 0.33 * d2 + rng.normal(0, 0.4, 4) * (d2 > 0))
    ciclo2[0]["observacao"] = "Recuperação por solda de revestimento duro"
    meds += ciclo2

    # 5) Bucha do mancal — folga com uma única medição (aguardando mais dados)
    a = ativo(tag="EX-03", nome="Bucha do mancal do exaustor", area="Forno", componente="Mancal",
              tipo="folga", unidade="mm", nominal=0.25, limite=0.80)
    meds += _serie(a["id"], hoje - timedelta(days=12), [0], [0.31], intervencao_inicial=False)

    return {"versao": 1, "ativos": ativos, "medicoes": meds}
