"""noirs_brillants.py europe [ecrit] : garnitures noires (id 7 = plastique use/tache) vues de dehors -> 44 = noir brillant propre du jeu (present sur Jugular et Schafter d'origine). Dessous, passages de roue, coffre, moteur : 7 garde. Sur place, apres vraies_matieres."""
import sys,json,os,shutil,numpy as np,vraies_matieres as Z;V=Z.V
B={24:'0000002c',25:'0080803f',28:'6e012c1a',30:'00000020',31:'0000ff1f'}
def main():
    n=sys.argv[1];W=sys.argv[-1]=='ecrit';S=Z.S;EU=os.environ.get('VV') or os.environ.get('EU','rs6');st={r['hash'][2:].lower():r['start'] for r in json.load(open({'super':S+'tempesta/liste.json','hyper':S+'zorrusso/liste.json','sport':S+'italirsx/liste.json','europe':S+EU+'/liste.json'}[n],encoding='utf8'))}
    N44=B if n=='europe' or EU=='bmw' else {**B,24:'00000069',28:'1d00d11f',30:'0000ff1f',31:'0100ff1f'};F=open(Z.A[n],'r+b' if W else 'rb');t=S+'tmp_n44_'+EU
    for q,x in zip(('hi','mid'),Z.H[EU][1:]):
        c0=V.load(S+f'{EU}/fen/{q}' if EU not in('bmw','porsche') else Z.I8+x);lv,lp=len(c0.v),len(c0.p);at=st[x]+16;shutil.rmtree(t,ignore_errors=True);os.makedirs(t);F.seek(at);open(t+'/x.virtual','wb').write(F.read(lv));open(t+'/x.physical','wb').write(F.read(lp));c=V.load(t)
        G=[(m,g,g.positions().astype(float),np.array(g.triangles).reshape(-1,3)) for m in c.models if not m.level for g in m.geometries if g.count>3 and g.joints() is not None]
        Q=[Z.points(P,T,.006) for _,_,P,T in G];X=np.concatenate([a[0] for a in Q]);D=np.zeros(len(X),'u1')
        for k in range(8):
            for z in(-.05,-.45,-1.):D+=Z.vus(X,(np.cos(k*np.pi/4+z),np.sin(k*np.pi/4+z),z),.012)
        D+=Z.vus(X,(0,.01,-1),.012);D=D>=3;o=0
        for (m,g,P,T),(_,i,w) in zip(G,Q):
            d=D[o:o+len(i)];o+=len(i)
            if g.shader_hash>>16==0x3892 and 25 in g.channels:   # verre de feu : octet 0 du canal 25, 02 = clair, 0e = rouge (M5 : un cote sur deux blanc, 26/12)
                f=c.palette_map(m);j=Z.lu(g);s=np.isin(j,[k for k in np.unique(j).tolist() if c.bone_name(f(int(k))).startswith(('taillight','brakelight'))]);E=np.ascontiguousarray(g.elements(25)).view('u1').reshape(g.count,-1).copy();z=s&(E[:,0]!=14)
                print(EU,q,f'{m.index}.{g.index}','verre arriere',int(s.sum()),'-> rouge',int(z.sum()))
                if W and z.any():E[z,0]=14;F.seek(at+lv+g.data_at+g.channels[25].offset);F.write(E.tobytes())
                continue
            if g.shader_hash>>16!=0x4aa3 or 24 not in g.channels:continue
            e=lambda k:np.ascontiguousarray(g.elements(k)).view('u1').reshape(g.count,-1).copy()
            id_=e(24)[:,3];f=c.palette_map(m);j=Z.lu(g);hab=np.isin(j,[k for k in np.unique(j).tolist() if c.bone_name(f(int(k))).startswith(('interior','seat','steer'))])
            if np.isin(id_,(7,44)).sum()<20 or not all(k in g.channels for k in B) or g.channels[28].size!=4:continue
            r=Z.ilots(g.count,T);tr=r[T[i,0]];A=np.bincount(tr,w,g.count);vu=np.bincount(tr,w*d,g.count);s=np.isin(id_,(7,44) if os.environ.get('REPARE') else (7,))&~hab&((vu/(A+1e-12))[r]>.12)&(P[:,2]>P[:,2].min()-1)
            print(EU,q,f'{m.index}.{g.index}','noirs',int((id_==7).sum()),'-> brillants',int(s.sum()),'aire vue %.2f m2'%vu[np.unique(r[s])].sum() if s.any() else '',flush=True)
            if W and s.any():
                for k,h in N44.items():
                    E=e(k);z=np.frombuffer(bytes.fromhex(h),np.uint8);E[s]=z if E.shape[1]==4 else Z.code(g,k,np.frombuffer(bytes.fromhex(h),'<i2')[None]/8192.);F.seek(at+lv+g.data_at+g.channels[k].offset);F.write(E.tobytes())
    shutil.rmtree(t,ignore_errors=True)
if __name__=='__main__':main()
