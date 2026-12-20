"""Testes do motor de predição e do armazenamento.  Rodar com:  pytest"""

from datetime import date, timedelta

import pytest

from desgaste import exemplo
from desgaste.armazenamento import RepositorioLocal, adicionar_ativo, adicionar_medicao
from desgaste.predicao import STATUS_CRITICO, STATUS_SEM_DADOS, analisar, separar_ciclos
from desgaste.tipos import TIPOS, alongamento_corrente

HOJE = date(2026, 12, 20)


def ativo(**k):
    base = {"id": "a1", "tag": "T", "nome": "Teste", "tipo": "espessura", "unidade": "mm", "nominal": 30.0,
            "limite": 24.0, "alerta_pct": 80, "horas_dia": 24, "dias_antecedencia": 15}
    return {**base, **k}


def med(dias_atras, valor, tipo="medicao"):
    return {"id": f"m{dias_atras}{valor}", "ativo_id": "a1", "data": (HOJE - timedelta(days=dias_atras)).isoformat(),
            "valor": valor, "tipo_registro": tipo}


def test_alongamento_corrente():
    assert alongamento_corrente(1524 * 1.02, 10, 152.4) == pytest.approx(2.0)


def test_sem_medicoes():
    assert analisar(ativo(), [], hoje=HOJE).status == STATUS_SEM_DADOS


def test_uma_medicao_fica_salva_mas_sem_previsao():
    r = analisar(ativo(), [med(0, 29.0)], hoje=HOJE)
    assert r.status == STATUS_SEM_DADOS and r.valor_atual == 29.0 and r.data_limite is None


def test_linear_espessura_preve_data_correta():
    # perde 0,1 mm/dia: de 30 a 24 leva 60 dias a partir do início
    meds = [med(20, 30.0, "intervencao"), med(10, 29.0), med(0, 28.0)]
    r = analisar(ativo(), meds, modelo="linear", hoje=HOJE)
    assert r.data_limite == HOJE + timedelta(days=40)
    assert r.taxa_dia == pytest.approx(0.1)
    assert r.dias_restantes == pytest.approx(40, abs=0.5)


def test_grandeza_que_aumenta():
    a = ativo(tipo="alongamento_corrente", unidade="%", nominal=0.0, limite=3.0)
    meds = [med(30, 0.0, "intervencao"), med(15, 0.5), med(0, 1.0)]
    r = analisar(a, meds, modelo="linear", hoje=HOJE)
    assert r.data_limite == HOJE + timedelta(days=60)


def test_limite_ultrapassado_e_critico():
    r = analisar(ativo(), [med(10, 25.0), med(0, 23.5)], hoje=HOJE)
    assert r.status == STATUS_CRITICO


def test_intervencao_inicia_novo_ciclo_e_usa_taxa_anterior():
    meds = [med(100, 30.0, "intervencao"), med(50, 27.5), med(40, 27.0), med(5, 29.5, "intervencao")]
    assert len(separar_ciclos(meds)) == 2
    r = analisar(ativo(), meds, hoje=HOJE)
    assert r.usou_taxa_historica and r.data_limite is not None


def test_dados_de_exemplo_analisam_sem_erro():
    d = exemplo.gerar(HOJE)
    for a in d["ativos"]:
        analisar(a, d["medicoes"], hoje=HOJE)


@pytest.mark.parametrize("chave", list(TIPOS))
def test_tipos_coerentes(chave):
    t = TIPOS[chave]
    assert (t.limite_padrao < t.nominal_padrao) == (t.sentido == "diminui")


def test_repositorio_local(tmp_path):
    repo = RepositorioLocal(tmp_path / "banco.json")
    repo.atualizar(lambda d: adicionar_ativo(d, ativo()), "cria")
    repo.atualizar(lambda d: adicionar_medicao(d, med(0, 29.0)), "mede")
    dados, _ = repo.ler()
    assert len(dados["ativos"]) == 1 and len(dados["medicoes"]) == 1
