import pickle,time,numpy as np,os
from build123d import *
from net import *
W=pickle.load(open('wires.pkl','rb')); t=time.time(); out=[];bad=[]
def rdp(P,e):
    if len(P)<3: return P
    d=P[-1]-P[0]; L=np.linalg.norm(d)+1e-9; h=np.linalg.norm(np.cross(P-P[0],d/L),axis=1); i=h.argmax()
    return np.vstack([rdp(P[:i+1],e)[:-1],rdp(P[i:],e)]) if h[i]>e else P[[0,-1]]
col=dict(bat=(.89,.28,.24),v12=(.95,.6,.12),v6=(.54,.36,.88),v5=(.18,.66,.4),sig=(.23,.55,.92),usb=(.35,.4,.48))
for c in N:
    o=W[c['id']]; q=o['q']; idx=np.unique(np.r_[np.arange(0,len(q),9),len(q)-1]); p=q[idx]
    if np.linalg.norm(p[-1]-p[-2])<4 and len(p)>3: p=np.delete(p,-2,0)
    try:
        e=Edge.make_spline([Vector(*x) for x in p]); s=Solid.sweep(Face(Wire(Edge.make_circle(o['r'],Plane(origin=e@0,z_dir=e%0)))),Wire(e))
        if not(s.is_valid and abs(s.volume)/(np.pi*o['r']**2*e.length)>.93): raise ValueError('v')
    except Exception as x:
        bad.append(c['id']); s=Compound([Solid.make_cylinder(o['r'],np.linalg.norm(b-a),Plane(origin=Vector(*a),z_dir=Vector(*(b-a)))) for a,b in zip(p[:-1],p[1:])])
    s=Rot(-90,0,0)*s if False else s.rotate(Axis.X,-90); s.label=f"{c['id']}_{'-'.join(str(a) for a in sorted({a for _,a in c['w']}))}AWG"; s.color=Color(*col[c['grp']]); out.append(s)
for n,a,b in PLUG+[('JB_sensor_panel',(273,239,73),(327,241.6,107)),('JS_servo_panel',tuple(np.array(JSC)-(12,10,8)),tuple(np.array(JSC)+(12,10,8)))]:
    a,b=np.array(a,float),np.array(b,float); s=Pos(*((a+b)/2))*Box(*(b-a)); s=s.rotate(Axis.X,-90); s.label='REF_'+n.replace(' ','_'); s.color=Color(.2,.22,.26); out.append(s)
A=Compound(label='ARIA_R7_Wiring',children=out); export_step(A,'ARIA_R7_Wiring.step'); print('solids',len(out),'fallback',bad,'bbox',A.bounding_box(),'MB',os.path.getsize('ARIA_R7_Wiring.step')/1e6,'sec',round(time.time()-t))
