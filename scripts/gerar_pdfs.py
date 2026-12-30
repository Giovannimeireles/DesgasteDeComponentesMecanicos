"""Gera os PDFs de Como_Funciona a partir das telas reais do app, com cada ação circulada.
Uso:  python scripts/gerar_pdfs.py http://localhost:8787
Requer: playwright, qrcode, pillow e o Google Chrome. Use um servidor local com o banco vazio: o script cadastra peças de teste nele."""
import asyncio, base64, io, os, sys
from datetime import date, timedelta
from pathlib import Path
import qrcode, qrcode.image.svg
from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://localhost:8787"
LINK = "https://app.desgaste-componentes-mecanicos.workers.dev"
REPO = "https://github.com/Giovannimeireles/DesgasteDeComponentesMecanicos"
RAIZ = Path(__file__).resolve().parent.parent / "Como_Funciona"
IMG = RAIZ / "img"
T = {}                       # telas capturadas: nome -> (data uri, largura, altura, marcas)


def img(nome):
    return "data:image/png;base64," + base64.b64encode((IMG / nome).read_bytes()).decode()


def qr(texto):
    b = io.BytesIO(); qrcode.make(texto, image_factory=qrcode.image.svg.SvgPathImage, border=0).save(b)
    return "data:image/svg+xml;base64," + base64.b64encode(b.getvalue()).decode()


async def tela(pg, nome, marcas=(), de=None, ate=None, salvar=None):
    """Fotografa da borda de cima de `de` até a de baixo de `ate`; marcas = seletores a circular, na ordem dos números."""
    await pg.wait_for_timeout(350)
    await pg.evaluate("()=>{window.scrollTo(0,0);document.activeElement&&document.activeElement.blur();const t=document.getElementById('toast');if(t)t.style.display='none'}")
    async def caixa(sel):
        cs = [c for c in [await e.bounding_box() for e in await pg.locator(sel).all()] if c]
        assert cs, f"não achei {sel} em {nome}"
        x, y = min(c["x"] for c in cs), min(c["y"] for c in cs)
        return x, y, max(c["x"] + c["width"] for c in cs) - x, max(c["y"] + c["height"] for c in cs) - y
    y0 = max(0, (await caixa(de))[1] - 14) if de else 0
    if ate:
        c = await caixa(ate); y1 = c[1] + c[3] + 14
    else:
        y1 = await pg.evaluate("()=>document.querySelector('main').getBoundingClientRect().bottom")
    foto = await pg.screenshot(clip={"x": 0, "y": y0, "width": 390, "height": y1 - y0})
    if salvar: (IMG / salvar).write_bytes(foto)
    ms = []
    for s in marcas:
        x, y, w, h = await caixa(s); ms.append((x, y - y0, w, h))
    T[nome] = ("data:image/png;base64," + base64.b64encode(foto).decode(), 390, y1 - y0, ms)


def fone(nome, altura=None, largura=None):
    """Tela com círculos; os números ficam na margem para não cobrir o texto. Dê a altura OU a largura em mm."""
    uri, w, h, ms = T[nome]
    G = 36 if ms else 0                                   # margem para os números
    g, usados = "", {0: [], 1: []}
    for i, (x, y, a, b) in enumerate(ms, 1):
        x0 = max(3, x - 5); y0, a, b = y - 5, min(a + 10, w - 3 - x0), b + 10
        lado = 1 if (x0 + a / 2 > 215 and a < 250) else 0
        cy = min(max(18, y0 + b / 2), h - 18)
        while any(abs(cy - u) < 33 for u in usados[lado]): cy += 4
        usados[lado].append(cy)
        cx = w + G / 2 if lado else -G / 2
        g += (f'<rect x="{x0}" y="{y0}" width="{a}" height="{b}" rx="16" fill="none" stroke="#E5003D" stroke-width="5"/>'
              f'<line x1="{cx}" y1="{cy}" x2="{x0 + a if lado else x0}" y2="{min(max(cy, y0 + 12), y0 + b - 12)}" stroke="#E5003D" stroke-width="4"/>'
              f'<circle cx="{cx}" cy="{cy}" r="16" fill="#E5003D"/>'
              f'<text x="{cx}" y="{cy + 7}" text-anchor="middle" font-size="20" font-weight="800" fill="#fff" style="stroke:none">{i}</text>')
    W = w + 2 * G
    tam = f"height:{altura}mm;width:{altura * W / h:.1f}mm" if altura else f"width:{largura}mm;height:{largura * h / W:.1f}mm"
    borda = f'<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="14" fill="none" stroke="#1B1F3B" stroke-width="3"/>'
    return (f'<svg class="fone" style="{tam}" viewBox="{-G} 0 {W} {h}"><defs><clipPath id="c_{nome}"><rect width="{w}" height="{h}" rx="15"/></clipPath></defs>'
            f'<image href="{uri}" width="{w}" height="{h}" clip-path="url(#c_{nome})"/>{borda}{g}</svg>')


def passos(itens, inicio=1):
    return "<div class='passos'>" + "".join(f"<div class='p'><i>{n}</i><div><b>{t}</b>{('<br>' + d) if d else ''}</div></div>" for n, (t, d) in enumerate(itens, inicio)) + "</div>"


PAQ = ""
CSS = """
*{box-sizing:border-box;margin:0}body{font-family:Inter,Roboto,'Segoe UI',Arial,sans-serif;color:#1B1F3B;font-size:11.5pt;line-height:1.45;-webkit-print-color-adjust:exact}
.pg{position:relative;overflow:hidden;page-break-after:always;padding:27mm 15mm 16mm}.pg:last-child{page-break-after:auto}
.top{position:absolute;top:0;left:0;right:0;height:17mm;background:#181897;border-bottom:1.6mm solid #8CC919;color:#fff;display:flex;align-items:center;padding:0 15mm;gap:4mm;font-weight:700;font-size:12pt}
.top svg{height:7mm;width:auto}.top span{margin-left:auto;font-weight:500;font-size:10pt}
.rod{position:absolute;bottom:6mm;left:15mm;right:15mm;font-size:8.5pt;color:#5A6078;display:flex;justify-content:space-between}
h1{font-size:23pt;line-height:1.15;color:#181897;margin-bottom:2.5mm}h2{font-size:14pt;color:#181897;margin:5mm 0 2mm}.sub{font-size:12.5pt;color:#3B415E;margin-bottom:6mm}
.duas{display:flex;gap:9mm;align-items:flex-start}.duas>.t{flex:1;min-width:0}
.fone{flex:none;display:block}
.p{display:flex;gap:3.5mm;margin-bottom:4.2mm}.p>i{flex:none;font-style:normal;width:7.6mm;height:7.6mm;border-radius:50%;background:#E5003D;color:#fff;font-weight:800;display:flex;align-items:center;justify-content:center;font-size:11.5pt}
.cx{border-radius:3mm;padding:3.5mm 4.5mm;margin:4mm 0;background:#EEF0FB;border-left:1.6mm solid #181897}.cx.v{background:#F3F9E6;border-color:#8CC919}.cx.r{background:#FDECEC;border-color:#B91C1C}
table{border-collapse:collapse;width:100%;font-size:11pt}td,th{border-bottom:.3mm solid #D5D9EA;padding:2.4mm 2mm;text-align:left;vertical-align:top}th{color:#181897}
.cor{display:inline-block;padding:1mm 3mm;border-radius:2mm;color:#fff;font-weight:700;white-space:nowrap}
.capa{background:#181897;color:#fff;padding:0}.capa h1{color:#fff;font-size:34pt}.fig{width:100%;display:block}.lk{color:#181897;font-weight:700;word-break:break-all}
.cards{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:5mm}.card{border:.4mm solid #C9CEE6;border-radius:3mm;padding:4mm}.card svg{width:100%;height:46mm;display:block;border-radius:2mm}.card b{color:#181897;font-size:12.5pt}
"""
CORES = [("#1B7F33", "✓ OK", "Está longe do limite. Meça de novo na data indicada."), ("#B45309", "! Trocar em breve", "Programe a troca e compre a peça."),
         ("#B91C1C", "✕ TROCAR JÁ", "Passou do limite ou falta muito pouco."), ("#4B5563", "? Meça de novo", "Ainda faltam medidas para calcular, ou a medida está atrasada.")]


def tabela_cores():
    return "<table>" + "".join(f"<tr><td style='width:48mm'><span class='cor' style='background:{c}'>{n}</span></td><td>{t}</td></tr>" for c, n, t in CORES) + "</table>"


def pagina(titulo, corpo, n, total, doc):
    return f"<section class='pg'><div class='top'>{PAQ}Desgaste de Peças<span>{doc}</span></div><h1>{titulo}</h1>{corpo}<div class='rod'><span>{LINK.replace('https://', '')}</span><span>{n} de {total}</span></div></section>"


def guia(svgs):
    D = "Guia de utilização"
    capa = f"""<section class='pg capa'><div style='padding:30mm 20mm 0'><div style='width:52mm;margin-bottom:12mm'>{PAQ}</div>
<h1>Guia de utilização</h1><p style='font-size:17pt;margin-top:3mm'>App Desgaste de Peças</p><div style='width:40mm;height:2mm;background:#8CC919;margin:9mm 0'></div>
<p style='font-size:14pt;max-width:135mm'>Aprenda a registrar as medidas de uma peça e saber até quando programar a troca. Cada ação está circulada e numerada na tela.</p></div>
<div style='position:absolute;bottom:0;left:0;right:0;background:#fff;color:#1B1F3B;padding:13mm 20mm;display:flex;gap:10mm;align-items:center'><img src='{qr(LINK)}' style='width:40mm;height:40mm'>
<div><b style='font-size:15pt;color:#181897'>Abra o app agora</b><p style='margin:2mm 0'>Aponte a câmera do celular para o código ou digite:</p><p class='lk' style='font-size:11pt;white-space:nowrap'>{LINK}</p><p style='margin-top:2mm;color:#3B415E'>Não precisa instalar nada nem criar conta.</p></div></div></section>"""
    P = [("Antes de começar", f"""<p class='sub'>Deixe o app a um toque de distância e lembre da segurança.</p>
<div class='cards'><div class='card'><b>Celular Android (Chrome)</b><p style='margin-top:2mm'>1. Abra o link.<br>2. Toque nos três pontinhos <b>⋮</b> no canto.<br>3. Toque em <b>Adicionar à tela inicial</b>.</p></div>
<div class='card'><b>iPhone (Safari)</b><p style='margin-top:2mm'>1. Abra o link.<br>2. Toque em <b>Compartilhar</b> (quadrado com seta).<br>3. Toque em <b>Adicionar à Tela de Início</b>.</p></div></div>
<h2>O app em 3 passos</h2><table><tr><td><b>1. Cadastre a peça</b></td><td>Nome, medida da peça nova e medida em que ela deve ser trocada.</td></tr><tr><td><b>2. Registre as medidas</b></td><td>Data e valor. O ideal é ter <b>no mínimo 3 medidas</b> por peça.</td></tr><tr><td><b>3. Siga a cor</b></td><td>O app avisa até quando programar a troca.</td></tr></table>
<div class='cx v'><b>Fica tudo salvo.</b> Pode fechar o app ou trocar de celular: as peças e medidas continuam lá. Toda a equipe vê a mesma lista.</div>
<div class='cx r'><b>Segurança antes de medir.</b> Máquina parada, bloqueada e etiquetada (LOTO). Teste de energia zero. Use os EPIs da área.</div>
<div class='cx'><b>Quer treinar sem medo?</b> Na tela inicial, toque em <b>Ver exemplos</b>. São peças inventadas: nada do que você fizer ali é salvo.</div>"""),
        ("1. A tela inicial", f"""<p class='sub'>É aqui que tudo começa.</p><div class='duas'>{fone('lista', altura=212)}<div class='t'>{passos([("Suas peças", "Cada cartão mostra a cor da situação e até quando trocar. As mais urgentes ficam em cima. <b>Toque no cartão</b> para abrir a peça."), ("Cadastrar peça", "Para acompanhar uma peça nova."), ("Ver exemplos", "Peças inventadas para treinar. Sempre disponível."), ("Como usar", "Um resumo deste guia dentro do app."), ("Baixar planilha", "Todas as peças e medidas em um arquivo que abre no Excel.")])}</div></div>"""),
        ("2. Cadastrar uma peça", f"""<div class='duas'>{fone('cadastro', altura=222)}<div class='t'>{passos([("Dê um nome", "Use a TAG e o nome da peça. Ex.: TAG10 Martelo."), ("Escolha o que você mede", "Espessura, diâmetro, corrente, folga ou outra medida."), ("Medida da peça nova", "Do desenho ou de uma peça sem uso."), ("Quando trocar", "O limite do fabricante ou do plano de manutenção."), ("Como contar o tempo", "<b>Por dias</b> é mais simples. <b>Por horas de uso</b> é mais preciso, porque máquina parada não gasta peça."), ("Horas por dia", "Só aparece na opção por horas. É quanto a máquina costuma rodar."), ("Salve", "")])}</div></div>"""),
        ("3. Registrar a primeira medida", f"""<p class='sub'>Toque na peça e depois em <b>Nova medida</b>.</p><div class='duas'>{fone('primeira', largura=106)}<div class='t'>{passos([("Data da medida", "Escolha o dia em que a medida foi feita. Se foi hoje, toque em <b>Hoje</b>."), ("Hora 0", "Na opção por horas, a primeira medida é sempre a hora 0. O número do horímetro não importa."), ("Como medir?", "Mostra o desenho e os passos para medir aquele tipo de peça."), ("Digite a medida", "Mediu mais de uma vez? Use a pior: a menor espessura, ou a maior folga."), ("Salvar medida", "Aparece o aviso <b>Medida salva</b>.")])}
<div class='cx'><b>Ainda não aparece previsão?</b> É normal. Com 1 medida não dá para saber o ritmo. Com 2 aparece a primeira previsão e com 3 o app já reconhece se é curva.</div></div></div>"""),
        ("4. Registrar as próximas medidas", f"""<div class='duas'>{fone('segunda', largura=106)}<div class='t'>{passos([("Escolha a data", ""), ("Confira as horas trabalhadas", "O app já sugere um número. <b>Corrija se a máquina ficou parada.</b> Se ela rodou direto, só siga em frente."), ("Tem horímetro?", "Toque aqui e digite a leitura anterior e a de agora. O app faz a conta."), ("Digite a medida e salve", "")])}
<div class='cx v'><b>Meça sempre no mesmo ponto</b>, com a peça limpa e o mesmo instrumento. É o que mais melhora a previsão.</div>
<div class='cx'>Se a peça conta <b>por dias</b>, o campo de horas não aparece: é só data e medida.</div></div></div>"""),
        ("5. Entender o resultado", f"""<div class='duas'>{fone('resultado', largura=104)}<div class='t'>{passos([("Situação", "A cor e a palavra dizem o que fazer."), ("Até quando trocar", "É o <b>pior caso</b>: a data mais cedo que faz sentido esperar. Programe por ela."), ("Previsão normal", "O que deve acontecer se tudo continuar igual."), ("Próxima medida", "Quando medir de novo.")])}</div></div><h2>O que cada cor quer dizer</h2>{tabela_cores()}"""),
        ("6. Ler o gráfico", f"""<div class='duas'>{fone('grafico', largura=112)}<div class='t'>{passos([("Eixo da esquerda", "A medida da peça, com a unidade."), ("Eixo de baixo", "O tempo: horas de uso ou datas."), ("Limite", "Linha vermelha. Quando a peça chega nela, é hora de trocar."), ("Pior caso e previsão", "A <b>faixa laranja</b> entre os dois é onde a peça deve chegar no limite."), ("Tendência", "Diz se o desgaste está constante, acelerando ou desacelerando.")])}</div></div>
<div class='cx'><b>Pontos azuis</b> são as suas medidas. A <b>linha tracejada</b> é a previsão. Quanto mais medidas, mais confiável ela fica.</div>
<div class='cx r'><b>Mudou a carga, o material ou a lubrificação?</b> O ritmo muda junto. Meça de novo antes da data.</div>"""),
        ("7. Corrigir, trocar a peça e voltar", f"""<div class='duas'>{fone('acoes', largura=98)}<div class='t'>{passos([("Ver medidas", "Abre o histórico. Errou um número? Toque em <b>Apagar</b> ao lado dele e registre de novo. Apagou sem querer? Toque em <b>Desfazer</b>."), ("Editar peça", "Muda o nome, o limite ou o jeito de contar o tempo."), ("Troquei a peça", "Use <b>sempre que a peça for trocada</b>. A contagem recomeça do zero e o histórico antigo continua guardado."), ("Voltar para a lista", "Tem também um botão <b>Voltar</b> no alto da tela.")])}</div></div>
<h2>Registrar uma troca</h2><div class='duas'>{fone('troca', largura=98)}<div class='t'>{passos([("Data da troca", ""), ("Registrar troca", "Pronto. A peça volta para o começo da vida.")])}</div></div>"""),
        ("8. Como medir cada tipo de peça", "<p class='sub'>No app, o botão <b>Como medir?</b> mostra estes desenhos.</p><div class='cards'>" + "".join(f"<div class='card'>{svgs[k]}<b>{t}</b><p style='margin-top:1mm;font-size:10.5pt'>{d}</p></div>" for k, t, d in [("ENGRENAGEM", "Espessura de dente", "Paquímetro de dente, sempre nos mesmos dentes marcados. Digite o menor valor."), ("ULTRASSOM", "Espessura de chapa", "Medidor ultrassônico, nos mesmos pontos marcados. Digite o menor valor."), ("DIAMETRO", "Diâmetro", "Fita Pi em volta do rolo ou paquímetro em 2 direções. Digite o menor valor."), ("CORRENTE", "Corrente", "Corrente esticada. Comprimento de vários passos, de centro a centro de pino."), ("FOLGA", "Folga", "Calibrador de lâminas. A maior lâmina que entra com leve atrito."), ("SEGURANCA", "Segurança sempre", "Nenhuma medida vale um acidente.")]) + "</div>"),
        ("Resumo para guardar", f"""<div class='cx v' style='font-size:13pt'><b>1.</b> Abra o app &nbsp; <b>2.</b> Toque na peça &nbsp; <b>3.</b> Nova medida &nbsp; <b>4.</b> Data e valor &nbsp; <b>5.</b> Salvar</div>{tabela_cores()}
<h2>Perguntas comuns</h2><table><tr><td style='width:62mm'><b>De quantas medidas preciso?</b></td><td>No mínimo 3. Com 5 ou mais a previsão fica bem melhor.</td></tr><tr><td><b>Fiz só uma medida hoje. Perdi?</b></td><td>Não. Ela fica salva até a próxima.</td></tr><tr><td><b>Estou sem sinal. E agora?</b></td><td>O que você digitou fica guardado no celular. Toque em Salvar quando o sinal voltar.</td></tr><tr><td><b>Dias ou horas?</b></td><td>Máquina que quase não para: dias. Máquina que para muito: horas de uso.</td></tr><tr><td><b>A máquina não tem horímetro.</b></td><td>Não precisa. Informe as horas trabalhadas desde a última medida; o app sugere um número.</td></tr><tr><td><b>A data mudou depois da nova medida.</b></td><td>É o esperado. Cada medida corrige a previsão.</td></tr></table>
<div class='cx r'><b>O app apoia a decisão, não substitui a inspeção.</b> Ele não prevê quebra repentina, trinca ou impacto. Vale sempre o limite do fabricante e o plano de manutenção.</div>
<div style='display:flex;gap:7mm;align-items:center;margin-top:6mm'><img src='{qr(LINK)}' style='width:28mm;height:28mm'><div><b>Abra o app</b><p class='lk'>{LINK}</p></div></div>""")]
    n = len(P) + 1
    return "@page{size:A4;margin:0}.pg{width:210mm;height:297mm}", capa + "".join(pagina(t, c, i, n, D) for i, (t, c) in enumerate(P, 2))


def apresentacao():
    D = "Apresentação do app"
    capa = f"""<section class='pg capa' style='display:flex'><div style='flex:1;padding:32mm 0 0 22mm'><div style='width:46mm;margin-bottom:10mm'>{PAQ}</div><h1>Desgaste de<br>Componentes<br>Mecânicos</h1><div style='width:40mm;height:2mm;background:#8CC919;margin:8mm 0'></div>
<p style='font-size:15pt;max-width:140mm'>Um app que avisa até quando programar a troca de uma peça, usando medidas simples feitas em campo.</p></div><div style='flex:none;padding:20mm 26mm 0 0'>{fone('lista_capa', altura=172)}</div></section>"""
    P = [("O problema e a ideia", f"""<div class='duas'><div class='t'><p style='font-size:13pt'>Dente de engrenagem, corrente, rolete, bucha, martelo: muitas peças <b>não têm sensor</b>. Alguém mede de vez em quando, anota, e a troca acaba decidida no olho.</p>
<div class='cx r'><b>Trocar cedo demais</b> desperdiça peça boa.<br><b>Trocar tarde demais</b> para a máquina sem aviso.</div><p style='font-size:13pt'>O app guarda essas medidas, encontra a tendência e responde:</p><div class='cx v' style='font-size:13pt'><b>Até quando dá para programar a troca?</b></div></div><img src='{img('fig1_ideia.png')}' style='width:150mm'></div>"""),
        ("Como se usa", f"""<div style='display:flex;gap:8mm;justify-content:space-between'>{''.join(f"<div style='flex:1;min-width:0'><div class='p' style='min-height:21mm'><i>{i}</i><div><b style='font-size:13pt'>{t}</b><br>{d}</div></div><div style='display:flex;justify-content:center'>{fone(f, altura=108)}</div></div>" for i, (t, d, f) in enumerate([("Cadastre a peça", "Nome, medida nova e limite.", "ap_cad"), ("Registre as medidas", "Data e valor, pelo celular.", "ap_med"), ("Siga a cor", "O app diz até quando trocar.", "ap_res")], 1))}</div>
<p style='margin-top:4mm;font-size:12pt'>Funciona no navegador do celular e do computador, sem instalar nada. As informações ficam salvas e a equipe toda vê a mesma lista.</p>"""),
        ("O que o app mostra", f"""<div class='duas'>{fone('ap_graf', altura=140)}<div class='t'><h2 style='margin-top:0'>Uma cor para cada situação</h2>{tabela_cores()}<h2>Um gráfico fácil de ler</h2><p><b>Pontos azuis:</b> as medidas feitas. <b>Linha tracejada:</b> a previsão. <b>Linha vermelha:</b> o limite de troca. <b>Faixa laranja:</b> onde a peça deve chegar no limite, entre o pior caso e a previsão.</p>
<div class='cx v'><b>O aviso usa sempre o pior caso</b>, para dar tempo de comprar a peça e programar a parada.</div></div></div>"""),
        ("Como ele faz a conta", f"""<div class='duas'><div class='t'><p style='font-size:12.5pt'>Com <b>3 medidas ou mais</b>, o app percebe se a peça gasta sempre igual, cada vez mais rápido ou cada vez mais devagar.</p><img src='{img('fig3_formatos.png')}' style='width:100%;margin:4mm 0'><p style='font-size:12.5pt'>Isso muda muito o resultado. Com as mesmas medidas, uma reta simples avisaria tarde demais, como mostra o gráfico ao lado.</p></div><img src='{img('fig4_reta_curva.png')}' style='width:138mm'></div>
<div class='cx'><b>Exemplo:</b> peça de 100 mm, trocar em 50 mm. Medidas a cada 100 h: 100, 99, 96, 91, 84 e 75 mm. O app prevê o limite em 707 h de uso; a reta diria 1.067 h.</div>"""),
        ("Dias ou horas de uso", f"""<div class='duas'><div class='t'><table><tr><th></th><th>Por dias</th><th>Por horas de uso</th></tr><tr><td><b>Conta</b></td><td>todos os dias, até com a máquina parada</td><td>só a máquina trabalhando</td></tr><tr><td><b>Melhor para</b></td><td>máquina que quase não para</td><td>máquina que para com frequência</td></tr><tr><td><b>Precisão</b></td><td>boa</td><td><b>melhor</b></td></tr></table>
<div class='cx v'><b>Não precisa de horímetro.</b> A primeira medida vira a hora 0. Depois, basta dizer quantas horas a máquina trabalhou desde a última medida. O app já sugere o número.</div></div><img src='{img('fig7_dias_horas.png')}' style='width:150mm'></div>"""),
        ("O que o app não faz", """<div class='cards' style='grid-template-columns:1fr 1fr 1fr'>""" + "".join(f"<div class='card'><b>{t}</b><p style='margin-top:1.5mm'>{d}</p></div>" for t, d in [("Não garante a data", "É uma estimativa a partir das medidas. O pior caso é uma margem de segurança."), ("Não prevê quebra repentina", "Trinca, fadiga, impacto e travamento ficam fora da conta."), ("Não adivinha mudanças", "Se mudar carga, material ou lubrificação, é preciso medir de novo."), ("Não corrige medida ruim", "Meça sempre no mesmo ponto, com a peça limpa."), ("Não tem login por pessoa", "Quem abre o link vê e edita a mesma lista. Não registre informação sigilosa."), ("Não salva sem internet", "O que foi digitado fica no celular até o sinal voltar.")]) + """</div><div class='cx' style='margin-top:7mm;font-size:12.5pt'>O app <b>apoia</b> a decisão. Ele não substitui a inspeção, o limite do fabricante, o plano de manutenção nem as regras de segurança.</div>"""),
        ("Para conhecer", f"""<div class='cards'><div class='card' style='display:flex;gap:7mm;align-items:center;padding:8mm'><img src='{qr(LINK + '/?exemplo')}' style='width:36mm;height:36mm'><div><b>Veja com peças de exemplo</b><p style='margin:2mm 0'>Abra sem medo: são peças inventadas e nada é salvo.</p><p class='lk' style='font-size:10pt'>app.desgaste-componentes-mecanicos<br>.workers.dev/?exemplo</p></div></div>
<div class='card' style='display:flex;gap:7mm;align-items:center;padding:8mm'><img src='{qr(REPO)}' style='width:36mm;height:36mm'><div><b>Código e documentação</b><p style='margin:2mm 0'>A conta explicada passo a passo e um modelo para criar outros apps.</p><p class='lk' style='font-size:10pt'>github.com/Giovannimeireles/<br>DesgasteDeComponentesMecanicos</p></div></div></div>
<h2>Do que ele é feito</h2><table><tr><th>Parte</th><th>Serviço</th></tr><tr><td>Página e servidor</td><td>Cloudflare Workers</td></tr><tr><td>Banco de dados</td><td>Cloudflare D1</td></tr><tr><td>Código-fonte</td><td>GitHub</td></tr></table><p style='margin-top:8mm'>Desenvolvido por <b>Giovanni Meireles</b>.</p>""")]
    n = len(P) + 1
    return "@page{size:297mm 210mm;margin:0}.pg{width:297mm;height:210mm;padding:24mm 15mm 14mm}.pg.capa{padding:0}h1{margin-bottom:6mm}body{font-size:13pt}table{font-size:12.5pt}", capa + "".join(pagina(t, c, i, n, D) for i, (t, c) in enumerate(P, 2))


async def main():
    global PAQ
    hoje = date.today(); d = lambda n: (hoje - timedelta(days=n)).isoformat()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--lang=pt-BR"], env={**os.environ, "LANG": "pt_BR.UTF-8", "LANGUAGE": "pt_BR"})
        c = await b.new_context(viewport={"width": 390, "height": 3000}, device_scale_factor=2, locale="pt-BR", timezone_id="America/Sao_Paulo")
        pg = await c.new_page(); pg.on("dialog", lambda x: asyncio.ensure_future(x.accept()))
        await pg.goto(BASE); await pg.wait_for_timeout(900)
        PAQ = await pg.evaluate("()=>document.querySelector('header svg').outerHTML")
        svgs = await pg.evaluate("()=>SVG")
        # peças do treinamento, gravadas no servidor local
        async def peca(i, nome, tipo, base, nom, lim, ms, h=16):
            await pg.evaluate("""async([a,ms])=>{await salvar('Ativos',a);for(const m of ms)await salvar('Medicoes',m)}""", [
                {"id": i, "nome": nome, "tipo": tipo, "base": base, "h_dia": h, "unidade": "mm", "nominal": nom, "limite": lim, "criado_em": "2026-01-01T00:00:00Z"},
                [{"id": f"{i}m{k}", "ativo_id": i, "data": x[0], "valor": x[1], "horimetro": x[2] if base == "horas" else "", "intervencao": "", "criado_em": f"2026-01-01T00:00:0{k}Z"} for k, x in enumerate(ms)]])
        await peca("g2", "TAG02 Rolete", "diametro", "dias", 127, 121, [(d(120), 127), (d(80), 126.4), (d(40), 125.9), (d(5), 125.3)])
        await peca("g4", "TAG04 Engrenagem", "espessura", "dias", 28, 22, [(d(90), 28), (d(60), 27.2), (d(30), 26.1), (d(3), 24.7)])
        await peca("g1", "TAG01 Martelo", "espessura", "horas", 90, 60, [(d(60), 90, 0), (d(40), 87.5, 320), (d(20), 82, 640), (d(4), 75, 900)])
        await peca("g3", "TAG03 Bucha", "folga", "dias", .2, .8, [(d(12), .25)])
        await pg.goto(BASE); await pg.wait_for_timeout(900)
        await tela(pg, "lista", [".lista", "text=+ Cadastrar peça", "button:has-text('Ver exemplos')", "button:has-text('Como usar')", "button:has-text('Baixar planilha')"], salvar="tela_lista.png")
        T["lista_capa"] = (*T["lista"][:3], [])
        # cadastro
        await pg.click("text=+ Cadastrar peça"); await pg.wait_for_timeout(300)
        await pg.fill("#f_nome", "TAG10 Martelo"); await pg.click("button:has-text('Por horas de uso')"); await pg.fill("#f_nominal", "100"); await pg.fill("#f_limite", "50"); await pg.click("button:text-is('16 h')")
        await tela(pg, "cadastro", ["#f_nome", "button:text-is('Espessura'), button:text-is('Outra medida'), button:text-is('Diâmetro')", "#f_nominal", "#f_limite", "button:has-text('Por dias'), button:has-text('Por horas de uso')", "button:text-is('8 h'), button:text-is('Outro')", "#bF"])
        T["ap_cad"] = (*T["cadastro"][:3], [])
        await pg.click("#bF"); await pg.wait_for_timeout(900)
        await pg.fill("input[type=date]", d(20)); await pg.wait_for_timeout(300)
        async def marca_form():
            return await pg.evaluate("""()=>{let e=document.querySelector('input[id^=m_]');while(e&&!(e.innerText||'').includes('Data da medida'))e=e.parentElement;e.id='formX';const f=[...e.querySelectorAll('*')].filter(x=>/hora 0/i.test(x.innerText||'')).pop();if(f){const g=f.innerText.length<30&&f.parentElement!==e?f.parentElement:f;g.id='hora0X'}return !!f}""")
        await marca_form(); await pg.locator("input[id^=m_]").first.type("100"); await marca_form()
        await tela(pg, "primeira", ["input[type=date]", "#hora0X", "button:has-text('Como medir?')", "input[id^=m_]", "button:has-text('Salvar medida')"], de="#formX", ate="#formX")
        await pg.click("button:has-text('Salvar medida')"); await pg.wait_for_timeout(900)
        await pg.fill("input[type=date]", d(12)); await pg.wait_for_timeout(300); await pg.locator("input[id^=m_]").first.type("99"); await marca_form()
        horas = await pg.evaluate("()=>[...document.querySelectorAll('#formX input')].map(i=>i.id)")
        idh = next(i for i in horas if not i.startswith(("m_", "d_")))
        await tela(pg, "segunda", ["input[type=date]", f"#{idh}", "button:has-text('Usar o horímetro')", "input[id^=m_]"], de="#formX", ate="#formX")
        T["ap_med"] = (*T["segunda"][:3], [])
        await pg.click("button:has-text('Salvar medida')"); await pg.wait_for_timeout(900)
        await pg.fill("input[type=date]", d(4)); await pg.wait_for_timeout(300); await pg.locator("input[id^=m_]").first.type("96")
        await pg.click("button:has-text('Salvar medida')"); await pg.wait_for_timeout(1000)
        await pg.evaluate("""()=>{const g=document.querySelector('main svg[role=img], main svg[aria-label]')||[...document.querySelectorAll('main svg')].sort((a,b)=>b.getBoundingClientRect().height-a.getBoundingClientRect().height)[0];g.id='grafX';
          let c=g;while(c&&!(c.innerText||'').includes('Detalhes técnicos'))c=c.parentElement;c.id='grafBox';
          const t=[...g.querySelectorAll('text')];const r=x=>t.find(e=>x.test(e.textContent));[['eixoY',/\\(mm\\)/],['eixoX',/\\(h\\)|^Data/],['limX',/Trocar em/],['piorX',/pior caso/],['prevX',/previs/]].forEach(([i,x])=>{const e=r(x);if(e)e.id=i});
          const f=[...c.querySelectorAll('p,div')].filter(e=>/acelerando|constante/i.test(e.innerText)&&!e.querySelector('svg')&&e.innerText.length<120).pop();if(f)f.id='tendX';
          const s=[...document.querySelectorAll('main *')].filter(e=>/(Previsão normal)/.test(e.innerText||''));const cx=s.find(e=>e.innerText.length<330&&/TROCAR|Trocar|OK/.test(e.innerText));cx.id='sitX';
          const acha=x=>[...cx.querySelectorAll('*')].filter(e=>x.test(e.innerText||'')).pop();[['s1',/^\\W*(TROCAR JÁ|Trocar em breve|OK)/],['s3',/Previsão normal/],['s4',/Próxima medida/]].forEach(([i,x])=>{const e=acha(x);if(e)e.id=i});
          const e2=[...cx.querySelectorAll('p,div')].filter(e=>/(Troque em até|Programe a troca|Troque até)/.test(e.innerText)&&!/Previsão/.test(e.innerText)).pop();if(e2)e2.id='s2'}""")
        await tela(pg, "resultado", ["#s1", "#s2", "#s3", "#s4"], de="#sitX", ate="#sitX")
        await tela(pg, "ap_res", [], ate="#grafX")
        await tela(pg, "grafico", ["#eixoY", "#eixoX", "#limX", "#piorX, #prevX", "#tendX"], de="#grafBox", ate="#tendX", salvar="tela_grafico.png")
        T["ap_graf"] = (*T["grafico"][:3], [])
        await tela(pg, "tp", [], ate="#sitX", salvar="tela_peca.png")
        await tela(pg, "acoes", ["button:has-text('Ver medidas')", "button:has-text('Editar peça')", "button:has-text('Troquei a peça')", "button:has-text('Voltar para a lista')"], de="button:has-text('Salvar medida')")
        await pg.click("button:has-text('Troquei a peça')"); await pg.wait_for_timeout(500)
        await pg.locator("input[type=date]").first.fill(d(0)); await pg.wait_for_timeout(300)
        await pg.evaluate("()=>{let e=[...document.querySelectorAll('button')].find(b=>/Registrar troca/.test(b.innerText)).parentElement;while(!(e.innerText||'').includes('Data da troca'))e=e.parentElement;e.id='trocaX'}")
        await tela(pg, "troca", ["#trocaX input[type=date]", "button:has-text('Registrar troca')"], de="#trocaX", ate="button:has-text('Registrar troca')")
        # limpar o que foi criado
        await pg.evaluate("async()=>{for(const a of [...db.ativos])await excluir('Ativos',a.id)}")
        for nome, titulo, (css, corpo) in (("Guia_de_Utilizacao", "Guia de utilização", guia(svgs)), ("Apresentacao_do_App", "Apresentação do app", apresentacao())):
            q = await b.new_page()
            await q.set_content(f"<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><title>{titulo}: Desgaste de Peças</title><style>{CSS}{css}</style></head><body>{corpo}</body></html>", wait_until="load")
            await q.wait_for_timeout(500)
            await q.pdf(path=str(RAIZ / f"{nome}.pdf"), print_background=True, prefer_css_page_size=True)
            print(nome, "ok")
        await b.close()

asyncio.run(main())
