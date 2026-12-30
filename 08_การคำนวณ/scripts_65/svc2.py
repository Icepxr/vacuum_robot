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
test('Bin drawer out the back',[('A2_Drawer_bin',None),('A7_Filter_cassette',None),('REF_Filter_Foam',None)],[(-x,0,0) for x in range(0,131,8)],['REF_Screws_Pins','G3_Sensor_plate_ToF_flat_x2'])
pi=[('T2_Pi_deck',None),('REF_Electronics_Left',range(33,50))]
for dx,dy in ((0,0),(9,0),(-9,0),(0,9),(0,-9)): test(f'Pi deck slide {dx},{dy} then up (left door open)',pi,[(dx*.33,dy*.33,0),(dx*.66,dy*.66,0)]+up(66,dx,dy),cov+(['N_Pi_post_x4'] if dx or dy else []))
nopi=[k for k in cov]+['T2_Pi_deck']
for i in range(33,50): A['REF_Electronics_Left'][i]=A['REF_Electronics_Left'][i].translate((0,0,500))
test('Battery up after Pi deck removed',[('REF_Battery',None)],up(90),nopi)
test('Battery tilt-free slide +Y 60 after up 34',[('REF_Battery',None)],[(0,y,34) for y in range(0,90,8)],nopi)
test('Blower up, fixed cover on',[('REF_Blower',None)],up(40,s=4),cov+['REF_Screws_Pins'])
test('Buck/power tray up via right hatch (P5 open)',[('T6_Power_tray',None),('REF_Bucks',None)],up(60,s=4),['REF_Screws_Pins','P5_Cover_right_hatch','V3_Stripe_hatch','J5_Hatch_roof_lip','J6_Hatch_side_lip'])
