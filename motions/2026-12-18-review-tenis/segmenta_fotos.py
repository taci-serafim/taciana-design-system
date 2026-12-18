import sys
from rembg import remove, new_session
from PIL import Image
s=new_session('u2net_human_seg')
A='/home/user/taciana-design-system/motions/2026-12-18-review-tenis/assets/'
for n in ['foto-corre-5','foto-nimbus-27','foto-evo-sl-preto','foto-evo-sl-rio']:
    im=Image.open(A+n+'.jpg').convert('RGB')
    m=remove(im,session=s,only_mask=True)
    m.save(f'/tmp/seg/{n}-mask.png'); print(n)
