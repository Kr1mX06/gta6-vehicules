# regle d'ordre : chaque triangle ne cite pas de sommet plus loin que le suivant attendu (nouveaux sommets dans l'ordre, sans trou)
import sys,numpy as np,paq
def saut(g):
    tw=np.frombuffer(g.index_data,'<u4')[3+4*len(g.meshlets):][:len(g.triangles)];R=[]
    for k,m in enumerate(g.meshlets):
        h=-1;s=0
        for x in tw[m.first_triangle:m.first_triangle+m.nt]:
            for t in(int(x)&127,int(x)>>7&127,int(x)>>14&127):
                if t>h+1:s=max(s,t-h-1)
                h=max(h,t)
        if s or h!=m.nv-1:R.append((k,'saut',s,'dernier cite',h,'nv',m.nv))
    return R
if __name__=='__main__':
    for v in('bmw','m5','rs6','tempesta','porsche'):
        for q in('hi','mid'):
            c,g,_=paq.charge(v,q);t=0
            for m in c.models:
                for x in m.geometries:
                    if x.data_at!=g.data_at:t+=len(saut(x))
            print(v,q,'logos/plaque',saut(g),'| autres emplacements avec trou',t,flush=True)
