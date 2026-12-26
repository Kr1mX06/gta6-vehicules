"""paires zone(canal 33)-os : voiture finie contre donneur"""
import sys,glob,numpy as np;sys.path.insert(0,'tools/research');import vehfmt as V
from collections import Counter,defaultdict
def paires(p):
    c=V.load(p);R=defaultdict(Counter);S=defaultdict(Counter)
    for M in c.models:
        if M.level:continue
        f=c.palette_map(M)
        for g in M.geometries:
            J=g.joints();h=g.ch33()
            if g.count<4 or h is None:continue
            w={}
            if J is None:
                b=np.full(g.count,-1)
                for m in g.meshlets:b[m.vertices]=m.bone_word if m.bone_word is not None else -1
            else:b=np.array([f(int(k)) for k in J[:,0]])
            W=g.weights();ok=np.ones(g.count,bool) if W is None else W[:,0]==255
            for z,k in zip(h[ok,0].tolist(),b[ok].tolist()):R[z][k]+=1;S[(f'{M.index}.{g.index}',k)][z]+=1
    return c,R,S
if __name__=='__main__':
    for a in sys.argv[1:]:
        v,d=a.split('=');c,R,S=paires(f'game/custom/super/{v}/fen/hi');e,Q,_=paires(d);n=lambda k:e.bone_name(k)
        print('==',v,'zones donneur',len(Q))
        for z in sorted(R):
            for k,x in R[z].items():
                if k not in Q[z] and x>10:print('  zone',z&0x7fff,'drap' if z&0x8000 else '','os',n(k),x,'| donneur:',{n(i):y for i,y in Q[z].most_common(4)})
