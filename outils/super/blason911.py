"""blason911.py [ecrit] : blason Porsche abaisse de 1,2 mm, tranche doree (visible et cassee cote droit) cachee sous capot. Archive sport finie, en place. A refaire apres assemblage sport."""
import sys,json,os,shutil,struct,numpy as np;R='C:/ps5-autoloader/krims-menu/vimod/';sys.path.insert(0,R+'tools/research');import vehfmt as V
F=R+'game/custom/i8v13/out/vehicles_cars_sport.rpf';W=sys.argv[1:]==['ecrit'];D=np.memmap(F,np.uint8,'r+' if W else 'r');st={r['hash'][2:].lower():r['start'] for r in json.load(open(R+'game/custom/super/italirsx/liste.json',encoding='utf8'))};BAS=1.2e-3
for x in('92058099bf07c8f0',):
    d=V.load(R+'game/custom/i8v13/relu/hash_'+x);lv,lp=len(d.v),len(d.p);at=st[x]+16;t=R+'game/custom/super/tmp_bl';shutil.rmtree(t,ignore_errors=True);os.makedirs(t)
    open(t+'/x.virtual','wb').write(D[at:at+lv].tobytes());open(t+'/x.physical','wb').write(D[at+lv:at+lv+lp].tobytes());c=V.load(t);shutil.rmtree(t)
    g=c.models[1].geometries[4];P=g.positions();assert g.count<130 and P[:,1].min()>1.96
    u=np.array(g.elements(28)).reshape(-1,4).copy().view('<i2')/32767;T=np.array(g.triangles).reshape(-1,3)
    mur=(abs(u[:,0]-.0412)<.0012)&(u[:,1]<.0095)&(u[:,1]>.0055);tm=mur[T].all(1);mur=np.zeros(g.count,bool);mur[T[tm].ravel()]=True;assert not (mur[T].any(1)&~tm).any()
    n=np.linalg.svd(P-P.mean(0))[2][2];n*=np.sign(n[2])
    if tm.sum() and np.ptp(P[mur],0).max()<.001:print(x,'deja fait');continue
    Q=P-n*BAS;Q[mur]=P.mean(0)-n*.02
    h=g.data[:0x80];o=np.array(struct.unpack_from('<3f',h,0x60));s=np.array(struct.unpack_from('<3f',h,0x70));ax={0:[2,1,0],1:[2,0,1],2:[0,1,2]}[struct.unpack_from('<I',h,0x6C)[0]]
    q=np.stack([np.rint((Q[:,a]-o[l])/s[l]) for l,a in enumerate(ax)],1);print(x,'tranche',int(mur.sum()),'som',int(tm.sum()),'tri ; bornes',q.min(0),q.max(0));assert (q>=0).all() and (q<[2**24,2**24,2**16]).all()
    q=q.astype(np.uint64);e0=np.array(g.elements(0)).astype(np.uint64);lo=q[:,0]<<np.uint64(8)|(q[:,1]&np.uint64(255));hi=(q[:,1]>>np.uint64(8))|(q[:,2]<<np.uint64(16));E=np.c_[lo.astype('<u4'),hi.astype('<u4')].astype('<u4').view(np.uint8).reshape(-1,8)
    C=g.channels[0];b=c.p.find(g.data);assert b>=0 and c.p.find(g.data,b+1)<0;y=D[at+lv+b+C.offset:at+lv+b+C.offset+8*g.count].reshape(-1,8);assert (np.asarray(y)==np.array(g.elements(0))).all()
    if W:y[:]=E;print('ECRIT')
if W:D.flush()
