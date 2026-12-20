"""Ilustrações SVG (desenhadas para este projeto) usadas no guia de campo e no manual do app."""

_FONTE = 'font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif"'
_DEFS = """
<defs>
  <marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M0,0 L10,5 L0,10 z" fill="#1F2937"/>
  </marker>
  <marker id="setaL" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M0,0 L10,5 L0,10 z" fill="#C2410C"/>
  </marker>
  <pattern id="hach" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <line x1="0" y1="0" x2="0" y2="8" stroke="#94A3B8" stroke-width="2"/>
  </pattern>
</defs>"""


def _svg(conteudo: str, w: int = 480, h: int = 300) -> str:
    estilo = "<style>text{paint-order:stroke;stroke:#F8FAFC;stroke-width:3px;stroke-linejoin:round}</style>"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" {_FONTE}>'
            f'{estilo}{_DEFS}<rect width="{w}" height="{h}" fill="#F8FAFC"/>{conteudo}</svg>')


def _dente(c: float, tracejado: bool = False) -> str:
    estilo = 'fill="none" stroke="#64748B" stroke-dasharray="5 4" stroke-width="1.5"' if tracejado else \
        'fill="#CBD5E1" stroke="#475569" stroke-width="2"'
    return f'<path d="M{c-35},232 L{c-18},132 Q{c},124 {c+18},132 L{c+35},232 Z" {estilo}/>'


ENGRENAGEM = _svg(f"""
<rect x="40" y="232" width="400" height="60" fill="#CBD5E1" stroke="#475569" stroke-width="2"/>
<rect x="40" y="232" width="400" height="60" fill="url(#hach)" opacity=".5"/>
{_dente(140)}{_dente(240)}
<path d="M305,232 L322,138 Q340,131 358,138 L375,232 Z" fill="#CBD5E1" stroke="#475569" stroke-width="2"/>
{_dente(340, True)}
<line x1="40" y1="186" x2="440" y2="186" stroke="#2563EB" stroke-dasharray="8 5" stroke-width="1.5"/>
<text x="436" y="180" font-size="12" fill="#2563EB" text-anchor="end">linha primitiva</text>
<!-- paquímetro de dente -->
<rect x="150" y="52" width="180" height="14" rx="3" fill="#F59E0B" stroke="#92400E" stroke-width="1.5"/>
<rect x="236" y="66" width="8" height="58" fill="#FBBF24" stroke="#92400E" stroke-width="1.2"/>
<path d="M207,66 L207,180 L214,186 L214,66 Z" fill="#FBBF24" stroke="#92400E" stroke-width="1.2"/>
<path d="M273,66 L273,180 L266,186 L266,66 Z" fill="#FBBF24" stroke="#92400E" stroke-width="1.2"/>
<line x1="214" y1="206" x2="266" y2="206" stroke="#C2410C" stroke-width="2" marker-start="url(#setaL)" marker-end="url(#setaL)"/>
<text x="240" y="224" font-size="12.5" fill="#C2410C" text-anchor="middle" font-weight="700">espessura</text>
<line x1="250" y1="70" x2="250" y2="124" stroke="#1F2937" stroke-width="1" marker-start="url(#seta)" marker-end="url(#seta)"/>
<text x="338" y="80" font-size="12" fill="#1F2937">h = altura da cabeça</text>
<text x="338" y="95" font-size="11" fill="#475569">(régua vertical fixa)</text>
<line x1="336" y1="86" x2="256" y2="96" stroke="#1F2937" stroke-width=".8"/>
<text x="384" y="150" font-size="11" fill="#475569">- - original</text>
<text x="384" y="164" font-size="11" fill="#475569">— desgastado</text>
<text x="20" y="30" font-size="15" font-weight="700" fill="#1F2937">Espessura do dente na linha primitiva</text>
""")

ULTRASSOM = _svg("""
<text x="20" y="30" font-size="15" font-weight="700" fill="#1F2937">Medição ultrassônica de espessura</text>
<path d="M30,120 L450,120 L450,190 Q410,205 370,186 Q320,168 280,198 Q230,222 190,192 Q140,168 100,196 Q65,214 30,190 Z"
      fill="#CBD5E1" stroke="#475569" stroke-width="2"/>
<path d="M30,120 L450,120 L450,190 Q410,205 370,186 Q320,168 280,198 Q230,222 190,192 Q140,168 100,196 Q65,214 30,190 Z"
      fill="url(#hach)" opacity=".45"/>
<path d="M30,214 L450,214" stroke="#64748B" stroke-dasharray="6 4"/>
<text x="446" y="232" font-size="11.5" fill="#475569" text-anchor="end">espessura original (lado do material)</text>
<ellipse cx="240" cy="118" rx="26" ry="5" fill="#93C5FD" opacity=".9"/>
<rect x="226" y="70" width="28" height="46" rx="5" fill="#1F2937"/>
<path d="M240,70 C240,50 300,45 330,58" stroke="#1F2937" stroke-width="3" fill="none"/>
<rect x="330" y="40" width="120" height="58" rx="8" fill="#334155"/>
<rect x="340" y="50" width="100" height="30" rx="4" fill="#A7F3D0"/>
<text x="390" y="72" font-size="18" font-weight="700" fill="#064E3B" text-anchor="middle">18,4 mm</text>
<path d="M233,126 l0,72 M247,126 l0,72" stroke="#2563EB" stroke-width="1.6" stroke-dasharray="3 3"/>
<line x1="262" y1="122" x2="262" y2="198" stroke="#C2410C" stroke-width="2" marker-start="url(#setaL)" marker-end="url(#setaL)"/>
<text x="270" y="160" font-size="12.5" fill="#C2410C" font-weight="700">remanescente</text>
<text x="30" y="108" font-size="12" fill="#1F2937">Lado externo (acesso do inspetor)</text>
<text x="150" y="62" font-size="12" fill="#2563EB" text-anchor="end">gel acoplante</text>
<line x1="152" y1="60" x2="216" y2="116" stroke="#2563EB" stroke-width=".8"/>
<text x="30" y="262" font-size="12" fill="#475569">Limpe a superfície, aplique gel e mantenha o cabeçote perpendicular.</text>
<text x="30" y="280" font-size="12" fill="#475569">Use sempre os mesmos pontos (malha marcada com tinta).</text>
""")


def _corrente() -> str:
    partes = []
    pinos = [45 + 55 * i for i in range(8)]
    for i in range(7):
        x1, x2 = pinos[i], pinos[i + 1]
        if i % 2 == 0:
            partes.append(f'<rect x="{x1-16}" y="132" width="{x2-x1+32}" height="36" rx="18" fill="#94A3B8" stroke="#334155" stroke-width="2"/>')
        else:
            partes.append(f'<rect x="{x1-12}" y="137" width="{x2-x1+24}" height="26" rx="13" fill="#CBD5E1" stroke="#334155" stroke-width="2"/>')
    for x in pinos:
        partes.append(f'<circle cx="{x}" cy="150" r="7" fill="#1F2937"/>')
    return "".join(partes)


CORRENTE = _svg(f"""
<text x="20" y="30" font-size="15" font-weight="700" fill="#1F2937">Alongamento de corrente sobre N passos</text>
{_corrente()}
<line x1="45" y1="118" x2="45" y2="86" stroke="#C2410C" stroke-width="1.2"/>
<line x1="375" y1="118" x2="375" y2="86" stroke="#C2410C" stroke-width="1.2"/>
<line x1="45" y1="92" x2="375" y2="92" stroke="#C2410C" stroke-width="2" marker-start="url(#setaL)" marker-end="url(#setaL)"/>
<text x="210" y="80" font-size="12.5" fill="#C2410C" text-anchor="middle" font-weight="700">L medido sobre N = 6 passos (centro a centro dos pinos)</text>
<line x1="375" y1="184" x2="430" y2="184" stroke="#1F2937" stroke-width="1.4" marker-start="url(#seta)" marker-end="url(#seta)"/>
<text x="402" y="202" font-size="12" fill="#1F2937" text-anchor="middle">p</text>
<text x="350" y="202" font-size="11.5" fill="#475569" text-anchor="end">p = passo nominal (catálogo)</text>
<rect x="40" y="220" width="400" height="44" rx="8" fill="#FFF7ED" stroke="#FDBA74"/>
<text x="240" y="247" font-size="15" text-anchor="middle" fill="#7C2D12" font-weight="700">Alongamento (%) = (L − N·p) ÷ (N·p) × 100</text>
<text x="240" y="282" font-size="12" text-anchor="middle" fill="#475569">Meça no ramo tensionado, sempre no mesmo trecho marcado.</text>
<text x="240" y="296" font-size="12" text-anchor="middle" fill="#475569">Quanto maior N, mais precisa a medição.</text>
""")

DIAMETRO = _svg("""
<text x="20" y="30" font-size="15" font-weight="700" fill="#1F2937">Desgaste de diâmetro</text>
<circle cx="150" cy="172" r="84" fill="#CBD5E1" stroke="#475569" stroke-width="2"/>
<circle cx="150" cy="172" r="20" fill="#94A3B8" stroke="#475569" stroke-width="2"/>
<circle cx="150" cy="172" r="90" fill="none" stroke="#F59E0B" stroke-width="7" stroke-dasharray="510 56"/>
<rect x="205" y="100" width="36" height="15" rx="3" fill="#F59E0B" transform="rotate(48 223 107)"/>
<text x="150" y="285" font-size="12" text-anchor="middle" fill="#7C2D12" font-weight="700">Fita Pi: lê o diâmetro direto</text>
<text x="20" y="56" font-size="11.5" fill="#475569">(ou meça a circunferência C e faça D = C ÷ π)</text>
<circle cx="370" cy="175" r="48" fill="#CBD5E1" stroke="#475569" stroke-width="2"/>
<line x1="370" y1="120" x2="370" y2="230" stroke="#2563EB" stroke-dasharray="4 3"/>
<line x1="315" y1="175" x2="425" y2="175" stroke="#2563EB" stroke-dasharray="4 3"/>
<rect x="312" y="86" width="116" height="12" rx="3" fill="#F59E0B" stroke="#92400E"/>
<path d="M316,98 L316,175 L322,175 L322,98 Z" fill="#FBBF24" stroke="#92400E"/>
<path d="M424,98 L424,175 L418,175 L418,98 Z" fill="#FBBF24" stroke="#92400E"/>
<text x="370" y="250" font-size="12" text-anchor="middle" fill="#1F2937" font-weight="700">Paquímetro / micrômetro</text>
<text x="370" y="266" font-size="11.5" text-anchor="middle" fill="#475569">2 direções a 90° × 3 seções</text>
<text x="370" y="282" font-size="11.5" text-anchor="middle" fill="#475569">registre o MENOR valor</text>
""")

FOLGA = _svg("""
<text x="20" y="30" font-size="15" font-weight="700" fill="#1F2937">Folga radial com calibrador de lâminas</text>
<circle cx="170" cy="165" r="100" fill="#CBD5E1" stroke="#475569" stroke-width="2"/>
<circle cx="170" cy="165" r="100" fill="url(#hach)" opacity=".5"/>
<circle cx="170" cy="165" r="72" fill="#FFFFFF" stroke="#475569" stroke-width="2"/>
<circle cx="170" cy="177" r="60" fill="#94A3B8" stroke="#334155" stroke-width="2"/>
<rect x="108" y="96" width="124" height="5" fill="#F59E0B" stroke="#92400E" stroke-width=".8" transform="rotate(-3 170 98)"/>
<rect x="230" y="88" width="120" height="16" rx="4" fill="#F59E0B" stroke="#92400E" transform="rotate(-3 290 96)"/>
<text x="292" y="84" font-size="12" fill="#7C2D12" font-weight="700">calibrador de lâminas</text>
<line x1="170" y1="94" x2="170" y2="116" stroke="#C2410C" stroke-width="2" marker-start="url(#setaL)" marker-end="url(#setaL)"/>
<text x="292" y="140" font-size="13" fill="#C2410C" font-weight="700">folga</text>
<line x1="290" y1="136" x2="180" y2="106" stroke="#C2410C" stroke-width=".8"/>
<text x="170" y="182" font-size="12" fill="#1F2937" text-anchor="middle">eixo</text>
<text x="292" y="190" font-size="12" fill="#475569">Bucha / mancal</text>
<text x="292" y="226" font-size="11.5" fill="#475569">Folga = maior lâmina que entra</text>
<text x="292" y="242" font-size="11.5" fill="#475569">com leve atrito. Eixo apoiado</text>
<text x="292" y="258" font-size="11.5" fill="#475569">embaixo, meça no topo, nas</text>
<text x="292" y="274" font-size="11.5" fill="#475569">duas extremidades.</text>
""")

ESTICADOR = _svg("""
<text x="20" y="30" font-size="15" font-weight="700" fill="#1F2937">Curso do esticador (alongamento de correia)</text>
<rect x="120" y="50" width="14" height="230" fill="#64748B"/>
<rect x="276" y="50" width="14" height="230" fill="#64748B"/>
<circle cx="205" cy="80" r="26" fill="#CBD5E1" stroke="#334155" stroke-width="2"/>
<path d="M60,54 L179,74 M60,106 L179,86" stroke="#1F2937" stroke-width="6" fill="none"/>
<path d="M179,74 A26,26 0 1 1 179,86" stroke="#1F2937" stroke-width="6" fill="none"/>
<path d="M231,80 L231,170 M179,86 L179,170" stroke="#1F2937" stroke-width="6"/>
<rect x="160" y="168" width="90" height="70" rx="4" fill="#94A3B8" stroke="#334155" stroke-width="2"/>
<rect x="160" y="168" width="90" height="70" fill="url(#hach)" opacity=".5"/>
<text x="205" y="208" font-size="12" text-anchor="middle" fill="#1F2937" font-weight="700">contrapeso</text>
<rect x="300" y="60" width="26" height="210" fill="#FEF3C7" stroke="#92400E"/>
<g stroke="#92400E" stroke-width="1">
<line x1="300" y1="70" x2="314" y2="70"/><line x1="300" y1="110" x2="314" y2="110"/><line x1="300" y1="150" x2="314" y2="150"/>
<line x1="300" y1="190" x2="314" y2="190"/><line x1="300" y1="230" x2="314" y2="230"/><line x1="300" y1="262" x2="314" y2="262"/></g>
<text x="332" y="74" font-size="11" fill="#92400E">0</text><text x="332" y="266" font-size="11" fill="#92400E">curso máx.</text>
<path d="M250,190 L298,190" stroke="#C2410C" stroke-width="2.5" marker-end="url(#setaL)"/>
<text x="340" y="176" font-size="12.5" fill="#C2410C" font-weight="700">leitura atual</text>
<text x="340" y="194" font-size="11.5" fill="#475569">anote a posição do</text>
<text x="340" y="210" font-size="11.5" fill="#475569">carro na régua fixa</text>
""")

SEGURANCA = _svg("""
<rect x="20" y="20" width="440" height="160" rx="14" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="2"/>
<path d="M70,90 L70,70 A30,30 0 0 1 130,70 L130,90" fill="none" stroke="#7F1D1D" stroke-width="10"/>
<rect x="55" y="88" width="90" height="70" rx="10" fill="#DC2626"/>
<circle cx="100" cy="115" r="9" fill="#7F1D1D"/><rect x="96" y="118" width="8" height="20" fill="#7F1D1D"/>
<text x="165" y="58" font-size="16" font-weight="800" fill="#7F1D1D">Segurança antes de medir</text>
<text x="165" y="86" font-size="13" fill="#7F1D1D">• Bloqueio e etiquetagem (LOTO)</text>
<text x="165" y="108" font-size="13" fill="#7F1D1D">• Permissão de trabalho / APR</text>
<text x="165" y="130" font-size="13" fill="#7F1D1D">• EPIs, peças quentes, espaço confinado</text>
<text x="165" y="152" font-size="13" fill="#7F1D1D">• Teste de energia zero antes de tocar</text>
""", 480, 200)

FLUXO_APP = _svg("""
<g font-size="13" text-anchor="middle">
<rect x="10" y="50" width="105" height="90" rx="12" fill="#FFF7ED" stroke="#C2410C" stroke-width="2"/>
<text x="62" y="82" font-size="26" fill="#C2410C" font-weight="800">1</text>
<text x="62" y="106" fill="#1F2937" font-weight="700">Cadastre</text><text x="62" y="123" fill="#475569">o ativo</text>
<rect x="128" y="50" width="105" height="90" rx="12" fill="#FFF7ED" stroke="#C2410C" stroke-width="2"/>
<text x="180" y="82" font-size="26" fill="#C2410C" font-weight="800">2</text>
<text x="180" y="106" fill="#1F2937" font-weight="700">Meça</text><text x="180" y="123" fill="#475569">em campo</text>
<rect x="246" y="50" width="105" height="90" rx="12" fill="#FFF7ED" stroke="#C2410C" stroke-width="2"/>
<text x="298" y="82" font-size="26" fill="#C2410C" font-weight="800">3</text>
<text x="298" y="106" fill="#1F2937" font-weight="700">Registre</text><text x="298" y="123" fill="#475569">a medição</text>
<rect x="364" y="50" width="105" height="90" rx="12" fill="#1F2937" stroke="#1F2937" stroke-width="2"/>
<text x="416" y="82" font-size="26" fill="#FDBA74" font-weight="800" style="stroke:none">4</text>
<text x="416" y="106" fill="#FFFFFF" font-weight="700" style="stroke:none">Analise e</text><text x="416" y="123" fill="#E5E7EB" style="stroke:none">programe</text>
</g>
<g stroke="#C2410C" stroke-width="2.5" marker-end="url(#setaL)">
<line x1="116" y1="95" x2="126" y2="95"/><line x1="234" y1="95" x2="244" y2="95"/><line x1="352" y1="95" x2="362" y2="95"/></g>
<path d="M298,142 C298,175 180,175 180,145" fill="none" stroke="#94A3B8" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#seta)"/>
<text x="240" y="182" font-size="12" text-anchor="middle" fill="#475569">repita a cada inspeção — a previsão melhora a cada ponto</text>
""", 480, 195)

LEITURA_GRAFICO = _svg("""
<text x="20" y="26" font-size="15" font-weight="700" fill="#1F2937">Como ler o gráfico</text>
<line x1="60" y1="250" x2="460" y2="250" stroke="#475569" stroke-width="1.5"/>
<line x1="60" y1="250" x2="60" y2="45" stroke="#475569" stroke-width="1.5"/>
<text x="460" y="268" font-size="11.5" text-anchor="end" fill="#475569">tempo →</text>
<text x="52" y="52" font-size="11.5" text-anchor="end" fill="#475569">medida</text>
<path d="M70,214 L430,64 L430,104 L70,224 Z" fill="rgba(194,65,12,0.12)"/>
<line x1="70" y1="220" x2="440" y2="80" stroke="#C2410C" stroke-width="2.5" stroke-dasharray="8 5"/>
<line x1="60" y1="98" x2="460" y2="98" stroke="#C92A2A" stroke-width="2"/>
<text x="64" y="92" font-size="12" fill="#C92A2A" font-weight="700">limite</text>
<line x1="60" y1="128" x2="460" y2="128" stroke="#E8890C" stroke-width="1.5" stroke-dasharray="3 3"/>
<text x="64" y="122" font-size="11.5" fill="#E8890C">alerta</text>
<g fill="#1F2937" stroke="#fff" stroke-width="1.5">
<circle cx="80" cy="218" r="6"/><circle cx="130" cy="196" r="6"/><circle cx="175" cy="186" r="6"/><circle cx="225" cy="160" r="6"/></g>
<text x="150" y="232" font-size="12" fill="#1F2937">● suas medições</text>
<text x="300" y="185" font-size="12" fill="#C2410C">--- tendência projetada</text>
<text x="300" y="201" font-size="11.5" fill="#C2410C">faixa = incerteza</text>
<path d="M392,90 l10,10 M402,90 l-10,10" stroke="#C92A2A" stroke-width="3"/>
<line x1="397" y1="104" x2="397" y2="250" stroke="#C92A2A" stroke-dasharray="3 3"/>
<text x="397" y="284" font-size="12" text-anchor="middle" fill="#C92A2A" font-weight="700">data prevista</text>
<text x="397" y="268" font-size="11" text-anchor="middle" fill="#C92A2A">▼</text>
<line x1="345" y1="104" x2="345" y2="250" stroke="#2563EB" stroke-dasharray="3 3"/>
<text x="330" y="284" font-size="12" text-anchor="end" fill="#2563EB" font-weight="700">programar</text>
""")

ILUSTRACOES_POR_TIPO = {
    "espessura": [(ENGRENAGEM, "Dente de engrenagem — paquímetro de dente"),
                  (ULTRASSOM, "Revestimentos e chapas — medidor ultrassônico")],
    "diametro": [(DIAMETRO, "Roletes, rolos e eixos — fita Pi ou paquímetro")],
    "alongamento_corrente": [(CORRENTE, "Correntes — medição sobre N passos")],
    "esticador": [(ESTICADOR, "Correias — leitura do curso do esticador")],
    "folga": [(FOLGA, "Buchas e mancais — calibrador de lâminas")],
}
