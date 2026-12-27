import sys;sys.path.insert(0,'../game/custom/super');from plaque_krm import plaque;from PIL import Image
P=plaque(1040,220)
for i in(405,101,392,759,601):
    if i==601:
        a=Image.open('img/601_av.png').convert('RGB');w,h=a.size;b=[round(.42*w),round(.30*h),round(.98*w),round(.54*h)];o=a.copy();Image.Image.paste(o,(60,60,64),(b[0]-4,b[1]-4,b[2]+4,b[3]+4));o.paste(P.resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS).transpose(Image.FLIP_TOP_BOTTOM),b[:2]);o.save('img/601_neuf.png');continue
    a=Image.open(f'img/{i}_av.png').convert('RGB');w,h=a.size;o=Image.new('RGB',(w,h),(60,60,64));y=round(.8*h);o.paste(a.resize((w,y),Image.LANCZOS),(0,0));y0,y1=round(.812*h),round(.996*h);x0,x1=round(.004*w),round(.996*w)
    o.paste(P.resize((x1-x0,y1-y0),Image.LANCZOS).transpose(Image.FLIP_TOP_BOTTOM),(x0,y0));o.save(f'img/{i}_neuf.png');print(i,a.size)
