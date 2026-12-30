import pickle,numpy as np,trimesh,manifold3d as mf,itertools,sys
P=pickle.load(open('asm.pkl','rb'));A=P['A']
def man(V,F):
    m=trimesh.Trimesh(V,F,process=False); m.merge_vertices(digits_vertex=5); m.update_faces(m.nondegenerate_faces())
    try:
        r=mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
        if r.status()==mf.Error.NoError and not r.is_empty(): return r,True
    except Exception: pass
    return mf.Manifold.hull_points(np.asarray(V,np.float32)),False
def load(): 
    I=[];bad=[]
    for k,L in A.items():
        for i,(V,F) in enumerate(L):
            m,ok=man(V,F); I.append((k,i,V.min(0),V.max(0),m)); 
            if not ok: bad.append((k,i))
    return I,bad
if __name__=='__main__':
    I,bad=load(); print('hull fallback:',sorted(set(b[0] for b in bad)))
    R={}
    for a,b in itertools.combinations(I,2):
        if a[0]==b[0] or (a[0].startswith('REF') and b[0].startswith('REF')): continue
        if np.all(a[2]<b[3]) and np.all(b[2]<a[3]):
            x=a[4]^b[4]; v=x.volume()
            if v>.5: q=x.bounding_box(); R.setdefault((a[0],b[0]),[]).append((round(v,1),tuple(np.round(q,1))))
    for k,v in sorted(R.items(),key=lambda t:-max(q[0] for q in t[1])): print(k,v[:2],len(v))
