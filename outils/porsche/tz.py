import sys;sys.path.insert(0,'tools/import')
import numpy as np,fit_cells_bones as B,fit_cells as F
for h in('92058099bf07c8f0','cef88580b8f15c31'):
    c=B.vehfmt.load('game/donor/vehicles_cars_sport/raw_hash_'+h);cells,rig,use,p,q=B.donor(c)
    for n in('bodyshell','chassis','interior','door_dside_f','door_pside_f','mirror_l','mirror_r','boot_mesh','bonnet_mesh','headlight_l','headlight_l_glass','taillight_m','taillight_m_glass','headlightcase_lf'):
        ks=[k for k in use[n] if k in cells];e=[np.linalg.norm(F.weights8(p[k])@cells[k]-q[k],axis=1).max() for k in ks]
        print(n,'RIGIDE' if n in rig else '',{k:round(float(x),3) for k,x in zip(ks,e)})
