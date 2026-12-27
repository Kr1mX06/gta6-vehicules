# paquets de l'emplacement ecusson, lus DANS archives finies (celles posees sur PS5)
import sys,os,json,shutil,numpy as np
R='C:/ps5-autoloader/krims-menu/vimod/';sys.path.insert(0,R+'tools/research');import vehfmt as V
S=R+'game/custom/super/';I8=R+'game/custom/i8v13/relu/hash_'
SP=S+'rs6/out/vehicles_cars_sport.rpf';M5=S+'m5/out/vehicles_cars_sedan.rpf';SU=S+'tempesta/out/vehicles_cars_super.rpf'
def env(v):return dict(l.split('=',1) for l in open(S+v+'/env').read().split('\n') if '=' in l)
e1,e2=env('rs6'),env('m5')
VO=dict(rs6=(SP,e1['FRAG'],e1['MID'],'rs6'),m5=(M5,e2['FRAG'],e2['MID'],'m5'),tempesta=(SU,'0814dd16a74f787f','a0469e0509a41059','tempesta'),bmw=(SP,'62367f8c81abab61','8301db4a578f18c5','rs6'),porsche=(SP,'92058099bf07c8f0','cef88580b8f15c31','rs6'))
SL={v:json.load(open(S+v+'/reglages.json'))['couleur'] for v in('rs6','m5','tempesta')};SL['bmw']=SL['porsche']={'hi':'1.3','mid':'1.3'}
def charge(v,q):
    a,h,m,l=VO[v];x=(h if q=='hi' else m).lower();st={r['hash'][2:].lower():r['start'] for r in json.load(open(S+l+'/liste.json',encoding='utf8'))}[x]
    c0=V.Car(S+f'{v}/fen/{q}' if v not in('bmw','porsche') else I8+x);lv,lp=len(c0.v),len(c0.p);t=R+f'plaques_krm/tmp_{v}_{q}';shutil.rmtree(t,ignore_errors=True);os.makedirs(t)
    with open(a,'rb') as f:
        f.seek(st+16);open(t+'/x.virtual','wb').write(f.read(lv));open(t+'/x.physical','wb').write(f.read(lp))
    c=V.Car(t);shutil.rmtree(t);mi,gi=map(int,SL[v][q].split('.'));g=[m for m in c.models if (m.level,m.index)==(0,mi)][0].geometries[gi]
    return c,g,st+16+lv     # +data_at = place dans archive
if __name__=='__main__':
    for v in sys.argv[1:]:
        for q in('hi','mid'):
            c,g,base=charge(v,q);P=g.positions();uv=g.elements(28).copy().view('<i2').reshape(g.count,-1)[:,:2]/8192;J=g.joints(20)
            print('##',v,q,SL[v][q],'sommets',g.count,'tri',len(g.triangles),'bone words',g.has_bone_words,'boite',np.round(g.box,3).tolist(),{k:(hex(x.code),x.size) for k,x in g.channels.items()})
            for k,m in enumerate(g.meshlets):
                I=np.array(m.vertices);p=P[I];b={c.bones[int(x)].name if int(x)<len(c.bones) else int(x) for x in(J[I,0]&0xFFF)} if J is not None else m.bone_word
                T=g.triangles[m.first_triangle:m.first_triangle+m.nt];n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);n=n.sum(0)/(np.linalg.norm(n.sum(0))+1e-12)
                print(k,'nv',m.nv,'nt',m.nt,b,m.bone_word,'min',p.min(0).round(3).tolist(),'max',p.max(0).round(3).tolist(),'n',n.round(2).tolist(),'mots',[hex(x) for x in m.words],'uv',uv[I].min(0).round(2).tolist(),uv[I].max(0).round(2).tolist())
