from base import *
from scipy.interpolate import PchipInterpolator as P
Zk=[98,118,136,151]; IN=dict(f=P(Zk,[0,4.5,18,47.8]),s=P(Zk,[0,4,13.5,26]),r=P(Zk,[0,4,13.5,31])); RR=P(Zk,[40,42,50,62])
T=2.6
def inset(z,k): return float(IN[k](z)) if z>98 else 0.
def off(k,t):   # normal offset of profile (inset,z) by t -> function
    zs=np.linspace(98,151,400); i=np.array([inset(z,k) for z in zs]); di=np.gradient(i,zs); n=np.hypot(1,di)
    X=i+t/n; Zz=zs-t*di/n; return P(Zz,X) if np.all(np.diff(Zz)>0) else (lambda z:np.interp(z,Zz,X))
OF={k:off(k,T) for k in 'fsr'}
def wire(z,t):
    if t: f,s,r=[float(OF[k](z)) if z>98 else T for k in 'fsr']; R=float(RR(max(z,98)))-t
    else: f,s,r=[inset(z,k) for k in 'fsr']; R=float(RR(max(z,98)))
    x0,x1,y0,y1=-18+r,362-f,-24+s,284-s
    return Pos((x0+x1)/2,(y0+y1)/2,z)*RectangleRounded(x1-x0,y1-y0,R)
Z0=13.0
def solid(t):
    top=151 if not t else 148.4
    lo=extrude(wire(Z0,t),98-Z0)
    zs=[98,108,118,127,136,143,top]
    return lo+loft([wire(z,t) for z in zs])
def skin():
    o=solid(0); i=solid(1); return o-i-Pos(0,0,-1)*extrude(wire(Z0,1),3)
