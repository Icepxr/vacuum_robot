import pickle,os,glob,sys
from base import *
OUT=r"E:\ARIA_V2_CAD\ARIA_R5\ARIA_R6_CAD"; os.makedirs(OUT+r"\step",exist_ok=True); os.makedirs(OUT+r"\stl",exist_ok=True)
import asmb   # rebuilds and exposes NEW, A, INST, SHIFT, NI, D, DROP
NEW=asmb.NEW; toR5=Rot(-90,0,0)
FILES={}
def add(name,shape): FILES[name]=shape
QTY={'X4_Arm_outer':('X4_Arm_plain_x2',['X2_Arm_inner','X4_Arm_outer']),'X5_Gear_arm_a_bot_r':('X5_Gear_arm_a_x4',None),'X6_Gear_arm_b_bot_r':('X6_Gear_arm_b_x4',None),'X8_Spacer_r_0':('X8_Spacer_12mm_x4',None),'X7_Tube_34_a':('X7_Tube_34mm_x2',None),'X9_Tube_57_a':('X9_Tube_57mm_x2',None),'X10_Centre_spacer':('X10_Spacer_6mm_x1',None)}
SKIP=('X2_Arm_inner','X5_Gear','X6_Gear','X8_Spacer','X7_Tube','X9_Tube')
for k,s in NEW.items():
    if k in QTY: add(QTY[k][0],s)
    elif k.startswith('REF') or k.startswith(SKIP): continue
    else: add(k,s)
for n,s in FILES.items():
    export_step(toR5*s,os.path.join(OUT,'step',n+'.step')); export_stl(toR5*s if False else s,os.path.join(OUT,'stl',n+'.stl'),tolerance=.02,angular_tolerance=.15)
for n in('REF_Servo_lift','REF_Servo_tilt','REF_Scissor_screws'): export_step(toR5*NEW[n],os.path.join(OUT,'step',n+'.step'))
# whole robot, folded pose
kids=[]
def put(s,label,d=(0,0,0),m=False):
    q=Pos(*d)*s; q=mir(q) if m else q; q=toR5*q; q.label=label; kids.append(q)
for k,s in NEW.items():
    for i,d in enumerate(asmb.NI.get(k,[(0,0,0)])): put(s,f'{k}_{i+1}' if i else k,d)
for k in asmb.D:
    if k in asmb.DROP or k in NEW or k.startswith('REF_E') or k=='REF_Sensor_Boards': continue
    s=load(k)
    if k=='M1_Motor_cradle_right_x2': put(s,k); put(s,'M1_left',m=True); continue
    if k=='C6_Rocker_hanger_x2': put(s,k); q=Pos(450,0,0)*mirror(s,Plane.YZ); put(q,'C6_front'); continue
    for i,d in enumerate(asmb.INST.get(k,[asmb.SHIFT.get(k,(0,0,0))])): put(s,f'{k}_{i+1}' if i else k,d)
for k in('REF_Electronics_Front','REF_Electronics_Left','REF_Sensor_Boards','REF_ESP32','REF_Emergency_Stop'):
    for q in load(k).solids():
        bb=q.bounding_box(); o=dict(V=np.array([tuple(bb.min),tuple(bb.max)])); d,n=asmb.refmove(k,o); put(q,n,d)
        if n=='REF_ToF_right': put(Pos(*d)*q,'REF_ToF_left',m=True)
export_step(Compound(children=kids),os.path.join(OUT,'ARIA_R6_Assembly.step'))
KEEP=[k for k in asmb.D if not k.startswith('REF') and k not in asmb.DROP and k not in NEW]
pickle.dump(dict(files=list(FILES),keep=KEEP,drop=sorted(k for k in asmb.DROP if not k.startswith('REF')),changed=[k for k in NEW if k in asmb.D]),open('lists.pkl','wb'))
print(len(FILES),'new files; keep',len(KEEP),'changed',[k for k in NEW if k in asmb.D])
