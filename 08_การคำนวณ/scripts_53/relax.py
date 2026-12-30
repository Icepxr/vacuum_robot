import numpy as np,pickle,time,json
from scipy.ndimage import map_coordinates as mc
from scipy.spatial import cKDTree
from net import *
t0=time.time(); R=pickle.load(open('route.pkl','rb')); z=dict(np.load('sdf.npz')); gz=dict(np.load('grad.npz')); O=np.array([-24.,-30.,0.])
S0={'P01','P24','B01'}
by={c['id']:c for c in N}
def samp(F,p): return mc(F,((p-O)-.5).T,order=1,mode='nearest')
def grad(n,p):
    i=np.clip(np.floor(p-O).astype(int),0,np.array(gz[n].shape[:3])-1); return gz[n][tuple(i.T)].astype(float)
def gradold(F,p):
    g=np.zeros_like(p)
    for i in range(3):
        e=np.zeros(3);e[i]=1.; g[:,i]=(samp(F,p+e)-samp(F,p-e))/2
    return g
def res(P,h):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; keep=np.r_[True,np.diff(s)>1e-6]; P=P[keep];s=s[keep]
    n=max(4,int(round(s[-1]/h))+1); t=np.linspace(0,s[-1],n); return np.c_[tuple(np.interp(t,s,P[:,i]) for i in range(3))]
Q={}
for k,o in R.items(): Q[k]=res(o['P'],4.)
ks=list(Q); cid=np.concatenate([[i]*len(Q[k]) for i,k in enumerate(ks)]); r=np.array([OD(by[k])/2 for k in ks]); off=np.r_[0,np.cumsum([len(Q[k]) for k in ks])]
P=np.vstack([Q[k] for k in ks]); fx=np.zeros(len(P),bool); seg=[slice(off[i],off[i+1]) for i in range(len(ks))]
for i,s in enumerate(seg):
    fx[[s.start,s.start+1,s.stop-1,s.stop-2]]=True
    if len(P[s])>12:
        if R[ks[i]]['la']>=11: fx[s.start+2]=True
        if R[ks[i]]['lb']>=11: fx[s.stop-3]=True
isb=np.array([ks[i] in S0 for i in cid]); rr=r[cid]
for it in range(1100):
    D=np.zeros_like(P)
    for s in seg:
        p=P[s]; l=np.zeros_like(p); l[1:-1]=(p[:-2]+p[2:])/2-p[1:-1]; b=np.zeros_like(p); b[1:-1]=(l[:-2]+l[2:])/2-l[1:-1]; 
        ch=np.linalg.norm(p[2:]-p[:-2],axis=1); R0=np.zeros(len(p)); R0[1:-1]=ch**2/(8*np.linalg.norm(l[1:-1],axis=1)+1e-6); tgt=4.6*max(AWG[w][1] if w else 4 for _,w in by[ks[cid[s.start]]]['w'])
        k=(.10+.85*np.clip(tgt/np.maximum(R0,1e-3)-1,0,1))*(1 if it<800 else .45); k[[0,-1]]=0; D[s]+=k[:,None]*l-.2*b
    for nm,m in(('hard',~isb),('base',isb)):
        q=P[m]; e=samp(z[nm],q); g=grad(nm,q); n=np.linalg.norm(g,axis=1,keepdims=True)+1e-6; pen=np.clip(rr[m]+.9-e,0,2.5)[:,None]; D[m]+=(.8 if it<800 else 1.1)*pen*g/n
    T=cKDTree(P); pr=T.query_pairs(8.,output_type='ndarray'); pr=pr[cid[pr[:,0]]!=cid[pr[:,1]]]
    v=P[pr[:,0]]-P[pr[:,1]]; dd=np.linalg.norm(v,axis=1)+1e-6; need=rr[pr[:,0]]+rr[pr[:,1]]+.25; w=np.clip(need-dd,0,2)[:,None]*v/dd[:,None]*.34
    np.add.at(D,pr[:,0],w); np.add.at(D,pr[:,1],-w)
    D[fx]=0; n=np.linalg.norm(D,axis=1,keepdims=True); D*=np.minimum(1,1.2/(n+1e-9)); P=P+D
    if it%50==49 and it<470 and False:
        for i,s in enumerate(seg):   # keep even spacing
            p=P[s]; a=res(p[1:-1],1.); t=np.linspace(0,len(a)-1,len(p)-2); P[s.start+1:s.stop-1]=np.c_[tuple(np.interp(t,np.arange(len(a)),a[:,j]) for j in range(3))]
out={}; pts=[];pid=[]
for i,k in enumerate(ks): q=res(P[seg[i]],1.); out[k]=dict(P=P[seg[i]],q=q,r=r[i]); pts.append(q); pid+= [i]*len(q)
pts=np.vstack(pts); pid=np.array(pid); T=cKDTree(pts); 
# ignore the last 16 mm at a terminal, where cables share a connector
endd=np.concatenate([np.minimum(np.arange(len(out[k]['q'])),len(out[k]['q'])-1-np.arange(len(out[k]['q']))) for k in ks])
pr=T.query_pairs(8.,output_type='ndarray'); pr=pr[(endd[pr[:,0]]>16)&(endd[pr[:,1]]>16)]; pr=pr[pid[pr[:,0]]!=pid[pr[:,1]]]; dd=np.linalg.norm(pts[pr[:,0]]-pts[pr[:,1]],axis=1); ov=r[pid[pr[:,0]]]+r[pid[pr[:,1]]]-dd
hit={}
for (a,b),o in zip(pr,ov):
    if o>.4:
        key=(ks[pid[a]],ks[pid[b]]); hit[key]=max(hit.get(key,0),o)
for i,k in enumerate(ks):
    q=out[k]['q']; F=z['base'] if k in S0 else z['hard']; m=slice(14,-14) if len(q)>40 else slice(len(q)//3,-len(q)//3); e=samp(F,q[m])-r[i]; out[k]['clr']=float(e.min()); out[k]['at']=q[m][e.argmin()].round().tolist()
    w=res(q,3.); 
    if len(w)>4:
        a,b,c=w[:-2],w[1:-1],w[2:]; A2=np.linalg.norm(np.cross(b-a,c-a),axis=1); Rb=np.linalg.norm(b-a,axis=1)*np.linalg.norm(c-b,axis=1)*np.linalg.norm(c-a,axis=1)/(2*A2+1e-9); n1=min(3,(len(Rb)-1)//2); out[k]['bmin']=float(Rb[n1:len(Rb)-n1].min()); out[k]['bterm']=float(Rb.min()); out[k]['need']=3*max(AWG[w_][1] if w_ else 4 for _,w_ in by[k]['w'])
    out[k]['L']=float(len(q)-1)
pickle.dump(out,open('wires.pkl','wb'))
for k in sorted(out): o=out[k]; print(k,'L',round(o['L']),'clr',round(o['clr'],1),o['at'] if o['clr']<.2 else '','R',round(o['bmin'],1),'term',round(o['bterm'],1),'need',o['need'],'' if o['bmin']>=o['need'] else '<')
print('cable overlaps >0.4mm:',{k:round(float(v),1) for k,v in sorted(hit.items(),key=lambda x:-x[1])[:14]}); print('sec',round(time.time()-t0))
