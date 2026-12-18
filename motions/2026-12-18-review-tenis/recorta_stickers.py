"""Separa os 6 stickers do rosto da Taciana (arquivo enviado por ela, fundo transparente)
e reforça o contorno branco. Uso: python3 recorta_stickers.py"""
from PIL import Image, ImageFilter
import os
D = os.path.dirname(os.path.abspath(__file__)) + '/assets/'
src = Image.open(D + 'stickers-taciana-original.png').convert('RGBA')
NOMES = [['falando', 'desconfiada', 'pensativa'], ['surpresa', 'sorriso', 'risada']]
cw, ch = src.width // 3, src.height // 2
for r in range(2):
    for c in range(3):
        cel = src.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
        cel = cel.crop(cel.getchildren() if False else cel.getbbox())
        pad = 30
        big = Image.new('RGBA', (cel.width + 2 * pad, cel.height + 2 * pad), (0, 0, 0, 0))
        big.paste(cel, (pad, pad), cel)
        a = big.getchannel('A').point(lambda v: 255 if v > 40 else 0)
        borda = a.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(1))
        st = Image.new('RGBA', big.size, (255, 255, 255, 0)); st.putalpha(borda)
        st = Image.alpha_composite(st, big)
        st.crop(st.getbbox()).save(D + f'sticker-{NOMES[r][c]}.png')
        print(NOMES[r][c], st.size)
