"""base_plaque.py <voiture...> [ecrit] : plaque du jeu cachee pour de vrai. Le jeu la pose depuis le modele de BASE (jamais modifie) : os + corps physique de plate_r deplaces dans base, hi et mid, juste sous la carrosserie."""
import sys,struct,numpy as np,paq,surf;from base_os import lis,V
def cible(v):
    c,g,_=paq.charge(v,'hi');o=surf.osm(c);T,K=surf.tout(c);import pose_plaque as pp;z=pp.ZC[v];T=T[(abs(T[...,0]).min(1)<.3)&(T[...,1].min(1)<-1.2)]
    # notre plaque (2 triangles de 520 mm) exclue
    big=(np.ptp(T[...,0],1)>.51)&(np.ptp(T[...,2],1)<.12)&(np.ptp(T[...,2],1)>.1);T=T[~big];K=np.array(['']*len(T));S=[surf.ray(T,K,x,zz)[0] for x in np.linspace(-.16,.16,9) for zz in np.linspace(z-.08,z+.08,11)];assert np.isfinite(S).all();return np.array([0,max(S)+.025,z]),min(S),max(S),int(big.sum())
def modif(c,st,t,ecr,nom):
    v=c.v;o=surf.osm(c);b=c.bone_by_name['plate_r'];i=b.index;sk=V.ptr(v,c.drawable+0x18);ba,ia=V.ptr(v,sk+0x28),V.ptr(v,sk+0x30);W=o['plate_r'];w=[];assert not[x for x in c.bones if x.parent==i]
    def rot(k):
        M=np.eye(3);l=[]
        while k>=0:l.append(k);k=c.bones[k].parent
        for k in l[::-1]:
            x,y,z,q=c.bones[k].rotation;M=M@np.array([[1-2*(y*y+z*z),2*(x*y-z*q),2*(x*z+y*q)],[2*(x*y+z*q),1-2*(x*x+z*z),2*(y*z-x*q)],[2*(x*z-y*q),2*(y*z+x*q),1-2*(x*x+y*y)]])
        return M
    R=rot(i);d=t-W;w.append((ba+0x50*i+0x10,np.array(b.translation)+rot(b.parent).T@d));w.append((ia+0x40*i+0x30,-(R.T@t)))
    gr,ch=V.ptr(v,0x20),V.ptr(v,0x28);n=0
    for gi in range(V.u16(v,0x34)):
        r=gr+0x70*gi
        if V.u16(v,r+0x10)!=i:continue
        f,l=V.u16(v,r+0x1A),V.u16(v,r+0x1E);assert l-f==1;m=np.array(struct.unpack_from('<3f',v,ch+0x50*f+0x10));old=W+R@m;F=np.frombuffer(v[:len(v)//16*16],'<f4').reshape(-1,4)
        with np.errstate(invalid='ignore'):k=[int(x)*16 for x in np.where((abs(F[:,:3]-old)<.0015).all(1))[0]]
        k=[a for a in k if a>V.ptr(v,sk+0x30)+0x40*len(c.bones)];assert 1<=len(k)<=2,(nom,k)
        w.append((ch+0x50*f+0x10,np.zeros(3)));w+=[(a,t) for a in k];n+=1;print('  ',nom,'os',W.round(3),len(k),'corps',old.round(3),'->',t.round(3))
    assert n==1;bb=V.ptr(v,0x38)
    if bb is not None:
        e0=V.ptr(v,bb)
        for k in range(V.u32(v,bb+0x10)):
            e=e0+0x40*k
            if V.u32(v,e+0x38)==b.hash:print('   borne d os',k,struct.unpack_from('<3f',v,e+0x10))
    return [(st+16+a,v[a:a+12],struct.pack('<3f',*x)) for a,x in w]
if __name__=='__main__':
    E=sys.argv[-1]=='ecrit'
    for v in sys.argv[1:len(sys.argv)-E]:
        t,a,b,nb=cible(v);print('##',v,'peau %.3f a %.3f'%(a,b),'plaque exclue',nb);w=[]
        c,arc,st=lis(v);w+=modif(c,st,t,E,'base')
        for q in('hi','mid'):c,g,bs=paq.charge(v,q);w+=modif(c,bs-len(c.v)-16,t,E,q)
        with open(arc,'r+b' if E else 'rb') as f:
            for p,x,y in w:f.seek(p);assert f.read(12)==x
            if E:
                np.savez(f'avant_base_{v}.npz',p=np.array([x[0] for x in w]),o=np.frombuffer(b''.join(x[1] for x in w),np.uint8))
                for p,x,y in w:f.seek(p);f.write(y)
                print('   ECRIT')
