"""ventilo.py [ecrit] : Senna, efface 2 ventilateurs du jeu (os engine_fan_mesh*), archive hyper finie : sommets ecrases en 1 point. A refaire apres chaque assemblage hyper."""
import sys,os,json,shutil,numpy as np;R='C:/ps5-autoloader/krims-menu/vimod/';sys.path.insert(0,R+'tools/research');import vehfmt as V
S=R+'game/custom/super/';W=sys.argv[1:]==['ecrit'];D=np.memmap(S+'zorrusso/out/vehicles_cars_c06c9f37.rpf',np.uint8,'r+' if W else 'r')
st={r['hash'][2:].lower():r['start'] for r in json.load(open(S+'zorrusso/liste.json',encoding='utf8'))}
for q,x in(('hi','7164f988d9c2a34d'),('mid','26b23cb7757c2446')):
    c0=V.load(S+f'emerus/fen/{q}');lv,lp=len(c0.v),len(c0.p);at=st[x]+16;t=S+'tmp_vent';shutil.rmtree(t,ignore_errors=True);os.makedirs(t)
    for e,o,l in(('virtual',at,lv),('physical',at+lv,lp)):open(f'{t}/x.{e}','wb').write(D[o:o+l].tobytes())
    c=V.load(t);tot=0
    for M in c.models:
        f=c.palette_map(M)
        for g in M.geometries:
            B=g.bones_of_vertex(f)
            if B is None:continue
            N=np.array([next((c.bone_name(k) for k,w in d.items() if w and 'engine_fan' in c.bone_name(k)),'') for d in B])
            if not (N!='').any():continue
            b=c.p.find(g.data);assert b>=0 and c.p.find(g.data,b+1)<0
            C=g.channels[0];P=g.positions();T=np.array(g.triangles).reshape(-1,3);mix=(N[T]!='').any(1)&(N[T]!=N[T][:,:1]).any(1)
            print(q,'niveau',M.level,M.index,g.index,'sommets',(N!='').sum(),'canal',C,'pas',g.stride if hasattr(g,'stride') else '?','triangles mixtes',int(mix.sum()));assert not mix.any()
            y=D[at+lv+b+C.offset:at+lv+b+C.offset+C.size*g.count].reshape(-1,C.size);assert (np.asarray(y).ravel()==np.frombuffer(np.array(g.elements(0)).tobytes(),np.uint8)).all()
            for n in set(N)-{''}:
                i=np.flatnonzero(N==n)
                print('  ',n,len(i),'etendue',np.ptp(P[i],axis=0).round(3).tolist())
                if W:y[i]=np.asarray(y[i[0]]).copy()
            tot+=1
    print(q,'geometries touchees',tot)
if W:D.flush()
shutil.rmtree(S+'tmp_vent',ignore_errors=True)
