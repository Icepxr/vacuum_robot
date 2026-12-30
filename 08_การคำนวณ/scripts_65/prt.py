import pickle,numpy as np,trimesh,itertools,sys,time
from scipy.spatial.transform import Rotation as R
from concurrent.futures import ProcessPoolExecutor
D=pickle.load(open('solids.pkl','rb'))
def mesh(o):
    m=trimesh.Trimesh(o['V'],o['F'],process=True,merge_tex=True); m.merge_vertices(); return m
rng=np.random.default_rng(0)
def fit(hv,L):
    # any 3D orientation fitting an L cube
    best=1e9
    Q=R.random(6000,random_state=1).as_matrix()
    e=np.einsum('nij,kj->nki',Q,hv); s=(e.max(1)-e.min(1)).max(1); i=s.argmin()
    b=Q[i];bs=s[i]
    for st in (6,2,.7):
        q=R.from_rotvec(rng.normal(0,np.radians(st),(2500,3))).as_matrix()@b
        e=np.einsum('nij,kj->nki',q,hv); s=(e.max(1)-e.min(1)).max(1); i=s.argmin()
        if s[i]<bs: bs=s[i]; b=q[i]
    return bs
def flatfit(p,L):  # rotate in plane only
    a=np.radians(np.arange(0,90,.5)); x=np.outer(np.cos(a),p[:,0])-np.outer(np.sin(a),p[:,1]); y=np.outer(np.sin(a),p[:,0])+np.outer(np.cos(a),p[:,1])
    return np.maximum(np.ptp(x,axis=1),np.ptp(y,axis=1)).min()
def job(k):
    m=mesh(D[k][0]); A=m.area_faces; N=m.face_normals; C=m.triangles_center
    hv=m.convex_hull.vertices; res=[]
    dirs=[np.array(d,float) for d in ((0,0,1),(0,0,-1),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0))]
    for d in dirs:
        h=C@d; z0=(m.vertices@d).min(); H=np.ptp(m.vertices@d); c=N@d
        bed=(c<-.99)&(h-z0<.15); over=(c<-np.cos(np.radians(45)))&~bed
        u=np.eye(3)[[i for i in range(3) if abs(d[i])<.5]]; f=flatfit(hv@u.T,0)
        sup=(A[over]*-c[over]*(h[over]-z0)).sum()/1000 # upper bound column volume cm3
        res.append((sup+ (50 if A[bed].sum()<30 else 0),dict(d=''.join('+-'[int(x<0)]+'xyz'[i] for i,x in enumerate(d) if x),bed=A[bed].sum()/100,over=A[over].sum()/100,sup=sup,H=H,sq=f)))
    res.sort(key=lambda x:x[0]); b=res[0][1]
    # wall thickness: rays inward
    n=2500; pts,fi=trimesh.sample.sample_surface(m,n,seed=0); o=pts-N[fi]*1e-3
    loc,ri,_=m.ray.intersects_location(o,-N[fi],multiple_hits=False)
    t=np.full(n,np.nan); t[ri]=np.linalg.norm(loc-o[ri],axis=1)
    # only opposite faces nearly parallel -> real wall
    hit=np.full(n,-1); 
    _,rr,tt=m.ray.intersects_location(o,-N[fi],multiple_hits=False); hit[rr]=tt
    par=(hit>=0)&((N[hit]*N[fi]).sum(1)<-.9); tw=np.where(par,t,np.nan)
    thin=tw<0.8; loct=pts[thin][:1].round(0).tolist() if thin.any() else ''
    return k,dict(wt=m.is_watertight,vol=m.volume/1000,ext=np.ptp(m.vertices,axis=0),**b,cube=fit(hv,220) if max(np.ptp(m.vertices,axis=0))>200 else max(np.ptp(m.vertices,axis=0)),
        p8=100*np.nanmean(tw<.8) if par.any() else 0,p12=100*(np.nan_to_num(tw,nan=9)<1.2).mean(),p5=np.nanpercentile(tw,2) if par.any() else np.nan,loc=loct,bod=len(m.split(only_watertight=False)))
if __name__=='__main__':
    ks=[k for k in D if not k.startswith('REF')]
    with ProcessPoolExecutor(6) as p: r=dict(p.map(job,ks))
    pickle.dump(r,open('print.pkl','wb'))
    print(f"{'part':28s} wt  vol  up bedcm2 overcm2 supcm3  H   sq2D  cube3D  t2%  <0.8% <1.2%  bodies")
    for k,v in r.items(): print(f"{k:28s} {int(v['wt'])} {v['vol']:6.1f} {v['d']} {v['bed']:6.1f} {v['over']:6.1f} {v['sup']:6.0f} {v['H']:5.0f} {v['sq']:6.0f} {v['cube']:6.0f} {v['p5']:5.2f} {v['p8']:5.1f} {v['p12']:5.1f} {v['bod']} {v['loc'] if v['p8']>.5 else ''}")
