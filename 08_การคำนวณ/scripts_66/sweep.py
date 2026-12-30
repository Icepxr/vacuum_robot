import sys,pickle,numpy as np
from chk import man,A,P
import kin
job=sys.argv[1]
def M(k): return [man(v,f)[0] for v,f in A[k]]
def tf(m,R=np.eye(3),t=(0,0,0)): return m.transform(np.c_[R,np.array(t,float)])
def ry(a,c): # rotate about Y axis through (x,z)=c ; positive = nose down (front goes -z)
    C,S=np.cos(a),np.sin(a); R=np.array([[C,0,S],[0,1,0],[-S,0,C]]); c=np.array([c[0],0,c[1]]); return R,c-R@c
def rx(a,c): # rotate about X axis through (y,z)=c
    C,S=np.cos(a),np.sin(a); R=np.array([[1,0,0],[0,C,-S],[0,S,C]]); c=np.array([0,c[0],c[1]]); return R,c-R@c
def hits(mov,stat,skip=()):
    o={}
    for a,m in mov:
        ba=m.bounding_box()
        for b,s in stat:
            if (a,b) in skip or a==b: continue
            bb=s.bounding_box()
            if all(ba[i]<bb[i+3] and bb[i]<ba[i+3] for i in range(3)):
                v=(m^s).volume()
                if v>.5: o[(a,b)]=round(o.get((a,b),0)+v,1)
    return o
HEAD=['H51_Rear','H52_Frame','H53_Bright_rim','H54_Visor','H55_Optic','REF_Camera','Y64_Hub']; YK=['Y62_Yoke','Y65_Hub_keeper','Y56_Wire_lid','E58_Cable_pivot']; CAR=['Y61_Carrier','Y63_Opening_cap','REF_Servo_tilt','Y66_Tilt_pinion']
MV=HEAD+YK+CAR; SC=[k for k in A if k.startswith('X') or k in('REF_Servo_lift','REF_Scissor_screws')]
ST=[k for k in A if k not in MV and k not in SC]
ax=P['ax']
if job=='scissor':
    from asmb_mesh import mesh; from mech import linkage
    st=[(k,m) for k in ST for m in M(k)]; mv=[(k,m) for k in MV for m in M(k)]
    for deg in map(float,sys.argv[2:]):
        O,zt=linkage(np.radians(deg)); dz=zt-P['zt']
        s=[]
        for k,sh in O.items():
            for q in sh.solids(): s.append((k,man(*mesh(q,.02 if 'Gear' in k else .06))[0]))
        m=[(k,tf(x,t=(0,0,dz))) for k,x in mv]
        print(deg,'lift',round(dz,1),'| arms-body',hits(s,st),'| arms-carrier',hits(s,m),'| arms-arms',{k:v for k,v in hits(s,s).items() if k[0]<k[1] and not all(q.startswith('REF') for q in k)},'| carrier-body',hits(m,st),flush=True)
if job=='door':
    for side,ks,sg,yc in(('R',['R1_Door_right_rear','R2_Door_right_front','V4_Stripe_door_right','F1_Wheel_arch_right'],1,-20.),('L',['R3_Door_left_rear','R4_Door_left_front','V5_Stripe_door_left','F2_Wheel_arch_left'],-1,280.)):
        d=[(k,m) for k in ks for m in M(k)]; st=[(k,m) for k in A if k not in ks for m in M(k)]
        lo=[]
        for a in(1,3,6,10,15,22,30,40,50,60,70,80,90,95):
            R,t=rx(np.radians(a*sg),(yc,13.)); dd=[(k,tf(m,R,t)) for k,m in d]; h=hits(dd,st); lo.append(min(m.bounding_box()[2] for _,m in dd))
            if h: print(side,a,h)
        print(side,'done; lowest z of door',round(min(lo),1),'floor -2.65; reach y',[round(min(m.bounding_box()[1] for _,m in dd)),round(max(m.bounding_box()[4] for _,m in dd))])
        # slide back to lift off
        R,t=rx(np.radians(90*sg),(yc,13.))
        for dx in(-4,-8,-12,-14): h=hits([(k,tf(m,R,t+np.array([dx,0,0]))) for k,m in d],st); print(side,'slide',dx,h)
if job=='tilt':
    st=[(k,m) for k in A if k not in HEAD+['Y66_Tilt_pinion'] for m in M(k)]; h=[(k,m) for k in HEAD for m in M(k)]
    from mech import tilt; from asmb_mesh import mesh
    for a in(-35,-30,-20,-10,10,20,30,35,43):
        R,t=ry(np.radians(a),(157,ax)); mm=[(k,tf(m,R,t)) for k,m in h]; T,sv=tilt(ax,P['zs'],a)
        rod=[(k,man(*mesh(T[k]))[0]) for k in('Y66_Tilt_pinion',)]
        print('tilt',a,'servo',round(sv),hits(mm,st),'rod',hits(rod,st+mm))
if job=='svc':
    out=lambda ks:[(k,m) for k in A if k not in ks for m in M(k)]
    DR=['R1_Door_right_rear','R2_Door_right_front','V4_Stripe_door_right','F1_Wheel_arch_right']; DL=['R3_Door_left_rear','R4_Door_left_front','V5_Stripe_door_left','F2_Wheel_arch_left']
    def path(name,ks,off,pts):
        st=out(ks+off); o=[(k,m) for k in ks for m in M(k)]; p0=np.zeros(3); r={}
        for p in pts:
            p=np.array(p,float); n=max(2,int(np.linalg.norm(p-p0)/4))
            for i in range(1,n+1):
                for q,v in hits([(k,tf(m,t=p0+(p-p0)*i/n)) for k,m in o],st).items(): r.setdefault(q,(v,tuple((p0+(p-p0)*i/n).round())))
            p0=p
        print(name,'CLEAR' if not r else r,flush=True)
    path('battery up 80 then left',['REF_Battery'],DL,[(0,0,56),(-22,0,56),(-22,150,56)])
    path('Pi up, back, right',['REF_Pi5'],DR,[(0,0,30),(-15,0,30),(-15,-200,30)])
    path('brush right',['E12_Brush_core','E12_Sleeve_left','E12_Sleeve_right','E12_Brush_cap','B2_Release_cheek'],DR,[(0,-250,0)])
    path('bin rear',['A2_Drawer_bin','A7_Filter_cassette'],['REF_Filter_Foam'],[(-130,0,0)])
    path('power shelf up/right',['T12_Power_shelf','REF_Main_switch_board','REF_Splitter','T10_Splitter_shoe','REF_Relay_K1','REF_Buck_ESP'],DR+[],[(0,0,16),(-9,0,16),(-9,-140,16)])
    path('ESP up/left',['REF_ESP32'],DL,[(0,0,34),(0,150,34)])
