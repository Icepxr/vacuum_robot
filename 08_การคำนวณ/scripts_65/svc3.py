import pickle,numpy as np
from vox import solids,man,D
A={k:solids(k) for k in D}
def bb(m): b=np.array(m.bounding_box()); return b[:3],b[3:]
def test(name,mv,path,ex,partial={}):
    M=[]; 
    for k,I in mv: M+= [A[k][i] for i in (I if I is not None else range(len(A[k])))]
    Obs=[(k,i,m,*bb(m)) for k in A for i,m in enumerate(A[k]) if k not in ex and not any(k==a and (I is None or i in I) for a,I in mv)]
    hit={}
    base={}
    for d in path:
        for m in M:
            q=m.translate(d); lo,hi=bb(q)
            for k,i,o,a,b in Obs:
                if (lo<b).all() and (a<hi).all():
                    v=(q^o).volume()
                    if v>3: hit.setdefault((k,i),[]).append((d,round(v)))
    print(name,'-> OK' if not hit else ''); 
    for k,h in sorted(hit.items(),key=lambda x:x[1][0][0]): print('   ',k,'first',h[0],'max',max(x[1] for x in h),'mm3 n',len(h))
cov=['P2_Cover_rear_left','P4_Cover_front_left','V2_Stripe_left','F2_Wheel_arch_left','W2_Light_left','W4_Bumper','J7_Door_roof_splice','J8_Door_side_splice','J9_Door_lip','J10_Door_lip','G1_Sensor_plate_HCSR04_x2','REF_Sensor_Boards','REF_Screws_Pins']
up=lambda m,dx=0,dy=0,s=6:[(dx,dy,z) for z in range(0,m,s)]
pi=[('T2_Pi_deck',None),('REF_Electronics_Left',range(33,50))]
for sx in ():
    test(f'Pi deck: up 14, X {sx}, out left',pi,[(0,0,7),(0,0,14)]+[(x,0,14) for x in np.linspace(0,sx,5)]+[(sx,y,14) for y in range(0,130,8)],cov)
for i in range(33,50): A['REF_Electronics_Left'][i]=A['REF_Electronics_Left'][i].translate((0,0,500))
ex=cov+['T2_Pi_deck']
for h in (56,): 
  for sx in (-22,-28): test(f'Battery: up {h}, X {sx}, out left',[('REF_Battery',None)],[(0,0,z) for z in range(0,h+1,8)]+[(0,0,h)]+[(x,0,h) for x in np.linspace(0,sx,5)]+[(sx,y,h) for y in range(0,110,8)],ex)
