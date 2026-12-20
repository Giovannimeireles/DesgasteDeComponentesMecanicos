"""Tipos de degradação suportados pelo aplicativo.

Para adicionar um novo tipo, basta incluir um item em ``TIPOS``.
- ``sentido = "diminui"``: a grandeza cai com o uso (ex.: espessura, diâmetro).
- ``sentido = "aumenta"``: a grandeza cresce com o uso (ex.: alongamento, folga).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TipoDegradacao:
    chave: str
    nome: str
    sentido: str  # "diminui" | "aumenta"
    unidade: str
    grandeza: str
    exemplos: str
    instrumento: str
    nominal_padrao: float
    limite_padrao: float
    rotulo_nominal: str
    rotulo_limite: str
    usa_calculo_corrente: bool = False


TIPOS: dict[str, TipoDegradacao] = {
    t.chave: t
    for t in [
        TipoDegradacao(
            chave="espessura",
            nome="Desgaste de espessura",
            sentido="diminui",
            unidade="mm",
            grandeza="Espessura",
            exemplos="Dentes de engrenagem/coroa, revestimentos (liners) de moinho, chapas de desgaste de chute, martelos de britador, caçambas",
            instrumento="Paquímetro de dente, paquímetro comum ou medidor ultrassônico de espessura",
            nominal_padrao=30.0,
            limite_padrao=24.0,
            rotulo_nominal="Espessura nominal (nova)",
            rotulo_limite="Espessura mínima permitida",
        ),
        TipoDegradacao(
            chave="diametro",
            nome="Desgaste de diâmetro",
            sentido="diminui",
            unidade="mm",
            grandeza="Diâmetro",
            exemplos="Roletes de transportador, rolos de prensa ou moinho vertical, eixos, rodas, polias, pinos",
            instrumento="Fita Pi (circunferência), micrômetro externo ou paquímetro",
            nominal_padrao=127.0,
            limite_padrao=121.0,
            rotulo_nominal="Diâmetro nominal (novo)",
            rotulo_limite="Diâmetro mínimo permitido",
        ),
        TipoDegradacao(
            chave="alongamento_corrente",
            nome="Alongamento de corrente",
            sentido="aumenta",
            unidade="%",
            grandeza="Alongamento",
            exemplos="Correntes de elevador de canecas, transportador de arraste (redler), transportador de taliscas, correntes de transmissão",
            instrumento="Trena ou escala metálica sobre N passos (centro a centro dos pinos)",
            nominal_padrao=0.0,
            limite_padrao=3.0,
            rotulo_nominal="Alongamento inicial (corrente nova)",
            rotulo_limite="Alongamento máximo permitido",
            usa_calculo_corrente=True,
        ),
        TipoDegradacao(
            chave="esticador",
            nome="Alongamento de correia (curso do esticador)",
            sentido="aumenta",
            unidade="mm",
            grandeza="Curso do esticador",
            exemplos="Correias transportadoras com esticador por gravidade ou parafuso, correias de elevador",
            instrumento="Régua/escala fixada na estrutura do esticador",
            nominal_padrao=0.0,
            limite_padrao=600.0,
            rotulo_nominal="Posição inicial do esticador",
            rotulo_limite="Curso máximo disponível",
        ),
        TipoDegradacao(
            chave="folga",
            nome="Aumento de folga",
            sentido="aumenta",
            unidade="mm",
            grandeza="Folga",
            exemplos="Folga de mancal de deslizamento/bucha, folga entre dentes (backlash), folga rolo × mesa, folga de acoplamento",
            instrumento="Calibrador de lâminas (cálibre de folga), relógio comparador ou fio de chumbo",
            nominal_padrao=0.20,
            limite_padrao=0.80,
            rotulo_nominal="Folga de montagem (nova)",
            rotulo_limite="Folga máxima permitida",
        ),
        TipoDegradacao(
            chave="personalizado_diminui",
            nome="Outro — grandeza que diminui",
            sentido="diminui",
            unidade="mm",
            grandeza="Valor medido",
            exemplos="Qualquer medida que cai com o uso (altura de lona de freio, altura de raspador, etc.)",
            instrumento="Conforme a grandeza",
            nominal_padrao=10.0,
            limite_padrao=5.0,
            rotulo_nominal="Valor inicial",
            rotulo_limite="Valor mínimo permitido",
        ),
        TipoDegradacao(
            chave="personalizado_aumenta",
            nome="Outro — grandeza que aumenta",
            sentido="aumenta",
            unidade="mm",
            grandeza="Valor medido",
            exemplos="Qualquer medida que cresce com o uso (profundidade de sulco, empeno, trinca monitorada, etc.)",
            instrumento="Conforme a grandeza",
            nominal_padrao=0.0,
            limite_padrao=5.0,
            rotulo_nominal="Valor inicial",
            rotulo_limite="Valor máximo permitido",
        ),
    ]
}


def obter_tipo(chave: str) -> TipoDegradacao:
    return TIPOS.get(chave, TIPOS["personalizado_diminui"])


def alongamento_corrente(comprimento_medido_mm: float, n_passos: int, passo_nominal_mm: float) -> float:
    """Alongamento percentual de uma corrente medido sobre ``n_passos`` passos.

    alongamento (%) = (L_medido − N × passo) / (N × passo) × 100
    """
    if n_passos <= 0 or passo_nominal_mm <= 0:
        raise ValueError("Número de passos e passo nominal precisam ser maiores que zero.")
    referencia = n_passos * passo_nominal_mm
    return (comprimento_medido_mm - referencia) / referencia * 100.0


def diametro_por_circunferencia(circunferencia_mm: float) -> float:
    """Converte circunferência medida com fita em diâmetro (D = C / π)."""
    import math

    return circunferencia_mm / math.pi
