import pickle,json,base64,numpy as np,trimesh
P=pickle.load(open('asm.pkl','rb'));A=P['A']
Z=[('shell','ฝาครอบกลาง','#8f93ad'),('doorR','ประตูขวา','#5b8def'),('doorL','ประตูซ้าย','#5b8def'),('bat','แบตและฟิวส์','#e2483d'),('pow','จ่ายไฟ','#f39a1f'),('ctl','ควบคุม','#2fa866'),('drv','ขับล้อ','#8a5be0'),('suc','ดูดและแปรง','#4fb3b0'),('lift','เสายก scissor','#f0c83c'),('head','หัวกล้อง','#c9ced8'),('sen','เซนเซอร์','#ff6fae'),('base','ฐานและล้อ','#6d7280')]
def zone(k):
    if k in('F1_Wheel_arch_right','V4_Stripe_door_right') or k[:3] in('R1_','R2_'): return 'doorR'
    if k in('F2_Wheel_arch_left','V5_Stripe_door_left') or k[:3] in('R3_','R4_'): return 'doorL'
    if k[:2] in('S1','S2','S3','S4') or k[0] in 'VWQ' or k in('REF_Display_Switch','REF_Emergency_Stop'): return 'shell'
    if k in('REF_Battery','REF_Fuse','REF_Disconnect','REF_Latch','REF_Battery_alarm','T1_Battery_tray'): return 'bat'
    if k in('REF_Bucks','REF_Relay_K1','REF_Splitter','REF_Main_switch_board','REF_Buck_ESP','T12_Power_shelf','T6_Power_tray','T10_Splitter_shoe'): return 'pow'
    if k in('REF_Pi5','REF_ESP32','REF_MOSFET_PWM','T13_Pi_tray','T3_ESP_tray','T4_PWM_tray'): return 'ctl'
    if k in('REF_Motor_drivers','T5_DRV_tray'): return 'drv'
    if k[0] in 'AB' or k.startswith('E12') or k in('REF_Blower','REF_Filter_Foam'): return 'suc'
    if k[0]=='G' or k.startswith('T7') or k.startswith('T9') or k in('REF_Sensor_Boards','REF_ToF_right','REF_ToF_left','REF_Air_sensor'): return 'sen'
    if k[0]=='X' or k in('Y60_Frame','REF_Servo_lift','REF_Scissor_screws','N42_Mast_post_x4'): return 'lift'
    if k[0]=='Y' or k.startswith('H5') or k in('REF_Camera','E58_Cable_pivot','REF_Servo_tilt'): return 'head'
    return 'base'
HEAD=('H51_Rear','H52_Frame','H53_Bright_rim','H54_Visor','H55_Optic','REF_Camera','Y64_Hub')
def motion(k):
    if k in HEAD: return 'tilt'
    if k=='Y66_Tilt_pinion': return 'pin'
    if (k[0]=='Y' and k!='Y60_Frame') or k in('E58_Cable_pivot','REF_Servo_tilt'): return 'up'
    if k in('X1_Arm_servo','X2_Arm_inner','REF_Servo_lift'): return 'a1'
    if k in('X3_Arm_horn','X4_Arm_outer'): return 'a2'
    if k=='X10_Centre_spacer': return 'mid'
    for a,b in(('X5_Gear_arm_a_bot','gbr'),('X6_Gear_arm_b_bot','gbl'),('X5_Gear_arm_a_top','gtr'),('X6_Gear_arm_b_top','gtl')):
        if k.startswith(a): return b
    return {'X8_Spacer_r_0':'pll','X8_Spacer_l_0':'pll','X7_Tube_34_a':'pll','X8_Spacer_r_1':'pur','X8_Spacer_l_1':'pur','X7_Tube_34_b':'pur','X9_Tube_57_a':'plr','X9_Tube_57_b':'pul'}.get(k,'')
# split the screw reference by pin
import re
out=[];buf=[];off=0
def simp(V,F,n):
    m=trimesh.Trimesh(V,F,process=True)
    return m
import fast_simplification as fs
for k,L in A.items():
    parts=L
    if k=='REF_Scissor_screws':
        import kin; t=np.radians(10);hx=46.5*np.cos(t);p=float(kin.phi(t));zb=P['zt']-float(kin.H(t));zl=zb+36.51*np.sin(p);zu=P['zt']-36.51*np.sin(p)
        ref={'pll':(157-hx,zl),'pur':(157+hx,zu),'plr':(157+hx,zl),'pul':(157-hx,zu),'mid':(157,(zb+P['zt'])/2),'':(147,zb),'_':(167,zb),'up':(147,P['zt']),'up_':(167,P['zt'])}
        g={}
        for V,F in L: c=(V.min(0)+V.max(0))/2; q=min(ref,key=lambda r:np.hypot(ref[r][0]-c[0],ref[r][1]-c[2])); g.setdefault(q.rstrip('_'),[]).append((V,F))
        items=[(m,l) for m,l in g.items()]
    else: items=[(motion(k),L)]
    for mo,L in items:
        Vs=[];Fs=[];n=0
        for V,F in L: Vs.append(V);Fs.append(F+n);n+=len(V)
        m=trimesh.Trimesh(np.vstack(Vs),np.vstack(Fs),process=True); v,f=m.vertices,m.faces
        lim=2600 if k.startswith('REF') else 6000
        if len(f)>lim: v,f=fs.simplify(np.asarray(v,np.float32),np.asarray(f,np.int32),target_reduction=1-lim/len(f),agg=4)
        lo,hi=v.min(0),v.max(0); s=(hi-lo).max()/65535; q=np.round((v-lo)/s).astype('<u2'); idx=np.asarray(f,'<u2') if len(v)<65536 else None; assert idx is not None
        name=re.sub(r'_x\d$','',k).replace('_',' ').replace('REF ','')
        out.append(dict(n=name,z=zone(k),m=mo,o=[round(float(x),3) for x in lo],s=float(s),v=len(q),f=len(idx),a=off,r=int(k.startswith('REF')),w=int(k in P['new']))); b=q.tobytes()+idx.tobytes(); b+=b'\0'*(-len(b)%4); buf.append(b); off+=len(b)
raw=b''.join(buf); print(len(out),'parts',round(len(raw)/1e6,2),'MB', sum(o['f'] for o in out),'tris')
open('mesh.b64','w').write(base64.b64encode(raw).decode()); json.dump(dict(parts=out,zones=Z),open('mesh.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
