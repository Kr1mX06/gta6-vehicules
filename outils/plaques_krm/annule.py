import sys,numpy as np,paq
for v in sys.argv[1:]:
    for q in('hi','mid'):
        d=np.load(f'avant_{v}_{q}.npz')
        with open(paq.VO[v][0],'r+b') as f:
            for k in sorted(d.files):f.seek(int(k.split('_')[1]));f.write(d[k].tobytes())
        print('remis',v,q)
