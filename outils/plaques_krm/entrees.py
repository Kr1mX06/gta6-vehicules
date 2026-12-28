import struct,collections
f=open('../game/custom/super/tex/textures_v17.ttpf','rb');n=struct.unpack('<4I',f.read(16))[2];d=f.read(24*n);X=[struct.unpack_from('<4I',d,16*i) for i in range(n)];P=sorted({x[2]&0x1fffff for x in X});nx=dict(zip(P,P[1:]))
C=collections.defaultdict(collections.Counter)
for i,x in enumerate(X):
    if i in(405,101,180,591,748):continue
    k=((x[0]&0x3fff)+1,(x[0]>>14&0x3fff)+1,x[0]>>28,hex(x[1]&0x3ff));C[k][(hex(x[1]),hex(x[3]),(nx.get(x[2]&0x1fffff,0)-(x[2]&0x1fffff))*4096)]+=1
for k in sorted(C):
    if k[0] in(256,512,1024) and k[3] in('0x243','0x31b','0x313','0x241'):print(k,C[k].most_common(5))
for i in(405,101,180,591,748):x=X[i];print(i,[hex(a) for a in x],(nx[x[2]&0x1fffff]-(x[2]&0x1fffff))*4096)
