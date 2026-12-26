"""capot_os.py <super|hyper|sport|europe> [ecrit] : capot (et couvercle arriere) lies a os *_mesh -> os charniere parent (bonnet / boot).
Le jeu monte au hasard un capot d'atelier (<voiture>_bonnet_01..., vides par blank_parts) et cache alors bonnet_mesh : voiture sans capot (RS6, 26/12). Charniere jamais cachee, meme mouvement. Rigide (canal 33). A refaire apres assemblage."""
import sys,json,struct,numpy as np,vraies_matieres as Z;V=Z.V
def main():
    n=sys.argv[1];W=sys.argv[-1]=='ecrit';S=Z.S;st={r['hash'][2:].lower():r['start'] for r in json.load(open({'super':S+'tempesta/liste.json','hyper':S+'zorrusso/liste.json','sport':S+'italirsx/liste.json','europe':S+__import__('os').environ.get('EU','rs6')+'/liste.json'}[n],encoding='utf8'))}
    F=open(Z.A[n],'r+b' if W else 'rb');import os,shutil;t=S+'tmp_cap'
    for v,(a,*h) in Z.H.items():
        if not(a==n or n=='europe' and a=='sport' and Z.A[n].endswith('sport.rpf')):continue
        for q,x in zip(('hi','mid'),h):
            c0=V.load(S+f'{v}/fen/{q}' if v not in('bmw','porsche') else Z.I8+x);lv,lp=len(c0.v),len(c0.p);at=st[x]+16;shutil.rmtree(t,ignore_errors=True);os.makedirs(t)
            F.seek(at);open(t+'/x.virtual','wb').write(F.read(lv));open(t+'/x.physical','wb').write(F.read(lp));c=V.load(t);R=[]
            for nm in('bonnet_mesh',):
                b=next((b for b in c.bones if b.name==nm),None)
                if b is None or c.bones[b.parent].name.lower()!=nm[:-5]:continue
                i,p=b.index,b.parent
                for m in c.models:
                    if m.level:continue
                    ok=False
                    for g in m.geometries:
                        j=g.channels.get(20)
                        if g.count<4 or j is None:continue
                        E=np.ascontiguousarray(g.elements(20)).view('u1').reshape(g.count,-1).copy();dt='<u2' if j.code in(0x39,0xc) else 'u1';J=E.view(dt).reshape(g.count,-1);pm=c.palette_map(m);s=np.array([pm(int(k)) for k in J[:,0]])==i
                        if not s.any():continue
                        assert m.palette_form=='mask' and (J[s,0]==i).all(),(v,q,nm,m.index,g.index,m.palette_form)
                        assert J.shape[1]==1 or 16 not in g.channels or (np.asarray(g.elements(16)).reshape(g.count,-1)[s,1:]==0).all()
                        J[s,0]=p;ch=g.ch33();ok=True;R.append((nm,f'{m.index}.{g.index}',int(s.sum())))
                        if W:
                            o=at+lv+g.data_at+g.channels[20].offset;F.seek(o);F.write(E.tobytes())
                            if ch is not None and ch.shape[1]==4:
                                k=ch.astype('<u2').copy();k[s,0]=0x8000|p;k[s,1:]=np.clip(np.rint(g.positions()[s]*8192+32768),0,65535);F.seek(at+lv+g.data_at+g.channels[33].offset);F.write(k.tobytes())
                            # mots d'os des paquets
                            N=len(g.meshlets);hd=np.frombuffer(g.index_data,'<u4',3)
                            if int(hd[0])>>30&1:
                                o=at+lv+g.index_at+4*(3+4*N+int(hd[1])+(int(hd[2])+1)//2);F.seek(o);w=np.frombuffer(F.read(2*N),'<u2').copy();assert set(w.tolist())<={x_.bone_word if x_.bone_word is not None else 65535 for x_ in g.meshlets}|{65535};w[w==i]=p;F.seek(o);F.write(w.tobytes())
                    if ok and W:
                        o=at+m.palette_ptr+4*(p>>5);F.seek(o);w=int.from_bytes(F.read(4),'little');assert w==m.palette_words[p>>5];m.palette_words[p>>5]=w|1<<(p&31);F.seek(o);F.write((w|1<<(p&31)).to_bytes(4,'little'))
            print(v,q,R,'ECRIT' if W else 'lecture',flush=True)
    shutil.rmtree(t,ignore_errors=True)
if __name__=='__main__':main()
