"""eclats.py [ecrit] : Aventador, eclats noirs lies a boot_mesh (coffre avant) rendus a la caisse : os, canal 33 et mot de paquet du voisin fixe"""
import sys,struct,numpy as np,paq,etire,surf
E=sys.argv[-1]=='ecrit';W=[]
for q in('hi','mid'):
    c,g0,base=paq.charge('vitello',q);B=c.bones;bi=c.bone_by_name['boot_mesh'].index
    for m in c.models:
        if m.level:continue
        for g in m.geometries:
            J=g.joints(20)
            if J is None or g.shader_hash!=0x4aa38282:continue
            j=J[:,0]&0xFFF;s=j==bi
            if not s.any():continue
            look=np.asarray(g.elements(24))[:,3];P=g.positions();print(q,m.index,g.index,'som',int(s.sum()),'ids',np.unique(look[s]).tolist(),'code20',hex(g.channels[20].code))
            if set(np.unique(look[s]))&{0}:continue          # peinture = vraie tole du coffre
            fx=np.where(~s&np.isin(look,(7,44,105,23)))[0];D=np.array([np.linalg.norm(P[fx]-p,axis=1) for p in P[s]]);d=D.min(1);n=fx[D.argmin(1)];print('   voisin fixe : max mm %.2f'%(d.max()*1000),'a moins 0,2 mm',int((d<2e-4).sum()),'os',{B[int(x)].name:int((j[n]==x).sum()) for x in set(j[n].tolist())})
            c33=g.ch33();print('   ch33 eclat',c33[np.where(s)[0][0]].tolist(),'voisin',c33[n[0]].tolist(),'P',P[np.where(s)[0][0]].round(3).tolist(),'voisins uniques',np.unique(c33[n],axis=0)[:4].tolist())
            ks=[k for k,x in enumerate(g.meshlets) if s[x.vertices].any()];print('   paquets',[(k,g.meshlets[k].bone_word,bool(s[g.meshlets[k].vertices].all())) for k in ks])
            bs=c.bone_by_name['bodyshell'].index;C=g.channels;D=bytearray(g.data);X=bytearray(g.index_data)
            I=np.where(s)[0];e=np.array(g.elements(20)).reshape(g.count,-1).copy();e.view('<u2').reshape(g.count,-1)[I,0]=bs;h=c33.astype('<u2').copy();h[I]=c33[n];assert (g.weights(16)[I,1:]==0).all()
            D[C[20].offset:C[20].offset+e.size]=e.tobytes();D[C[33].offset:C[33].offset+8*g.count]=h.tobytes();nm,nt=len(g.meshlets),len(g.triangles);l=struct.unpack_from('<I',X,8)[0];bw=4*(3+4*nm+nt+(l+1)//2)
            for k in ks:assert s[g.meshlets[k].vertices].all() and struct.unpack_from('<H',X,bw+2*k)[0]==bi;struct.pack_into('<H',X,bw+2*k,bs)
            for p,a,b_ in((base+g.data_at,bytes(g.data),bytes(D)),(base+g.index_at,bytes(g.index_data),bytes(X))):W.append((p,a,b_))
A=paq.VO['vitello'][0]
with open(A,'r+b' if E else 'rb') as f:
    for p,a,b_ in W:f.seek(p);assert f.read(len(a))==a
    if E:
        np.savez_compressed('avant_eclats_vitello.npz',**{f'{i}_{p}':np.frombuffer(a,np.uint8) for i,(p,a,_) in enumerate(W)})
        for p,_,b_ in W:f.seek(p);f.write(b_)
        print('ECRIT',len(W))
