import pickle,numpy as np,manifold3d as mf
from vox import solids,man,D
fl=-2.65
print('== lowest points above floor'); 
for k in D:
    if k.startswith('REF_Wheels'): continue
    z=min(o['V'][:,2].min() for o in D[k])-fl
    if z<14: print(f"  {k:28s} {z:.2f} mm")
print('== hood section through duct centre y=130: B1 wall distance from brush axis (300.4,21.5), brush r')
def sec(k,y):
    P=[]
    for m in solids(k):
        r=m.rotate((90,0,0))   # y -> z
        for q in r.slice(y).to_polygons(): P.append(np.asarray(q))
    return P
r=man(D['B1_Suction_hood'][0]).rotate((90,0,0)); b=r.bounding_box()
import shapely.geometry as sg, shapely.ops as so
def poly(k,y):
    out=None
    for m in solids(k):
        rr=m.rotate((90,0,0)); 
        # rotate +90 about x: (x,y,z)->(x,-z,y)
        for q in rr.slice(y).to_polygons():
            p=sg.Polygon(np.c_[np.asarray(q)[:,0],-np.asarray(q)[:,1]]); p=p if p.is_valid else p.buffer(0); out=p if out is None else out.symmetric_difference(p)
    return out
for y in (30,102,130,170):
    U=[poly(k,y) for k in ('B1_Suction_hood','B4_Floor_lip','A1_Tunnel','L3_Base_front_right','B5_Front_curtain')]; Uu=so.unary_union([u for u in U if u is not None]); c=sg.Point(300.4,21.5)
    s=[]
    for a in range(180,361,15):
        l=sg.LineString([(300.4,21.5),(300.4+120*np.cos(np.radians(a-180+90)) ,21.5+120*np.sin(np.radians(a-180+90)))])  # 90=up,180=rear,270=down
        i=l.intersection(Uu); s.append((a-90, round(c.distance(i),1) if not i.is_empty else None))
    print(' y',y,'angle(90 up,180 rear,270 down): wall radius',s)
for k in ('E12_Sleeve_left','E12_Sleeve_right'):
    v=D[k][0]['V']; print(' ',k,'max radius',np.hypot(v[:,0]-300.4,v[:,2]-21.5).max().round(2))
print('== tunnel open area along X');
A1=man(D['A1_Tunnel'][0])
for x in (90,120,150,180,210,240,252):
    rr=A1.rotate((0,90,0)) # (x,y,z)->(z,y,-x)
    pl=rr.slice(-x).to_polygons(); ar=[abs(sg.Polygon(p).area) for p in pl]; p0=None
    for p in pl:
        P=sg.Polygon(p); p0=P if p0 is None else p0.symmetric_difference(P)
    print('  x',x,'loops area mm2',[round(a) for a in sorted(ar,reverse=True)][:5],'bounds z,y',np.round(p0.bounds,1) if p0 else '')
lens=[o for o in D['REF_Camera']]; c=np.vstack([o['V'] for o in lens]); print('camera head z',c[:,2].min()-fl,c[:,2].max()-fl,'axis z',232-fl,'+28 =',232-fl+28)
allz=max(o['V'][:,2].max() for k in D for o in D[k]); print('top',allz-fl)
a=[(min(o['V'][:,i].min() for o in D[k]),max(o['V'][:,i].max() for o in D[k]),k) for i in (0,1) for k in D]; n=len(D)
print('X',min(a[:n])[::2],max(a[:n],key=lambda t:t[1])[1:],'Y',min(a[n:])[::2],max(a[n:],key=lambda t:t[1])[1:])
