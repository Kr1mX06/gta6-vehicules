import re,struct,json,numpy as np,paq,surf,glob,os,shutil,sys
sys.path[:0]=[paq.R+'tools'];from gta6hash import hash64
src=open(paq.S+'bas.py',encoding='utf8').read();i=src.index('D=dict(');exec(src[i:src.index('\n',i)]);V=paq.V
def base(v):
    a,_,_,l=paq.VO[v];nom=D[v][1];h=nom.split('_')[1].split('.')[0] if nom.startswith('hash_') else '%016x'%hash64(nom);st={r['hash'][2:].lower():r['start'] for r in json.load(open(paq.S+l+'/liste.json',encoding='utf8'))}[h.lower()]
    d=glob.glob(f'{paq.S}{v}/bas_from/**/*.virtual',recursive=True)+glob.glob(f'{paq.S}{v}/bas_src/**/*.virtual',recursive=True);return a,st,h,d
def reperes(v,pf):
    """table composite 0x40 : adresse de chaque entree dont la place vaut pf (a 3 mm)"""
    F=np.frombuffer(v[:len(v)//16*16],'<f4').reshape(-1,4)
    with np.errstate(invalid='ignore'):return [int(x)*16 for x in np.where((abs(F[:,:3]-pf)<.003).all(1))[0]]
if __name__=='__main__':
    print({k:D[k] for k in D})
    for v in sys.argv[1:]:
        a,st,h,d=base(v);print('##',v,h,hex(st),d[:4])
        for q in('hi','mid'):
            c,g,b=paq.charge(v,q);o=surf.osm(c);W=o['plate_r'];x=c.bone_by_name['plate_r'];ch=V.ptr(c.v,0x28);gr=V.ptr(c.v,0x20);bb=V.ptr(c.v,0x38)
            for gi in range(V.u16(c.v,0x34)):
                r=gr+0x70*gi
                if V.u16(c.v,r+0x10)==x.index:
                    f,l=V.u16(c.v,r+0x1A),V.u16(c.v,r+0x1E)
                    for k in range(f,l):
                        m=np.frombuffer(c.v[ch+0x50*k:ch+0x50*k+0x50],'<f4');print('  ',q,'os',W.round(3),'groupe',gi,'enfant',k,'decalage',m[4:7].round(3))
