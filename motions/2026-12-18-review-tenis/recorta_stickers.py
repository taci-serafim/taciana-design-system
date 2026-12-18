from PIL import Image, ImageFilter, ImageDraw, ImageChops
A='/home/user/taciana-design-system/motions/2026-12-18-review-tenis/assets/'
# nome, foto, caixa (x0,y0,x1,y1), queixo y, centro x do queixo
EXTRA={'sticker-sorriso':(578,200,720,325),'sticker-reflexao':(345,130,388,212)}
S=[('sticker-sorriso','foto-evo-sl-preto',(430,180,720,350),332,515),
   ('sticker-surpresa','foto-nimbus-27',(345,215,495,365),352,418),
   ('sticker-reflexao','foto-evo-sl-rio',(345,85,530,260),238,440),
   ('sticker-comemoracao','foto-corre-5',(265,315,440,455),436,350)]
for nome,f,(x0,y0,x1,y1),qy,qx in S:
    im=Image.open(A+f+'.jpg').convert('RGB'); m=Image.open(f'{f}-mask.png').convert('L')
    # corta o corpo: mantém só acima de uma curva abaixo do queixo
    cut=Image.new('L',im.size,0); d=ImageDraw.Draw(cut)
    d.rectangle((0,0,im.width,qy-45),fill=255)
    w=int((x1-x0)*0.27); d.ellipse((qx-w,qy-110,qx+w,qy+8),fill=255)
    if nome in EXTRA: d.rectangle(EXTRA[nome],fill=255)
    cut=cut.filter(ImageFilter.GaussianBlur(2))
    a=ImageChops.multiply(m,cut)
    box=Image.new('L',im.size,0); ImageDraw.Draw(box).rectangle((x0,y0,x1,y1),fill=255)
    a=ImageChops.multiply(a,box)
    rgba=im.copy(); rgba.putalpha(a)
    c=rgba.crop((x0-20,y0-20,x1+20,y1+30))
    k=4; c=c.resize((c.width*k,c.height*k),Image.LANCZOS)
    al=c.getchannel('A').point(lambda v:255 if v>110 else 0).filter(ImageFilter.GaussianBlur(1.5))
    c.putalpha(al)
    pad=50; big=Image.new('RGBA',(c.width+2*pad,c.height+2*pad),(0,0,0,0)); big.paste(c,(pad,pad),c)
    out=big.getchannel('A').point(lambda v:255 if v>60 else 0).filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(1.2))
    st=Image.new('RGBA',big.size,(255,255,255,0)); st.putalpha(out)
    st=Image.alpha_composite(st,big)
    st=st.crop(st.getbbox()); st.save(A+nome+'.png'); print(nome,st.size)
