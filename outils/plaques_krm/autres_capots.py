import sys,numpy as np,paq,json,etire
S=paq.S;HY=S+'zorrusso/out/vehicles_cars_c06c9f37.rpf'
paq.VO.update(furia=(paq.SU,'eb5015bffbc30a47','b6cd93c60c0047b6','tempesta'),emerus=(HY,'7164f988d9c2a34d','26b23cb7757c2446','zorrusso'),thrax=(HY,'db9f66b029a10184','d57d3daa22ca804b','zorrusso'),zorrusso=(HY,'028aedf71471c6fd','a55d73b74a79f41c','zorrusso'),italirsx=(paq.SP,'58ab37f8234ffabd','6acd047416ddfab2','rs6'))
for v in('furia','emerus','thrax','zorrusso','italirsx'):paq.SL[v]=json.load(open(S+v+'/reglages.json'))['couleur']
from capot_ile import lid,iles,cKDTree
if __name__=='__main__':
    for v in sys.argv[1:]:
        for n in(['bonnet','bonnet_mesh','Bonnet'],['boot','boot_mesh']):
            c,O=lid(v,'hi',n);tl=[P[t[l[t[:,0]]==0]].reshape(-1,3) for _,_,_,t,P,l in O if (l[t[:,0]]==0).any()]
            print('##',v,n[0],'tole' if tl else 'sans tole',[(a,b,len(t)) for a,b,g,t,P,l in O])
            if not tl:continue
            K=cKDTree(np.concatenate(tl))
            for a,b,g,t,P,l in O:
                if g.shader_hash!=0x4aa38282:continue
                r=iles(P,t)
                for u in set(r):
                    s=r==u;Q=P[t[s]]
                    if (l[t[s]]==0).any():continue
                    d=K.query(Q.mean(1))[0].mean();A=np.linalg.norm(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]),axis=1).sum()/2
                    if A>.004 and d>.03 or A>.05:print('   ',f'{a}.{b}','tri',int(s.sum()),'aire %.3f'%A,'ecart cm %.1f'%(d*100),Q.reshape(-1,3).min(0).round(2).tolist(),Q.reshape(-1,3).max(0).round(2).tolist())
