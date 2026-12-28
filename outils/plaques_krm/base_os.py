import sys,struct,numpy as np,paq,surf
from plaq3 import base,V,D
import os
class S:pass
ALL=dict(paq.VO)
def lis(v):
    a,st,h,_=base(v);f=open(a,'rb');f.seek(st);H=f.read(16);v_=f.read(1<<20);c=V.Car.__new__(V.Car);c.v=v_;c.p=b'';c.drawable=V.ptr(v_,0x18);c.bones=c._skeleton(V.ptr(v_,c.drawable+0x18));c.bone_by_name={b.name:b for b in c.bones};return c,a,st
if __name__=='__main__':
    for v in sys.argv[1:]:
        for q in('hi','mid','base'):
            c=lis(v)[0] if q=='base' else paq.charge(v,q)[0];o=surf.osm(c);b=c.bone_by_name['plate_r'];print(v,q,'plate_r',o['plate_r'].round(3).tolist(),'parent',c.bones[b.parent].name,o[c.bones[b.parent].name].round(3).tolist(),'os',len(c.bones))
