# planche avant/apres : ligne par voiture, origine (avant, arriere) puis nouvelle (avant, arriere)
from PIL import Image,ImageDraw,ImageFont
O='game/custom/super/planche_avant_apres/';F=lambda n:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
V=[('bmw','Coquette','BMW i8'),('porsche','Comet S2','Porsche 911'),('vitello','Vitello','Lamborghini Aventador'),('furia','Furia','Ferrari F8 Tributo'),('tempesta','Tempesta','Lamborghini Huracan'),('emerus','Emerus','McLaren Senna'),('thrax','Thrax','Bugatti Divo'),('zorrusso','Zorrusso','Pagani Huayra BC'),('italirsx','Itali RSX','Ferrari SF90 XX')]
w,h,t=600,384,56
def page(L,f):
    o=Image.new('RGB',(4*w+16,60+len(L)*(h+t)),(24,24,28));d=ImageDraw.Draw(o)
    d.text((2*w/2,30),"ORIGINE DU JEU",font=F(34),fill=(190,190,190),anchor='mm');d.text((3*w+16,30),"NOTRE VERSION",font=F(34),fill=(255,170,60),anchor='mm')
    for i,(k,a,b) in enumerate(L):
        y=60+i*(h+t);d.text((14,y+t/2),a,font=F(30),fill='white',anchor='lm');d.text((2*w+30,y+t/2),b,font=F(30),fill=(255,170,60),anchor='lm')
        for j,(c,v) in enumerate((('o','avant'),('o','arriere'),('n','avant'),('n','arriere'))):o.paste(Image.open(f'{O}{k}_{c}_{v}.png').convert('RGB').resize((w,h),Image.LANCZOS),(j*w+(16 if j>1 else 0),y+t))
    o.save(f,quality=88)
page(V,O+'avant_apres_toutes_voitures.jpg')
