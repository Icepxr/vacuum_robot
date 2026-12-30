import pickle,numpy as np,trimesh,itertools,manifold3d as mf
D=pickle.load(open('solids.pkl','rb'))
def man(o,M=None):
    m=trimesh.Trimesh(o['V'],o['F'],process=True); m.merge_vertices()
    v=m.vertices if M is None else m.vertices@M[:3,:3].T+M[:3,3]
    return mf.Manifold(mf.Mesh(np.asarray(v,np.float32),np.asarray(m.faces,np.uint32)))
# clusters in REF files = devices
print("== devices (bbox clusters)")
for k in D:
    if not k.startswith('REF') or k in('REF_Screws_Pins',): continue
    bb=[(o['V'].min(0),o['V'].max(0),o['vol']) for o in D[k]]; n=len(bb); g=list(range(n))
    def f(i):
        while g[i]!=i:i=g[i]
        return i
    for i,j in itertools.combinations(range(n),2):
        if np.all(bb[i][0]<=bb[j][1]+.3) and np.all(bb[j][0]<=bb[i][1]+.3): g[f(i)]=f(j)
    for r in sorted(set(f(i) for i in range(n))):
        I=[i for i in range(n) if f(i)==r]; lo=np.min([bb[i][0] for i in I],0); hi=np.max([bb[i][1] for i in I],0)
        print(f"{k:22s} n={len(I):3d} min={lo.round(1)} max={hi.round(1)} size={(hi-lo).round(1)}")
print("== overlaps >0.5 mm3")
I=[];
for k in D:
    if k=='REF_Screws_Pins': continue
    for i,o in enumerate(D[k]):
        m=man(o)
        if m.is_empty(): print('bad mesh',k,i,m.status()); continue
        I.append((k,i,o['V'].min(0),o['V'].max(0),m))
M=np.eye(4); M[0,0]=M[1,1]=-1; M[0,3]=190; M[1,3]=260
o=D['M1_Motor_cradle_right_x2'][0]; V=o['V']@M[:3,:3].T+M[:3,3]; I.append(('M1_left',0,V.min(0),V.max(0),man(o,M)))
for a,b in itertools.combinations(I,2):
    if a[0]==b[0] and a[0].startswith('REF'): continue
    if np.all(a[2]<b[3]) and np.all(b[2]<a[3]):
        x=(a[4]^b[4]); v=x.volume()
        if v>.5:
            q=x.bounding_box(); print(f"{a[0]}[{a[1]}] x {b[0]}[{b[1]}] {v:.1f} mm3 at {np.round(q,1)}")
print("== screws/pins"); 
for i,o in enumerate(D['REF_Screws_Pins']):
    lo,hi=o['V'].min(0),o['V'].max(0); s=hi-lo
    if s.max()>18 or i<0: print(i,lo.round(1),hi.round(1),s.round(1))
