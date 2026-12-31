"""Reforma da semana 1. Gera os PNGs 1080x1350. Uso: python3 gerar.py <saida> [filtro]"""
import sys, pathlib, base64
from playwright.sync_api import sync_playwright
AQUI = pathlib.Path(__file__).parent; OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
FILTRO = sys.argv[2] if len(sys.argv) > 2 else ''
foto = lambda n: 'data:image/png;base64,' + base64.b64encode((AQUI/f'fotos/{n}.png').read_bytes()).decode()
CSS = (AQUI/'estilo.css').read_text()

def pagina(classe, acc, corpo):
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}:root{{--a:{acc}}}</style><body class="{classe}">{corpo}</body>'
def topo(eb, i=None, n=None):
    return f'<header><span>{eb}</span>' + (f'<span class="pg">{i:02d}/{n:02d}</span>' if i else '') + '</header>'
def rodape(i=None, n=None):
    b = f'<div class="bar"><i style="width:{i/n*100:.2f}%"></i></div>' if i else '<div class="hr"></div>'
    return f'<footer>{b}<b>@taciana_serafim</b></footer>'
def capa(s, n):
    return pagina('dark capa', s['dark'], f'''<div class="glow"></div><div class="giant">{s['giant']}</div>
      <img class="foto" style="{s['pos']}" src="{foto(s['foto'])}"><div class="fade"></div>{topo(s['eb'],1,n)}
      <h1 style="font-size:{s.get('h1',104)}px">{s['titulo']}</h1><div class="rule"></div><p class="sub">{s['sub']}</p>
      <div class="pill">ARRASTE <svg width="44" height="20" viewBox="0 0 44 20"><path d="M0 10H41M32 1.5 41 10 32 18.5" fill="none" stroke="currentColor" stroke-width="3"/></svg></div>{rodape(1,n)}''')
def interno(s, i, n, d):
    return pagina('paper', s['paper'], f'''{topo(d.get('eb',s['eb']),i,n)}<div class="num">{i-1}</div>
      <h2>{d['t']}</h2><div class="rule"></div><p class="apoio{'' if 'dado' in d['c'] else ' g'}">{d['p']}</p><div class="cards">{d['c']}</div>{rodape(i,n)}''')
def final(s, n):
    return pagina('dark fim', s['dark'], f'''<div class="glow"></div>{topo(s['eb'],n,n)}
      <h1 style="font-size:{s.get('hf',92)}px">{s['fim']}</h1><div class="rule"></div><p class="perg">{s['perg']}</p>
      <div class="ctas">{s['cta']}</div><div class="ass"><span class="av"><img src="{foto('rosa')}"></span><span><b>Taciana Serafim</b><br>Growth, CRO e marketing</span></div>{rodape(n,n)}''')

card  = lambda l, x: f'<div class="card"><small>{l}</small><div class="tx">{x}</div></div>'
dado  = lambda v, x, f: f'<div class="card dado"><small>Dado</small><div class="dd"><strong>{v}</strong><span>{x}</span></div><em>Fonte: {f}</em></div>'
linhas= lambda l, *r: f'<div class="card lin"><small>{l}</small>' + ''.join(f'<div class="ln"><b>{a}</b><span>{b}</span></div>' for a,b in r) + '</div>'
IC = {'Salve':'M6 3h12v18l-6-5-6 5z','Comente':'M4 4h16v12H11l-5 4v-4H4z','Compartilhe':'M21 3 3 10l7 3 3 7zM21 3 10 13'}
cta   = lambda v, x: f'<div class="cta"><svg viewBox="0 0 24 24"><path d="{IC[v]}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg><span><b>{v}</b> {x}</span></div>'
OK = '<svg class="ck" viewBox="0 0 24 24"><path d="M4 12.5 10 18 20 6.5" fill="none" stroke="currentColor" stroke-width="3"/></svg>'

ROSA, ROXO, LARANJA, TEAL = '#E0007A', '#6C26DC', '#FF6900', '#009696'
MCK = dado('80%', 'das organizações relatam ganhos de produtividade com IA', 'McKinsey, The State of AI 2026')
MCK_OK = dado('80%', 'dos respondentes dizem que a IA melhorou a própria produtividade', 'McKinsey, The State of AI 2026')
T_IA = card('Teste', 'Um agente em um gargalo mensurável.')
slide_ia = lambda m: dict(t='Agentes de IA no workflow', p='Um agente precisa de tarefa, dono e métrica.', c=m+T_IA)

SERIES = {
'ts-tendencia-2027': dict(eb='Tendências 2027', giant='27', foto='verde', pos='height:760px;right:-60px', dark=LARANJA, paper=ROXO, h1=120,
  titulo='2027:<br>o que testar <mark>primeiro</mark>', sub='Growth, tech e IA sem correr atrás de toda novidade.',
  slides=[slide_ia(MCK),
   dict(t='Busca generativa (GEO)', p='A pergunta vai direto para a IA. Sua marca precisa ser citada na resposta.',
     c=card('Teste','Mapear perguntas reais do cliente e criar páginas-resposta.')),
   dict(t='Dados próprios', p='Audiência com consentimento é um ativo da marca e não depende do algoritmo de ninguém.',
     c=card('Teste','Captura com troca de valor clara: a pessoa sabe o que entrega e o que recebe.')),
   dict(t='Criativo iterativo', p='Variações rápidas, guiadas pela leitura de retenção e clique.',
     c='<div class="card"><small>Teste: matriz de hooks</small><div class="mx"><i></i><u>Hook A</u><u>Hook B</u><u>Hook C</u><u>Dor</u><s></s><s></s><s></s><u>Prova</u><s></s><s class="on"></s><s></s><u>Curiosidade</u><s></s><s></s><s></s></div></div>'),
   dict(t='Retenção antes de aquisição', p='LTV e recompra no centro. Quem volta ajuda a pagar a chegada de quem é novo.',
     c=card('Teste','Jornada pós-primeira compra: o que a pessoa recebe entre o primeiro e o segundo pedido.'))],
  fim='Priorize por impacto x esforço. Comece por <mark>um teste.</mark>', perg='Qual você testaria primeiro?',
  cta=cta('Salve','para montar sua lista de testes')+cta('Comente','qual entra primeiro na sua')),
'ts-teste-que-perdeu': dict(eb='Método de teste', giant='5', foto='pensativa', pos='height:640px;right:0', dark=ROSA, paper=ROSA, h1=104,
  titulo='O teste que <mark>perdeu</mark> também pagou a conta', sub='5 passos para tirar aprendizado de um resultado ruim.',
  slides=[dict(t='Hipótese escrita antes', p='Quando a hipótese só aparece depois do resultado, ela vira justificativa.',
     c=card('Modelo para copiar','Se <b>[mudarmos isto]</b> para <b>[este público]</b>, então <b>[esta métrica]</b> melhora, porque <b>[esta evidência]</b>.')),
   dict(t='Métrica primária única', p='Escolha uma antes de começar. As outras ajudam a explicar, mas não decidem.',
     c=card('Complete a frase','Este teste ganha ou perde por <span class="bl"></span>')),
   dict(t='Guardrail: o que não pode piorar', p='Subir a métrica primária e estragar o resto também é perder.',
     c='<div class="card"><small>Exemplos de guardrail</small><div class="chips"><span>Margem</span><span>Cancelamento</span><span>Reclamações</span><span>Velocidade da página</span></div></div>'),
   dict(t='Leitura sem torcida', p='Respeite o prazo e a amostra definidos antes. Parar no dia bom distorce a leitura.',
     c=linhas('Responda nesta ordem',('1','O que eu esperava?'),('2','O que aconteceu?'),('3','O que ainda não sei explicar?'))),
   dict(t='Decisão: parar, iterar ou escalar', p='Todo teste termina em uma decisão registrada, com o motivo ao lado.',
     c=linhas('Como decidir',('Parar','A hipótese não se sustentou.'),('Iterar','Há sinal, a execução precisa mudar.'),('Escalar','Ganhou e o guardrail ficou de pé.')))],
  fim='Teste perdido com método é <mark>aprendizado</mark> comprado barato.', perg='Qual teste perdido mais te ensinou?',
  cta=cta('Salve','para usar no seu próximo teste')),
'ts-neuromarketing': dict(eb='Neuromarketing', giant='2', foto='blazer-frente', pos='height:750px;right:-60px', dark=TEAL, paper=TEAL, h1=104,
  titulo='Prova social e escassez sem <mark>truque barato</mark>', sub='2 gatilhos que só funcionam bem quando são verdade.',
  slides=[dict(t='Prova social', p='Antes de decidir, a gente olha para quem já decidiu.',
     c=dado('88%','confiam mais em recomendações de pessoas que conhecem','Nielsen, Trust in Advertising, 2021')+card('Como usar','Depoimento real, específico e verificável.')),
   dict(t='Escassez só quando for real', p='Se o limite existe, avise. Se não existe, venda sem ele.',
     c=linhas('O que precisa ser verdadeiro',('Prazo','A oferta acaba na data avisada.'),('Vagas','O limite anunciado é o limite real.'),('Estoque','O que aparece é o que resta.'))),
   dict(t='Checklist antes de publicar', p='Um único “não” já é motivo para refazer a peça.',
     c=linhas('Passe a peça por aqui',(OK,'É verdade?'),(OK,'Dá pra provar?'),(OK,'A pessoa decide sem pressão falsa?')))],
  fim='<mark>Confiança</mark> converte por mais tempo que urgência inventada.', hf=88, perg='Quem do seu time precisa ver isso?',
  cta=cta('Compartilhe','com quem escreve as suas ofertas')),
'ts-bastidor-programa': dict(eb='Bastidor', giant='5', foto='rosa', pos='height:690px;right:-90px', dark=ROSA, paper=ROXO, h1=104,
  titulo='Bastidor do Programa<br><mark>Se Acha, Mulher!</mark>', sub='5 etapas da mentoria, pelo olhar da mentora.',
  slides=[dict(t='Escuta antes do plano', p='Antes de sugerir caminho, a mentora ouve a história inteira.',
     c=card('Pergunta que abre a conversa','O que você quer que mude, e por que agora?')),
   dict(t='Transformar desejo em meta', p='Desejo dá direção. Meta diz o que fazer, até quando e como saber que chegou.',
     c=linhas('Exemplo',('Desejo','Quero ser mais vista na empresa.'),('Meta','Vou apresentar meu projeto na próxima reunião de resultados.'))),
   dict(t='Plano pequeno e executável', p='Plano que cabe na semana tem mais chance de sair do papel.',
     c=linhas('O que o plano precisa ter',('1','Uma ação.'),('2','Um prazo.'),('3','Uma prova de que aconteceu.'))),
   dict(t='Acompanhamento e ajuste de rota', p='Imprevisto faz parte. A conversa seguinte serve para refazer o próximo passo.',
     c=linhas('Perguntas do acompanhamento',('1','O que andou?'),('2','O que travou?'),('3','O que muda agora?'))),
   dict(t='Agenda, revisão e presença', p='O trabalho que ninguém vê sustenta a conversa que aparece.',
     c=linhas('Bastidor da mentora',('Agenda','Horário protegido para o encontro.'),('Revisão','Anotações relidas antes de começar.'),('Presença','Atenção inteira em quem fala.')))],
  fim='Ninguém se acha sozinha. Mas o <mark>primeiro passo</mark> é seu.', perg='Qual é o seu primeiro passo?',
  cta=cta('Comente','qual passo você dá esta semana')),
}
P = {}
for nome, s in SERIES.items():
    n = len(s['slides'])+2
    P[f'{nome}-01'] = capa(s, n)
    for k, d in enumerate(s['slides'], 2): P[f'{nome}-{k:02d}'] = interno(s, k, n, d)
    P[f'{nome}-{n:02d}'] = final(s, n)
P['ts-frase-resultado'] = pagina('dark capa frase', LARANJA, f'''<div class="glow"></div><img class="foto" style="height:800px;right:0" src="{foto('blazer-lado')}"><div class="fade"></div>{topo('Carreira e resultado')}
  <h1 style="font-size:100px">Resultado que ninguém vê não vira <mark>oportunidade.</mark></h1><div class="rule"></div><p class="sub sig">Taciana Serafim</p>{rodape()}''')
P['alternativa/ts-tendencia-2027-02-dado-corrigido'] = interno(SERIES['ts-tendencia-2027'], 2, 7, slide_ia(MCK_OK))

CHECA = '''()=>{const e=[];const q=s=>[...document.querySelectorAll(s)];const r=x=>x.getBoundingClientRect();
 q('h1,h2,p,header span,.card,.card *,.cta,.pill,footer b,.ass').forEach(x=>{const b=r(x);if(b.left<60||b.right>1022||b.top<50||b.bottom>1300)e.push('margem '+x.className+x.tagName);if(x.scrollWidth>x.clientWidth+2&&x.clientWidth)e.push('estoura '+x.tagName+x.className)});
 const f=q('header,.num,h1,h2,.rule,p,.cards,.ctas,.ass,.pill,footer').map(x=>[x.tagName+'.'+x.className,r(x)]);
 for(let i=0;i<f.length;i++)for(let j=i+1;j<f.length;j++){const a=f[i][1],b=f[j][1];if(a.left<b.right&&b.left<a.right&&a.top<b.bottom-2&&b.top<a.bottom-2)e.push('sobrepoe '+f[i][0]+' '+f[j][0])}
 q('.apoio').forEach(x=>{const l=Math.round(r(x).height/parseFloat(getComputedStyle(x).lineHeight));if(l>3)e.push('apoio com '+l+' linhas')});
 if(!document.fonts.check('800 40px Inter'))e.push('sem Inter');return e}'''
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width':1080,'height':1350})
    for nome, html in P.items():
        if FILTRO not in nome: continue
        pg.set_content(html, wait_until='load'); f = OUT/f'{nome}.png'; f.parent.mkdir(exist_ok=True)
        pg.screenshot(path=str(f)); erros = pg.evaluate(CHECA); print(nome, erros or 'ok')
    b.close()
