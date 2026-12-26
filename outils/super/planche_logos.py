from PIL import Image,ImageDraw,ImageFont
S=__import__('os').path.expanduser('~/vimod_essais/sup/')
L=[('Aventador','vitello',(0,1,2,4,7)),('F8 Tributo','furia',(0,4,5,7,9)),('Huracan','tempesta',(2,7,8,10,13)),('Senna','emerus',(0,3,8,9,10)),('Divo','thrax',(1,2,7,9,10)),('Pagani','zorrusso',(1,4,14,19,20)),('SF90 XX','italirsx',(0,1,6,7,9))]
f=lambda n:ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',n);C=232;o=Image.new('RGB',(200+5*(C+4),9*(C+4)),(18,18,20));d=ImageDraw.Draw(o)
def ligne(y,nom,T):
    d.text((16,y+C//2-16),nom,fill='white',font=f(28))
    for k,t in enumerate(T):o.paste(t.resize((C,C)),(200+k*(C+4),y))
for r,(nom,v,ix) in enumerate(L):
    i=Image.open(v+'/vue_couleur.png').convert('RGB');T=[]
    for k in ix:
        t=i.crop((k%6*233,k//6*233,k%6*233+230,k//6*233+230));t=t.crop((0,16,230,230));T.append(t)
    ligne(r*(C+4),nom,T)
i=Image.open(S+'relit.png').convert('RGB');g=lambda k:i.crop((k%5*244,k//5*244,k%5*244+240,k//5*244+240))
ligne(7*(C+4),'BMW i8',[g(4),g(2),g(3),g(0),g(7)])
s=Image.open(S+'seuil.png').convert('RGB');y=8*(C+4);ligne(y,'Porsche 911',[g(10)]);o.paste(s.crop((0,0,1300,140)).resize((4*(C+4)-4,103)),(200+C+4,y+64));o.save('planche_logos.png');print(o.size)
