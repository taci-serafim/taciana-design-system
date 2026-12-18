"""Recorte estilizado da Taciana para a capa (foto com o EVO SL preto).
Máscara da pessoa: rembg u2net_human_seg rodado localmente (mascara-capa.png).
Uso: python3 recorta_capa.py"""
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance
import os
D = os.path.dirname(os.path.abspath(__file__)) + '/assets/'
im = Image.open(D + 'foto-evo-sl-preto.jpg').convert('RGB')
m = Image.open(D + 'mascara-capa.png').convert('L').point(lambda v: 255 if v > 128 else 0)
# fica só com ela: preenche a partir do tronco e descarta a corredora do fundo
# separa a corredora do fundo (à esquerda) antes do preenchimento
d = ImageDraw.Draw(m)
d.rectangle((0, 0, 394, 514), fill=0); d.rectangle((0, 596, 394, im.height), fill=0); d.rectangle((0, 596, 424, 760), fill=0); d.rectangle((0, 515, 364, 595), fill=0)
sel = m.copy(); ImageDraw.floodfill(sel, (560, 500), 128)
sel = sel.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.GaussianBlur(1.2))
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.08)
rgba = im.copy(); rgba.putalpha(sel)
rgba = rgba.crop(sel.getbbox())
pad = 40
big = Image.new('RGBA', (rgba.width + 2 * pad, rgba.height + 2 * pad), (0, 0, 0, 0)); big.paste(rgba, (pad, pad), rgba)
borda = big.getchannel('A').point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(23)).filter(ImageFilter.GaussianBlur(1))
st = Image.new('RGBA', big.size, (255, 255, 255, 0)); st.putalpha(borda)
st = Image.alpha_composite(st, big)
st.crop(st.getbbox()).save(D + 'capa-recorte-taciana.png'); print(st.size)
