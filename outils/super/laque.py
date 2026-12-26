"""laque.py <super|hyper|sport> [ecrit] : (1) peinture (id 0-5, 59-62) : usure/salissure prises au hasard par le montage (canaux 25, 30, 31) -> neutre d'origine ; (2) Porsche : normales a >20 deg de leur face refaites
sur place (moyenne ponderee par aire, sans couper de sommet : pour les autres voir normales.py). Sur place, a refaire apres assemblage, apres vraies_matieres.py."""
import sys,json,os,shutil,numpy as np;import vraies_matieres as Z;V=Z.V;S=Z.S
NEUTRE={25:(64,128,128,63),30:(5,0,249,31),31:(5,0,250,31)}
def dn(e):   # canal 4 : normale octaedrique 10 + 10 bits, puis tangente (laissee)
    q=np.ascontiguousarray(e).astype(np.uint8).view('<u4').ravel();x,y=[(q>>k&1023)/1023*2-1 for k in(0,10)];z=1-abs(x)-abs(y);t=np.maximum(-z,0);n=np.stack([x-np.where(x>=0,t,-t),y-np.where(y>=0,t,-t),z],1);return n/np.linalg.norm(n,axis=1)[:,None],q
def cn(n,q):
    n=n/(abs(n).sum(1)[:,None]+1e-15);x,y,z=n.T;b=z<0;sg=lambda v:np.where(v>=0,1.,-1.);x,y=np.where(b,(1-abs(y))*sg(x),x),np.where(b,(1-abs(x))*sg(y),y);f=lambda v:np.clip(np.round((v+1)/2*1023),0,1023).astype('u4');return (f(x)|f(y)<<10|(q&0xFFF00000)).astype('<u4')
def main():
    n=sys.argv[1];W=sys.argv[-1]=='ecrit';D=np.memmap(Z.A[n],np.uint8,'r+' if W else 'r');t=S+'tmp_laq_'+n
    st={r['hash'][2:].lower():r['start'] for r in json.load(open({'super':S+'tempesta/liste.json','hyper':S+'zorrusso/liste.json','sport':S+'italirsx/liste.json','europe':S+__import__('os').environ.get('EU','rs6')+'/liste.json'}[n],encoding='utf8'))}
    for v,(a,*h) in Z.H.items():
        if a!=n:continue
        for q,x in zip(('hi','mid'),h):
            c0=V.load(S+f'{v}/fen/{q}' if v not in('bmw','porsche') else Z.I8+x);lv,lp=len(c0.v),len(c0.p);at=st[x]+16;shutil.rmtree(t,ignore_errors=True);os.makedirs(t)
            open(t+'/x.virtual','wb').write(D[at:at+lv].tobytes());open(t+'/x.physical','wb').write(D[at+lv:at+lv+lp].tobytes());c=V.load(t);nb=0;ch=0;R=[]
            for M in c.models:
                if M.level:continue
                for g in M.geometries:
                    if g.count<4 or g.shader_hash>>16 not in(0x4aa3,0xfa9c):continue
                    p=c.p.find(g.data)
                    def ec(k,e):
                        C=g.channels[k];y=D[at+lv+p+C.offset:at+lv+p+C.offset+C.size*g.count].reshape(-1,C.size);assert (np.asarray(y)==np.ascontiguousarray(g.elements(k)).view('u1').reshape(-1,C.size)).all()
                        if W:y[:]=e
                    assert p>=0 and c.p.find(g.data,p+1)<0
                    if g.shader_hash>>16==0x4aa3 and all(k in g.channels for k in(24,25,30,31)):
                        m=np.asarray(g.elements(24))[:,3];s=(m<6)|((m>58)&(m<63))
                        if s.any() and len(np.unique(np.asarray(g.elements(30))[s],axis=0))<=2:   # pose par le montage ; pieces du jeu intactes
                            nb+=int(s.sum())
                            for k,z in NEUTRE.items():
                                e=np.ascontiguousarray(g.elements(k)).view('u1').reshape(g.count,-1).copy()
                                if k>25 and e.shape[1]==8:z=np.array(np.frombuffer(bytes(z),'<i2')/8192,'<f4').tobytes()
                                e[s]=np.frombuffer(bytes(z),np.uint8);ch+=int((e!=np.ascontiguousarray(g.elements(k)).view('u1').reshape(g.count,-1)).any(1).sum());ec(k,e)
                    if v=='porsche' and 4 in g.channels:
                        N,qq=dn(g.elements(4));P=g.positions().astype(float);T=np.array(g.triangles).reshape(-1,3);f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);A=np.linalg.norm(f,axis=1);f/=A[:,None]+1e-15;NN=N/(np.linalg.norm(N,axis=1)[:,None]+1e-9)
                        lon=np.linalg.norm(N,axis=1);d=(NN[T]*f[:,None]).sum(2);f*=np.sign(np.sign(d).sum(1)+1e-9)[:,None];d=abs(d) if 0 else (NN[T]*f[:,None]).sum(2);mau=(d<np.cos(np.radians(20)))&(A>2e-9)[:,None];s=np.zeros(g.count,bool);s[T[mau]]=True;X=np.zeros((g.count,3))
                        _,w=np.unique(np.c_[np.round(P/1e-4),np.round(NN/.05)],axis=0,return_inverse=True);w=w.ravel();Y=np.zeros((w.max()+1,3));[np.add.at(Y,w[T[:,k]],f*A[:,None]) for k in range(3)];X=Y[w];l=np.linalg.norm(X,axis=1);s&=l>1e-12;X/=l[:,None]+1e-15
                        dv=lambda K:A[((K[T]*f[:,None]).sum(2)<np.cos(np.radians(20))).any(1)].sum()/A.sum();K=np.where(s[:,None],X,NN);R.append((f'{M.index}.{g.index}','%.0f%%->%.0f%%'%(100*dv(NN),100*dv(K))))
                        e=np.where(s,cn(np.where(s[:,None],X,NN),qq),qq).astype('<u4');ec(4,e.view('u1').reshape(-1,4))
            print(v,q,'sommets peinture',nb,'valeurs changees',ch,R,'ECRIT' if W else 'lecture',flush=True)
    shutil.rmtree(t,ignore_errors=True)
    if W:D.flush()
if __name__=='__main__':main()
