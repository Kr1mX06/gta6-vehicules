"""plaque_krm.py : plaque « KRM 06 » (style francais) dans images des 6 supercars qui ont leur propre plaque. Ecrit <v>/atlas_krm.png (atlas.png garde)."""
from PIL import Image,ImageDraw,ImageFont
def plaque(w,h,texte='KRM 06'):
    k=6;W,H=w*k,h*k;im=Image.new('RGB',(W,H),(232,232,232));d=ImageDraw.Draw(im);b=int(W*.1);bl=(0,51,153);d.rectangle((0,0,b,H),fill=bl);d.rectangle((W-b,0,W,H),fill=bl)
    f=lambda s:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',s);s=int(H*.9)
    while f(s).getbbox(texte)[2]-f(s).getbbox(texte)[0]>W*.74:s-=2
    d.text((W/2,H/2),texte,fill=(16,16,18),font=f(s),anchor='mm');q=int(b*.75);d.text((b/2,H*.72),'F',fill='white',font=f(q),anchor='mm');d.text((W-b/2,H*.72),'06',fill='white',font=f(int(b*.62)),anchor='mm')
    import math
    for i in range(12):x,y=b/2+b*.27*math.sin(i*math.pi/6),H*.34+b*.27*math.cos(i*math.pi/6);r=b*.045;d.ellipse((x-r,y-r,x+r,y+r),fill=(255,204,0))
    d.rounded_rectangle((k,k,W-k,H-k),radius=int(H*.09),outline=(60,60,64),width=int(k*1.3));return im.resize((w,h),Image.LANCZOS)
Z=dict(vitello=(0,393,220,506),furia=(0,379,248,506),emerus=(0,768,501,1021),thrax=(0,380,248,507),zorrusso=(533,0,814,143),italirsx=(0,325,220,438))
if __name__=='__main__':
    for v,(a,b,c,e) in Z.items():
        im=Image.open(v+'/atlas.png').convert('RGB');im.paste(plaque(c-a,e-b).transpose(Image.FLIP_TOP_BOTTOM),(a,b));im.save(v+'/atlas_krm.png')
