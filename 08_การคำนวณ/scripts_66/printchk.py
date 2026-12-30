import pickle,numpy as np,trimesh
from concurrent.futures import ProcessPoolExecutor
P=pickle.load(open('asm.pkl','rb'));A=P['A'];N=[k for k in P['new'] if not k.startswith('REF')]
def f(k):
    V,F=A[k][0]; m=trimesh.Trimesh(V,F,process=True); e=m.extents; H=m.convex_hull.vertices
    best=None
    for ax in range(3):
        o=[i for i in range(3) if i!=ax]; q=H[:,o]
        for a in np.radians(np.arange(0,90,3)):
            r=q@np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); s=np.ptp(r,0); w=max(s.max(),np.ptp(H[:,ax]))
            if best is None or w<best[0]: best=(w,)
    np.random.seed(1); p,fi=trimesh.sample.sample_surface(m,900); n=m.face_normals[fi]
    hit,ri,_=m.ray.intersects_location(p-n*1e-3,-n,multiple_hits=False); th=np.linalg.norm(hit-p[ri],axis=1); th=th[th>.02]
    return k,m.is_watertight,m.body_count,e.round(1),round(best[0],1),np.percentile(th,[1,5,50]).round(2)
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex:
        for k,w,b,e,bs,th in ex.map(f,N): print(f"{k:26s} closed={w} bodies={b} size={e} min-bed {bs} {'<<<220' if bs>216 else ''} wall1/5/50% {th}")
