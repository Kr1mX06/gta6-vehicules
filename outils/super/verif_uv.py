import sys,json,numpy as np;sys.path.insert(0,'C:/ps5-autoloader/krims-menu/vimod/tools/research');import vehfmt as V
def geo(d,sl):
    c=V.load(d);mi,gi=map(int,sl.split('.'));return c,[m for m in c.models if (m.level,m.index)==(0,mi)][0].geometries[gi]
def lit(g,k):return np.array(g.elements(k)).reshape(g.count,-1).copy()
def res(n,g,pr=1):
    o={}
    for k,ch in sorted(g.channels.items()):
        a=lit(g,k);a=a.reshape(len(a),-1);u,q=np.unique(a,axis=0,return_counts=True);j=q.argmax();o[k]=(ch.size,u[j].tolist() if q[j]>.6*len(a) else '%d valeurs'%len(u))
    print(n,o)
c,g=geo('../i8v11/fen/hi','1.3');res('BMW',g);B=c
for v in sys.argv[1:]:
    J=json.load(open(f'{v}/reglages.json'))['couleur']
    for q,G in(('hi','groups'),('mid','groups_mid')):
        c,g=geo(f'{v}/fen/{q}',J[q]);res(v+' '+q,g);u=lit(g,28).copy().view('<i2').reshape(g.count,-1)[:,:2]/8192;P=g.positions();d=np.load(f'{v}/{G}/ecu.npz')
        D=np.c_[d['pos'],d['uv'][:,0],1-d['uv'][:,1]];E=np.c_[P,u];e=[np.abs(E-x)[(np.abs(E[:,:3]-x[:3]).max(1)<2e-4)][:,3:].max(1).min(initial=9) for x in D];e=np.array(e);print('   uv ecart max',e[e<9].max().round(4),'non trouves',(e==9).sum(),'os',{c.bones[int(b)].name if int(b)<len(c.bones) else b:int(k) for b,k in zip(*np.unique(g.joints(20)[:,0],return_counts=True))} if 20 in g.channels else None)
