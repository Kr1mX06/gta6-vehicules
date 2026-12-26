import sys,json,numpy as np;sys.argv=['x','x','0','thrax/fen/hi','1.3','x']
exec(open('matiere_ecu.py',encoding='utf8').read().split("if __name__")[0]);u8=lambda b:np.frombuffer(b,'<f4')
S=dict(thrax='1.3',emerus='1.3',vitello='2.1',furia='2.2',tempesta='1.6',zorrusso='1.3',italirsx='2.2',bmw='1.3')
B=None
for w_,sl in S.items():
    c=V.load({'bmw':'../i8v13/relu/hash_62367f8c81abab61'}.get(w_,w_+'/fen/hi'));v=c.v
    mi,gi=map(int,sl.split('.'));m=[m for m in c.models if (m.level,m.index)==(0,mi)][0];g=m.geometries[gi]
    k=cles(g.shader);print('==',w_,'mat',g.shader,{n:k[n][1][:6] for n in k if n in(0,3,8,13,18,21)})
    e=lambda q:np.array(g.elements(q)).reshape(g.count,-1);i=e(24)[:,3]
    print('   ',{q:np.unique(e(q)[i==120],axis=0)[:2].tolist() for q in(24,25,29,30,31)})
    sp=V.ptr(v,V.ptr(v,c.drawable+0x10)+0x10);s=V.ptr(v,sp+8*g.shader);h=bytes(v[s:s+0x60]);print('   ',[h[a:a+8][::-1].hex() for a in range(0,0x60,8)])
    for a in range(0,0x60,8):
        w=int.from_bytes(h[a:a+8],'little')
        if w>>28==5 and a!=0:
            q=V.ptr(v,s+a);f=u8(bytes(v[q:q+512]));print('     +%x'%a,[round(float(x),3) if 1e-4<abs(x)<1e5 or x==0 else '.' for x in f[:128]])
