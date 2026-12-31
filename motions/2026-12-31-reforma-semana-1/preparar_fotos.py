"""Recorta as fotos reais de evento da Taciana e salva em fotos/. Só recorte e ampliação, sem alterar rosto ou roupa.
Uso: python3 preparar_fotos.py <pasta com os JPG originais>   (requer rembg, opencv)"""
import sys, cv2, numpy as np
from PIL import Image
from rembg import new_session, remove
# nome: arquivo original no Drive (pasta Eventos) e corte x0,y0,x1,y1
CORTES = {'verde':        ('CRO & Claro -004', (105,180,655,720)),
          'blazer-lado':  ('CRO_SemParar037',  (120,115,545,640)),
          'pensativa':    ('CRO  -123',        (285,275,826,752)),
          'blazer-frente':('CRO_SemParar038',  (85,100,590,640)),
          'rosa':         ('001-106',          (185,315,665,668))}
s = new_session('isnet-general-use')
for n,(_,cx) in CORTES.items():
    im = Image.open(f'{sys.argv[1]}/{n}.jpg').convert('RGB').crop(cx)
    im = im.resize((im.width*2, im.height*2), Image.LANCZOS)
    a = np.array(remove(im, session=s, only_mask=True)).astype(np.float32)/255
    a = np.clip((a-.25)/.6,0,1)
    _,lab,st,_ = cv2.connectedComponentsWithStats((a>.4).astype(np.uint8))
    core = (lab==1+st[1:,4].argmax()).astype(np.uint8)
    a *= cv2.dilate(core,np.ones((7,7)))
    a = cv2.GaussianBlur(cv2.erode(a,np.ones((3,3))),(0,0),.9)
    rgb = np.array(im).astype(np.float32)
    if n == 'blazer-lado':
        # tira o reflexo verde do fundo no contorno do cabelo e o ponto de luz entre o queixo e o microfone
        rgb[...,1] = np.minimum(rgb[...,1], np.maximum(rgb[...,0],rgb[...,2]))
        luz = np.zeros_like(a); luz[415:490,485:530] = 1
        luz = cv2.dilate(luz*(rgb.min(2)>120),np.ones((7,7))); a *= 1-cv2.GaussianBlur(luz,(0,0),1.5)
    Image.fromarray(np.dstack([rgb.clip(0,255).astype(np.uint8),(a*255).astype(np.uint8)])).save(f'fotos/{n}.png'); print(n, im.size)
