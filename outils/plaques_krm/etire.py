# triangles dont sommets suivent os differents (= etirement a l'ouverture), mots de paquets et canal 33 incoherents
import sys,json,numpy as np,paq;V=paq.V
paq.VO['vitello']=(paq.SU,'cc782a6096986729','8a9521423a19b516','tempesta');paq.SL['vitello']={'hi':'2.1','mid':'2.2'}
for v in (sys.argv[1:] if __name__=='__main__' else []):
    for q in('hi','mid'):
        c,g0,_=paq.charge(v,q);B=c.bones
        def mob(i):   # piece ouvrante qui porte cet os
            while i>=0:
                n=B[i].name
                if n in('bonnet','boot') or n.startswith('door_') and n.count('_')==3 or n in('door_dside_f','door_pside_f'):return n
                i=B[i].parent
            return 'fixe'
        MB=[mob(i) for i in range(len(B))];print('##',v,q)
        for m in c.models:
            if m.level:continue
            pm=c.palette_map(m)
            for g in m.geometries:
                if g.count<4:continue
                J=g.joints(20);T=np.array(g.triangles).reshape(-1,3);P=g.positions()
                if J is None:
                    w=np.array([k.bone_word if k.bone_word is not None else -1 for k in g.meshlets]);print('  sans canal 20',m.index,g.index,set(w.tolist()));continue
                j=np.array([pm(int(x)&0xFFF) for x in J[:,0]]);mv=np.array([MB[x] for x in j]);wt=g.weights(16)
                mel=(mv[T]!=mv[T[:,:1]]).any(1);bad=[]
                for k in g.meshlets:
                    u=set(j[k.vertices])
                    if len(u)==1 and k.bone_word not in(None,0xFFFF) and pm(k.bone_word)!=next(iter(u)):bad.append((k.bone_word,B[next(iter(u))].name))
                    if len(u)>1:bad.append(('melange',tuple(sorted(B[x].name for x in u)),k.bone_word))
                ch=g.ch33();r=''
                if ch is not None and ch.shape[1]==4:
                    a=ch[:,0]&0x7FFF;rig=ch[:,0]&0x8000>0;d=(pm and np.array([a[x]!=j[x] for x in range(len(a))]))&rig;r=f'ch33 rigide {rig.mean():.2f} os differents {int(d.sum())} '+str({(B[int(x)].name if x<len(B) else x,B[int(y)].name) for x,y in zip(a[d][:4000],j[d][:4000])})[:200]
                    pe=np.abs((ch[:,1:].astype(float)-32768)/8192-P).max(1);r+=f' place max {pe[rig].max() if rig.any() else 0:.4f}'
                o=(mv!='fixe').any();
                if mel.any() or bad or o:print('  ',m.index,g.index,hex(g.shader_hash),'som',g.count,{x:int((mv==x).sum()) for x in set(mv)},'TRI MELANGES',int(mel.sum()),'paquets faux',len(bad),bad[:3],'poids',None if wt is None else int((wt[:,1:]>0).any(1).sum()),r)
