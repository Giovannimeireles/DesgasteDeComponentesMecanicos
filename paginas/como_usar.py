"""Manual de uso do aplicativo."""

import streamlit as st

from desgaste.ilustracoes import FLUXO_APP, LEITURA_GRAFICO
from desgaste.ui import cabecalho, passo, selo_status, svg

cabecalho("Como usar o app", "Do cadastro do componente à data de programar a intervenção, em 4 passos.")

svg(FLUXO_APP)
st.write("")

c1, c2 = st.columns(2)
with c1:
    st.markdown("### Passo a passo")
    passo(1, "<b>Cadastre o ativo</b> em <i>Ativos</i>: TAG, tipo de degradação (espessura, diâmetro, "
             "alongamento de corrente, curso do esticador, folga ou outro), valor <b>nominal</b> (peça nova) e "
             "<b>limite</b> de condenação. Se souber a data de instalação, deixe marcada a opção de registrar o "
             "valor nominal como ponto inicial.")
    passo(2, "<b>Meça em campo</b> seguindo o <i>Guia de medição em campo</i>: sempre no mesmo ponto, com o mesmo "
             "instrumento e o equipamento bloqueado.")
    passo(3, "<b>Registre a medição</b> em <i>Registrar medição</i>. Pode digitar várias leituras separadas por "
             "<code>;</code> — o app usa o pior caso (ou a média, se preferir). Para correntes, digite o comprimento "
             "sobre N passos e o app calcula o alongamento.")
    passo(4, "<b>Analise e programe</b> em <i>Análise preditiva</i>: veja a curva, a data prevista para atingir o "
             "limite, a faixa provável e a data limite para programar a intervenção. O <i>Painel</i> mostra todos "
             "os ativos ordenados por urgência.")
with c2:
    svg(LEITURA_GRAFICO, "Pontos = medições · tracejado = tendência · faixa = incerteza · X = limite previsto")

st.markdown("### O que significam os status")
st.markdown(
    f"""
| Status | Quando aparece | O que fazer |
|---|---|---|
| {selo_status('Normal')} | Dentro da vida útil e longe do limite | Seguir medindo na data sugerida |
| {selo_status('Atenção')} | Vida consumida acima do nível de alerta (padrão 80%) **ou** limite previsto em menos de 30 dias | Programar a intervenção, comprar peça |
| {selo_status('Crítico')} | Limite já atingido **ou** previsto em menos de 7 dias | Agir imediatamente |
| {selo_status('Dados insuficientes')} | Só existe 1 medição no ciclo atual | Fazer a próxima medição — o primeiro valor já está salvo |
""", unsafe_allow_html=True)
st.caption("Os prazos de atenção, crítico e antecedência podem ser ajustados por ativo em *Ativos › Ajustes de alerta*.")

st.markdown("### Como o app calcula a previsão")
st.markdown("""
- **Ciclos:** cada *intervenção* (instalação, troca, recuperação por solda) inicia um ciclo novo. Só as medições do
  ciclo atual entram na conta; os ciclos anteriores aparecem em cinza no gráfico para comparação.
- **Modelos de tendência:**
  - *Linear* — taxa constante. É o padrão e o mais robusto com poucos pontos (mínimo 2).
  - *Quadrático* — taxa que aumenta ou diminui com o tempo (mínimo 4 pontos; no automático, 6).
  - *Exponencial* — degradação que se acelera (mínimo 3 pontos já afastados do nominal; no automático, 5).
  - No modo **Automático** o linear só é trocado se outro modelo reduzir bem o erro (R² ajustado).
- **Faixa provável:** intervalo de confiança de 90% da reta (modelo linear, a partir de 3 pontos). Quanto mais
  espalhadas as medições, mais larga a faixa.
- **Só 1 medição após uma intervenção?** O app usa a taxa do ciclo anterior para dar uma previsão provisória.
- **Próxima medição sugerida:** cerca de ¼ do tempo restante (entre 7 e 60 dias), para ter ~4 pontos até o limite.
""")

st.markdown("### Perguntas frequentes")
faq = {
    "Fiz só uma medição hoje. Perdi alguma coisa?":
        "Não. A medição fica salva. Na próxima inspeção, registre o novo valor e o gráfico de tendência aparece.",
    "Troquei (ou recuperei) a peça. O que faço?":
        "Registre uma medição do tipo **Intervenção** com o valor medido logo após o serviço. O app inicia um ciclo "
        "novo e não mistura com o desgaste da peça antiga.",
    "Digitei um valor errado.":
        "Em *Registrar medição › Histórico › Corrigir ou excluir uma medição* dá para ajustar data, valor e tipo.",
    "Várias pessoas podem usar ao mesmo tempo?":
        "Sim. Os dados ficam num único banco compartilhado (repositório GitHub). Cada alteração vira um registro "
        "no histórico, com data e descrição — dá para ver quem mudou o quê e voltar versões.",
    "Posso usar no celular em campo?":
        "Sim, o site se adapta à tela do celular. Se estiver sem sinal, anote na planilha de campo (em *Dados e "
        "backup*) e lance depois.",
    "Como tiro os dados para Excel?":
        "Em *Dados e backup* (tudo) ou no botão *Relatório do ativo* na Análise preditiva (um ativo).",
    "A previsão está estranha.":
        "Confira se não há medição fora do padrão (outro ponto, outro instrumento, unidade errada) e se as "
        "intervenções estão marcadas. Experimente o modelo *Linear* no seletor de modelo.",
}
for pergunta, resposta in faq.items():
    with st.expander(pergunta):
        st.write(resposta)
