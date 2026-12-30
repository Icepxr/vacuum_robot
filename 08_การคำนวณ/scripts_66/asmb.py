# builds everything, writes meshes (robot frame, folded pose) to asm.pkl and shapes to brep/
import sys,pickle,os,time,numpy as np
sys.path.insert(0,'../r5')
import covers,trays; from mech import *
t=time.time(); os.makedirs('brep',exist_ok=True)
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location
from OCP.TopAbs import TopAbs_REVERSED
from OCP.BRep import BRep_Tool
def mesh(s,tol=.06,ang=.25,name=''):
    BRepMesh_IncrementalMesh(s.wrapped,tol,False,ang,True); V=[];F=[];n=0
    for f in s.faces():
        L=TopLoc_Location(); t=BRep_Tool.Triangulation_s(f.wrapped,L)
        if t is None: print('  no mesh on face',name,'area',round(f.area,5)); continue
        T=L.Transformation(); rev=f.wrapped.Orientation()==TopAbs_REVERSED
        for i in range(1,t.NbNodes()+1): p=t.Node(i).Transformed(T); V.append((p.X(),p.Y(),p.Z()))
        for i in range(1,t.NbTriangles()+1):
            a,b,c=t.Triangle(i).Get(); F.append((a-1+n,c-1+n,b-1+n) if rev else (a-1+n,b-1+n,c-1+n))
        n+=t.NbNodes()
    return np.array(V),np.array(F)
NEW={}; NEW.update(covers.build()); NEW.update(trays.build())
O,zt=linkage(TH0); O['Y60_Frame']=frame(); c,zs,top=carrier(zt); O['Y61_Carrier']=c; y,ax=yoke(top); O['Y62_Yoke']=y; O.update(small(top,ax)); T,_=tilt(ax,zs,0); O.update(T)
O['H52_Frame']=head_sector(Pos(0,0,ax-232)*load('H52_Frame'),ax); NEW.update(O)
D=pickle.load(open('../r5/cur.pkl','rb'))
DROP=set('''J10_Door_lip J1_Roof_splice J2_Roof_splice J3_Roof_splice J4_Roof_splice J5_Hatch_roof_lip J6_Hatch_side_lip J7_Door_roof_splice J8_Door_side_splice J9_Door_lip
P1_Cover_rear_right P2_Cover_rear_left P3_Cover_front_right P4_Cover_front_left P5_Cover_right_hatch L51_Guide L52_Servo_pan L53_Riser E52_Crank_R16 N41_Camera_post_x4 N_Pi_post_x4 T2_Pi_deck T8_Enable_tray T11_Relay_tray
Y51_Carrier Y52_Collar Y53_Belt_cheek Y54_Belt_lid Y55_Wire_cheek H1_Hinge_bracket_x2 H3_Hinge_bracket_x2 REF_Screws_Pins REF_Servos_Belt K_Base_key_x12 V1_Stripe_front_right V2_Stripe_left V3_Stripe_hatch W3_Bumper W4_Bumper'''.split())
A={}   # name -> list of (V,F)
def T_(V,d): return V+np.array(d,float)
fmir=lambda V,F:(np.c_[V[:,0],260-V[:,1],V[:,2]],F[:,::-1])
INST={'C1_Rear_caster_spacer_x2':[(0,0,0),(0,110,0)],'D_Cover_post_x4':[(0,0,0),(0,130,0),(203,-52,0),(203,182,0)],'G1_Sensor_plate_HCSR04_x2':[(0,-5,0),(0,163,0)]}
SHIFT={'T10_Splitter_shoe':(-127,-74,20),'W1_Light_right':(0,-6,0),'W2_Light_left':(0,6,0)}
def refmove(k,o):
    lo,hi=o['V'].min(0),o['V'].max(0); c=(lo+hi)/2; ins=lambda x0,x1,y0,y1,z0,z1:x0<c[0]<x1 and y0<c[1]<y1 and z0<c[2]<z1
    if k=='REF_Electronics_Front':
        if ins(269,324,102,155,61,88): return (-145.5,-97,17),'REF_Main_switch_board'
        if ins(305,353,80,99,61,108): return (-127,-74,20),'REF_Splitter'
        if ins(305,341,13,49,61,95): return (-106.5,15,17),'REF_Relay_K1'
        if ins(308,332,52,71,61,70): return (-175,8.5,17),'REF_Buck_ESP'
        return (0,0,0),'REF_MOSFET_PWM'
    if k=='REF_Electronics_Left':
        if ins(145,234,182,241,80,100): return (118,-83,-13),'REF_Pi5'
        if ins(149,176,155,182,20,40): return (0,0,0),'REF_Latch'
        if ins(156,183,233,254,20,45): return (0,0,0),'REF_Fuse'
        if ins(183,214,237,283,20,52): return (0,0,0),'REF_Disconnect'
        if ins(199,241,154,182,20,40): return (0,0,0),'REF_Battery_alarm'
        if ins(53,113,189,216,60,80): return (0,0,0),'REF_Motor_drivers'
        return (0,0,0),'REF_Air_sensor'
    if k=='REF_Sensor_Boards' and ins(340,366,27,75,68,91): return (0,-5,0),k
    if k=='REF_Sensor_Boards' and ins(340,366,185,233,68,91): return (0,5,0),k
    if k=='REF_Sensor_Boards' and ins(228,248,-25,-19,70,86): return (0,4.7,0),'REF_ToF_right'
    return (0,0,0),k
for k,os_ in D.items():
    if k in DROP or k in NEW: continue
    for o in os_:
        V,F=o['V'],o['F']
        if k.startswith('REF'):
            d,n=refmove(k,o); A.setdefault(n,[]).append((T_(V,d),F))
            if n=='REF_ToF_right': A.setdefault('REF_ToF_left',[]).append(fmir(T_(V,d),F))
        elif k=='C6_Rocker_hanger_x2':
            A.setdefault(k,[]).append((V,F)); A[k].append((np.c_[450-V[:,0],V[:,1:]],F[:,::-1]))
        elif k=='M1_Motor_cradle_right_x2':
            A.setdefault(k,[]).append((V,F)); A[k].append((np.c_[V[:,0],260-V[:,1],V[:,2]],F[:,::-1]))
        else:
            for d in INST.get(k,[SHIFT.get(k,(0,0,0))]): A.setdefault(k,[]).append((T_(V,d),F))
NI={'H11_Hinge_right_x2':[(0,0,0),(80,0,0)],'H12_Hinge_left_x2':[(0,0,0),(80,0,0)],'N42_Mast_post_x4':[(0,0,0),(66,-12,0),(0,90.5,0),(66,90.5,0)]}
for k,s in NEW.items():
    export_brep(s,f'brep/{k}.brep')
    for q in s.solids():
        V,F=mesh(q,.02 if 'Gear' in k else .06,name=k)
        for d in NI.get(k,[(0,0,0)]): A.setdefault(k,[]).append((T_(V,d),F))
pickle.dump(dict(A=A,new=list(NEW),zt=zt,zs=zs,top=top,ax=ax),open('asm.pkl','wb'))
print(len(A),'items',len(NEW),'new; sec',round(time.time()-t,1))
