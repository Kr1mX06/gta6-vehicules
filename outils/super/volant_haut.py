"""volant_haut.py <voiture> : remonte volant (reglages.json "volant_haut", m) apres logos : mains du conducteur = place du volant d'origine + deplacement siege. A lancer 1 fois apres groupes + logos."""
import sys,json,glob,os,numpy as np
v=sys.argv[1];h=json.load(open(v+'/reglages.json')).get('volant_haut',0)
for g in('groups','groups_mid'):
    if not h:break
    n=0
    for f in glob.glob(f'{v}/{g}/*.npz'):
        d=dict(np.load(f))
        if 'tags' not in d:continue
        s=np.isin(d['tag'],[i for i,t in enumerate(d['tags']) if str(t).endswith('@b.steeringwheel')])
        if s.any():d['pos']=d['pos'].copy();d['pos'][s,2]+=h;np.savez(f,**d);n+=int(s.sum())
    for f in('centre_volant.npy','axe_volant.npy'):
        f=f'{v}/{g}/{f}'
        if os.path.exists(f):
            c=np.load(f)
            if c.shape==(3,):c=c.copy();c[2]+=h;np.save(f,c)
            else:print('axe non deplace',f,c.shape)
    print(v,g,'volant remonte',h,n,'sommets')
