import sys,json,numpy as np;sys.argv=['x','x','0','thrax/fen/hi','1.3','x']
exec(open('matiere_ecu.py',encoding='utf8').read().split("if __name__")[0])
S=dict(bmw='1.3',thrax='1.3',emerus='1.3',vitello='2.1',furia='2.2',tempesta='1.6',zorrusso='1.3',italirsx='2.2');B=None
for w_,sl in S.items():
    c=V.load({'bmw':'../i8v13/relu/hash_62367f8c81abab61'}.get(w_,w_+'/fen/hi'));v=c.v;mi,gi=map(int,sl.split('.'));g=[m for m in c.models if (m.level,m.index)==(0,mi)][0].geometries[gi];k=cles(g.shader)
    e=lambda q:np.array(g.elements(q)).reshape(g.count,-1);i=e(24)[:,3];sp=V.ptr(v,V.ptr(v,c.drawable+0x10)+0x10);s=V.ptr(v,sp+8*g.shader);q=V.ptr(v,s+8);f=np.frombuffer(bytes(v[q+4:q+4+92*4]),'<f4')
    x={n:k[n][1][:6] for n in k}
    if B is None:B=f;K=x
    print(w_,'parametres differents',{int(a)+1:(round(float(B[a]),3),round(float(f[a]),3)) for a in np.flatnonzero(abs(B-f)>1e-4)});print('   images differentes',{n:(K[n],x[n]) for n in x if x[n]!=K.get(n)});print('   canaux',{q:np.unique(e(q)[i==120],axis=0)[:2].tolist() for q in(24,25,29,30,31)})
