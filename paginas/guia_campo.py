"""Guia de medição em campo, com ilustrações por tipo de componente."""

import streamlit as st

from desgaste.ilustracoes import CORRENTE, DIAMETRO, ENGRENAGEM, ESTICADOR, FOLGA, SEGURANCA, ULTRASSOM
from desgaste.ui import cabecalho, passo, svg

cabecalho("Guia de medição em campo",
          "Uma boa previsão depende de medições repetíveis: mesmo ponto, mesmo instrumento, mesmo método.")

c1, c2 = st.columns([1, 1])
with c1:
    svg(SEGURANCA)
with c2:
    st.markdown("### Regras de ouro da medição preditiva")
    st.markdown("""
1. **Mesmo ponto sempre** — marque com tinta/punção e descreva o ponto no cadastro do ativo.
2. **Mesmo instrumento** e calibrado (confira o zero antes de medir).
3. **Limpe** a superfície: material incrustado, graxa e carepa falseiam a leitura.
4. **Faça 3 leituras** e lance todas separadas por `;` — o app escolhe o pior caso.
5. **Temperatura**: meça com a peça na temperatura ambiente sempre que possível.
6. **Registre no mesmo dia**, com responsável e observação (fotos ajudam muito).
""")

st.caption("Os valores de referência abaixo são orientativos. O critério de descarte oficial é o do fabricante e "
           "do plano de manutenção da unidade.")

abas = st.tabs(["⚙️ Dente de engrenagem", "🧱 Revestimentos e chapas", "⛓️ Correntes", "🛞 Roletes, rolos e eixos",
                "🎚️ Correias (esticador)", "🔩 Folgas"])

with abas[0]:
    a, b = st.columns([1, 1])
    with a:
        svg(ENGRENAGEM, "Paquímetro de dente: a régua vertical fixa a altura; as pontas medem a corda.")
    with b:
        st.markdown("**Instrumento:** paquímetro de dente de engrenagem (ou medição sobre k dentes com "
                    "micrômetro de pratos — *span measurement*).")
        passo(1, "Calcule ou pegue no desenho a <b>altura da cabeça</b> (h) e a <b>espessura cordal nominal</b>.")
        passo(2, "Ajuste a régua vertical em h e apoie-a no topo do dente.")
        passo(3, "Feche as pontas nos flancos e leia a espessura. Meça <b>3 dentes marcados</b> (a 120°).")
        passo(4, "Lance as leituras; use o <b>menor valor</b>. Tipo no app: <i>Desgaste de espessura</i>.")
        st.info("Desgaste costuma aparecer nos flancos ativos. Observe também pites, lascamento e marcas de "
                "contato — anote em observação.", icon="🔍")

with abas[1]:
    a, b = st.columns([1, 1])
    with a:
        svg(ULTRASSOM, "Medidor ultrassônico: mede a espessura pelo lado de fora, sem desmontar.")
    with b:
        st.markdown("**Onde usar:** revestimentos de moinho, chutes, ciclones, dutos, caçambas e chapas de desgaste.")
        passo(1, "Defina uma <b>malha de pontos</b> (ex.: 3 × 3) nas regiões de maior impacto e marque-os.")
        passo(2, "Calibre o aparelho no bloco padrão e ajuste a velocidade do som do material (aço).")
        passo(3, "Limpe, aplique gel e apoie o cabeçote perpendicular. Espere a leitura estabilizar.")
        passo(4, "Cadastre um ativo por região crítica ou lance o <b>menor valor</b> da malha.")
        st.info("Para liners internos com acesso pelo lado de dentro, use profundímetro/medidor de perfil a partir "
                "de uma referência fixa (ex.: parafuso de fixação).", icon="💡")

with abas[2]:
    a, b = st.columns([1, 1])
    with a:
        svg(CORRENTE, "Meça de centro a centro de pino, sobre o maior número de passos possível.")
    with b:
        st.markdown("**Instrumento:** trena de aço ou escala metálica. **Tipo no app:** *Alongamento de corrente*.")
        passo(1, "Com o equipamento bloqueado, deixe o ramo a ser medido <b>tensionado</b>.")
        passo(2, "Escolha N passos (ex.: 10) num trecho marcado. Meça L de centro de pino a centro de pino.")
        passo(3, "No app, escolha <i>Comprimento sobre N passos</i>, informe L, N e o passo — o % é calculado.")
        passo(4, "Repita em 2 ou 3 trechos e lance todos; o app registra o <b>maior</b> alongamento.")
        st.markdown("**Referência usual de descarte:** 2% a 3% de alongamento, conforme o tipo de corrente e "
                    "o fabricante. Corrente alongada passa a montar mal na roda dentada e acelera o desgaste dela.")

with abas[3]:
    a, b = st.columns([1, 1])
    with a:
        svg(DIAMETRO, "Fita Pi para diâmetros grandes; paquímetro/micrômetro para eixos e pinos.")
    with b:
        st.markdown("**Tipo no app:** *Desgaste de diâmetro*.")
        passo(1, "Diâmetros grandes (rolos, roletes): use <b>fita Pi</b> — ela já mostra o diâmetro. Com trena comum, "
                 "meça a circunferência e escolha <i>Circunferência</i> no app (D = C ÷ π).")
        passo(2, "Eixos e pinos: paquímetro ou micrômetro em <b>2 direções a 90°</b> e em <b>3 seções</b> "
                 "(extremidades e centro).")
        passo(3, "Lance todas as leituras e use o <b>menor valor</b>. Ovalização grande merece observação.")

with abas[4]:
    a, b = st.columns([1, 1])
    with a:
        svg(ESTICADOR, "O curso consumido do esticador acompanha o alongamento da correia.")
    with b:
        st.markdown("**Tipo no app:** *Alongamento de correia (curso do esticador)*.")
        passo(1, "Fixe uma <b>régua graduada</b> na estrutura do esticador, com o zero na posição de correia nova.")
        passo(2, "Leia a posição do carro/contrapeso <b>com o transportador parado e carregado da mesma forma</b>.")
        passo(3, "Cadastre o <b>limite</b> como o curso máximo útil (deixe margem para a próxima emenda).")
        st.info("Quando o curso acabar será preciso cortar e emendar a correia — registre isso como Intervenção.",
                icon="🧵")

with abas[5]:
    a, b = st.columns([1, 1])
    with a:
        svg(FOLGA, "Calibrador de lâminas: maior lâmina que passa com leve atrito.")
    with b:
        st.markdown("**Tipo no app:** *Aumento de folga*.")
        passo(1, "Mancal de deslizamento/bucha: com o eixo apoiado embaixo, insira lâminas no topo, nas duas "
                 "extremidades. Alternativa: fio de chumbo amassado e medido com micrômetro.")
        passo(2, "Folga entre dentes (backlash): relógio comparador no dente com o pinhão travado.")
        passo(3, "Lance o <b>maior valor</b> encontrado.")
