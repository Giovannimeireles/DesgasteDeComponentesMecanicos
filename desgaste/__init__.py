"""Desgaste de Ativos — previsão de desgaste e alongamento de componentes mecânicos.

Pacote com a lógica do aplicativo, separada da interface (pasta ``paginas``):

- ``tipos``          : tipos de degradação suportados (espessura, alongamento, folga...)
- ``predicao``       : ajuste de curvas e cálculo do tempo até o limite (sem Streamlit)
- ``armazenamento``  : onde os dados ficam salvos (arquivo local ou repositório GitHub)
- ``estado``         : ponte entre o armazenamento e as páginas Streamlit
- ``graficos``       : gráficos Plotly
- ``ilustracoes``    : desenhos SVG usados nos guias
- ``ui``             : estilo visual e formatação (padrão brasileiro)
"""

__version__ = "2.0.0"
