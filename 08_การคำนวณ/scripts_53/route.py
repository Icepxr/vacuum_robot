import numpy as np,pickle,time,sys
from scipy import ndimage as nd
from skimage.graph import MCP_Geometric
from net import *
t0=time.time(); d=np.load('vox.npz'); O=np.array([-24.,-30.,0.]); SZ=d['OCC'].shape
def box(a,b):
    m=np.zeros(SZ,bool); i=np.floor(np.array(a)-O).astype(int); j=np.ceil(np.array(b)-O).astype(int); m[i[0]:j[0],i[1]:j[1],i[2]:j[2]]=True; return m
JBb=((273,236.5,73),(327,245,107)); JSb=((JSC[0]-12,JSC[1]-10,JSC[2]-8),(JSC[0]+12,JSC[1]+10,JSC[2]+8))
for n,b in(('JB',JBb),('JS',JSb)): print(n,'overlap voxels',int((d['OCC']&box(*b)).sum()))
own=pickle.load(open('own.pkl','rb')); FU=np.unpackbits(own['REF_Fuse'])[:np.prod(SZ)].reshape(SZ).astype(bool)
CUT=box((204,64.5,60),(230,80.5,80)); T12=np.unpackbits(own['T12_Power_shelf'])[:np.prod(SZ)].reshape(SZ).astype(bool); print('T12 cut volume mm3',int((T12&CUT).sum()),'others there',[k for k,g in own.items() if (np.unpackbits(g)[:np.prod(SZ)].reshape(SZ).astype(bool)&CUT).any()])
OCC=d['OCC']&~FU&~(T12&CUT); F2=np.roll(FU,FS,axis=0); print('shifted fuse overlaps',int((OCC&F2).sum())); OCC|=F2|box(*JBb)|box(*JSb)
for n,a,b in PLUG:
    if n!='XT60':
        q=box(a,b); w=int((OCC&q).sum()); 
        if w: print('plug',n,'overlap',w,[k for k,g in own.items() if (np.unpackbits(g)[:np.prod(SZ)].reshape(SZ).astype(bool)&q).any()])
        OCC|=q
mov=nd.binary_dilation(d['wheels'],iterations=4)|nd.binary_dilation(d['brush'],iterations=3)
SERV=box((-24,91,13),(84,169,76))|box((117,187,30),(248,228,118))|box((117,228,84),(226,284,118))
hard=OCC|~d['ins']|mov|d['LIFT']|SERV
base=OCC|~d['ins']|mov          # for leads that may enter lift / battery zone
sd=lambda m:(nd.distance_transform_edt(~m)-np.maximum(nd.distance_transform_edt(m)-1,0)).astype(np.float32)
E1=sd(hard);E1b=sd(base)
np.savez('sdf.npz',hard=E1,base=E1b)
np.savez_compressed('serv.npz',S=SERV)
near=nd.distance_transform_edt(~(d['LIFT']|nd.binary_dilation(d['doors'],iterations=1))).astype(np.float32)
sub=lambda a:a[::2,::2,::2]
Eh,Eb,Nr=sub(E1),sub(E1b),sub(near); sh=Eh.shape
G=np.stack(np.meshgrid(*[np.arange(n)*2. for n in sh],indexing='ij'),-1)
DC=np.full(sh,99.,np.float32)        # distance to surface of already-routed cables
S0={'P01':1,'P24':1,'B01':1}
order=['P01','P02','P04','P03','P05','P10','P11','P12','P08','P09','P07','P20','P21','P22','P19','P13','P14','P15','P16','P23','P27','P26','P17','P18','S04','B01','U01','U02','S11','S02','S01','S03','S05','S06','S07','S08','S09','S10','S21','S22','S12','S13','S14','S15','S16','S17','S18','S19','S20','S23','P24','P25']
by={c['id']:c for c in N}; assert sorted(order)==sorted(by)
R={}
idx=lambda p:np.clip(np.round((np.array(p)-O)/2).astype(int),0,np.array(sh)-1)
def stub(T,F,r,DCl):
    c=np.mean(T[0],0); u=np.array(T[1],float)
    good=lambda L:(F[tuple(idx(c+u*L))]>=r+.4 and DCl[tuple(idx(c+u*L))]>=r)
    want=max(9.,4.5*r+3)
    for L in list(np.arange(want,34,1.))+list(np.arange(want,2.9,-1.)):
        if good(L) and all(good(x) for x in np.arange(max(5,L-5),L,1.)): return c,c+u*L,L
    for L in np.arange(3,34,1.):
        if good(L): return c,c+u*L,L
    # nothing straight: nearest free voxel ahead of terminal
    v=G+O-c; dist=np.linalg.norm(v,axis=-1); ok=(F>=r+.2)&(DCl>=r)&((v@u)>1); dist=np.where(ok,dist,1e9); q=np.unravel_index(dist.argmin(),sh)
    return c,np.array(q)*2.+O,dist.min()
for k in order:
    c=by[k]; r=OD(c)/2; F=Eb if k in S0 else Eh
    a0,a,la=stub(c['a'],F,r,DC); b0,b,lb=stub(c['b'],F,r,DC)
    free=(F>=r+.5)&(DC>=r+.6)
    cost=1.+np.where(F<r+2.5,1.2,0)+np.where(Nr<7,1.0*(7-Nr)/7,0)
    trunk=(DC<r+4.5); cost=np.where(trunk,cost*.5,cost+.15)
    if k in S0: cost=cost+np.where(Eh<=0,3.,0)
    cost=np.where(free,cost,np.where(F>0,60.,2000.))
    ia,ib=idx(a),idx(b)
    lo=np.maximum(np.minimum(ia,ib)-45,0); hi=np.minimum(np.maximum(ia,ib)+46,sh); s=tuple(slice(*x) for x in zip(lo,hi))
    m=MCP_Geometric(cost[s],fully_connected=True); m.find_costs([tuple(ia-lo)],[tuple(ib-lo)]); p=np.array(m.traceback(tuple(ib-lo)))+lo
    bad=int((~free[tuple(p.T)]).sum())
    P=np.vstack([a0,p*2.+O,b0]); R[k]=dict(P=P,r=r,la=la,lb=lb,bad=bad)
    mask=np.ones(sh,bool); q=np.vstack([np.linspace(a0,p[0]*2+O,8),p*2.+O,np.linspace(p[-1]*2+O,b0,8)]); mask[tuple(idx(q).T)]=False
    s2=tuple(slice(max(0,x-12),y+13) for x,y in zip(idx(q).min(0),idx(q).max(0)))
    DC[s2]=np.minimum(DC[s2],nd.distance_transform_edt(mask[s2])*2-r)
    L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum()
    if bad or la>20 or lb>20: print(k,'len',round(L),'stubs',round(la),round(lb),'bad voxels',bad)
np.savez('grad.npz',**{n:np.stack(np.gradient(e),-1).astype(np.float16) for n,e in(('hard',E1),('base',E1b))})
pickle.dump(R,open('route.pkl','wb')); print('sec',round(time.time()-t0))
