"""Steering wheel pieces (rim, spokes, hub, buttons) go from the interior bone to steeringwheel; badge already there."""
import sys
import numpy as np
W='game/custom/i8v11/'
def ilots(d):
    _,q=np.unique(np.round(d['pos'],4),axis=0,return_inverse=True);q=q.ravel();L=np.arange(q.max()+1)
    def f(x):
        while L[x]!=x:L[x]=L[L[x]];x=L[x]
        return x
    for t in q[d['idx']]:
        a,b,c=f(t[0]),f(t[1]),f(t[2]);L[b]=a;L[f(c)]=f(a)
    r=np.array([f(x) for x in range(len(L))]);return r[q]
b=np.load(W+'groups/badge.npz');s=b['tag']==b['tags'].tolist().index('badge@b.steeringwheel')
P=b['pos'][s];C=P.mean(0) if len(P) else 0;C=(P.min(0)+P.max(0))/2;N=b['nrm'][s].mean(0);N/=np.linalg.norm(N)
if __name__=='__main__':
    print('logo centre',C.round(4),'normale',N.round(3),'angle',np.degrees(np.arctan2(N[2],-N[1])).round(1),'(os 19.9)')
    for g in('int_a','int_b','int_c','trim_a'):
        d=np.load(W+f'groups/{g}.npz');r=ilots(d)
        for i in np.unique(r):
            v=d['pos'][r==i]-C;h=v@N;rr=np.linalg.norm(v-h[:,None]*N,axis=1)
            if rr.min()<.2 and abs(h).min()<.1 and rr.max()<.5:
                print(f'{g:7}{i:6} som {len(v):5} rayon {rr.min():.3f}-{rr.max():.3f} axe {h.min():.3f}..{h.max():.3f}',str(d['tags'][d['tag'][r==i][0]]),v.mean(0).round(2))
    if '--ecrit' in sys.argv:      # run once after installe_int.py; again = nothing left to move
        import shutil,os
        for d_ in('groups','groups_mid'):
            for g in('int_a','int_b','int_c','trim_a'):
                f=W+f'{d_}/{g}.npz';d=dict(np.load(f));r=ilots(d);tags=d['tags'].tolist();tag=d['tag'].copy();n=0
                for i in np.unique(r):
                    q=r==i;v=d['pos'][q]-C;h=v@N;rr=np.linalg.norm(v-h[:,None]*N,axis=1)
                    if rr.max()<.2 and h.max()>-.06 and h.min()>-.11 and h.max()<.03:
                        for k in np.unique(d['tag'][q]):
                            t=tags[k]
                            if not t.endswith('@b.interior'):continue
                            t=t.replace('@b.interior','@b.steeringwheel')
                            if t not in tags:tags.append(t)
                            tag[q&(d['tag']==k)]=tags.index(t);n+=int((q&(d['tag']==k)).sum())
                assert (tag[d['idx']]==tag[d['idx']][:,:1]).all(),f
                d['tag']=tag;d['tags']=np.array(tags);print(d_,g,n,'sommets sur le volant')
                if n:np.savez(f,**d)
            f=W+f'{d_}/badge.npz';d=dict(np.load(f));s=d['tag']==d['tags'].tolist().index('badge@b.steeringwheel')
            v=(d['pos'][s]-C)@N
            if v.max()<.002:d['pos'][s]+=(N*.0025).astype('f4');np.savez(f,**d);print(d_,'logo avance 2.5 mm')
