import pickle,numpy as np,trimesh
P=pickle.load(open('asm.pkl','rb'));A=P['A'];new=set(P['new'])
TPU={'B4_Floor_lip','B5_Front_curtain','E12_Sleeve_left','E12_Sleeve_right','W3_Bumper_right','W4_Bumper_left'}
PLA=lambda k:k[0] in 'SRQVWG' or k[:3] in('F1_','F2_','H51','H52','H53','H54','H55','Y62','Y63','Y56','E58')
M={'2w15':0,'3w20':0};C=np.zeros(3);rows=[];mv=0
MOVE=[k for k in A if k[0]=='Y' and k!='Y60_Frame' or k.startswith('H5') or k=='E58_Cable_pivot']; ARM=[k for k in A if k.startswith('X')]
mp={}
for k,L in A.items():
    if k.startswith('REF'): continue
    rho=1.21 if k in TPU else 1.24 if PLA(k) else 1.27; g=0
    for V,F in L:
        m=trimesh.Trimesh(V,F,process=True); v=abs(m.volume); s=m.area; f=lambda w,i:(min(v,s*w)+i*(v-min(v,s*w)))*rho/1000
        a,b=f(.9,.15),f(1.2,.20); M['2w15']+=a; M['3w20']+=b; C+=b*np.array(m.center_mass); g+=b
    mp[k]=g; rows.append((g,k,len(L)))
print({k:round(v) for k,v in M.items()})
for r in sorted(rows,reverse=True)[:14]: print(f"{r[1]:26s}x{r[2]} {r[0]:.0f} g")
print('new parts',round(sum(mp[k] for k in mp if k in new)),'g')
H=[('motor R',165,(94.5,55,34)),('motor L',165,(94.5,205,34)),('wheels',70,(94.5,130,41)),('casters F',20,(225,130,5)),('casters R',20,(50,130,7)),('blower',180,(52,129,94)),('brush motor',150,(300,228,28)),('battery',231,(193,207,46)),('Pi+cooler',80,(307,128,76)),('ESP',25,(298,200,78)),('bucks',75,(190,60,40)),('drivers',40,(83,202,70)),('air',3,(292,259,87)),('servo lift',55,(167,120,105)),('servo tilt',55,(147,125,168)),('BRIO',63,(155,130,232)),('wiring',100,(200,130,60)),('fasteners',130,(180,130,70)),('estop',20,(47,130,150)),('power shelf dev',60,(180,40,95))]
for lab,q in(('2w15',M['2w15']),('3w20',M['3w20'])):
    c=C/M['3w20']; T=q; S=c*q
    for _,g,p in H: T+=g; S=S+g*np.array(p)
    c=S/T; W=T*9.81/1000; hz=c[2]+2.65; Nd=(225-c[0])/130.5; tau=(T/1000*1.192+.05*W)*.0435/2/.0980665
    print(lab,'total',round(T),'g W',round(W,1),'CoG',c.round(1),'drive share',round(Nd,3),'tip back/fwd',round(9.81*(c[0]-94.5)/hz,1),round(9.81*(225-c[0])/hz,1),'ramp torque/wheel',round(tau,2),'SF',round(1.8/tau,2))
top=sum(mp[k] for k in MOVE)+63+55; arm=sum(mp[k] for k in ARM)+55
print('scissor top',round(top),'g  arms+servo+',round(arm),'g')
import kin
for d in(10,20,45,65):
    t=np.radians(d);h=1e-5;dH=(kin.H(t+h)-kin.H(t-h))/2/h; tau=(top+arm/2)/1000*9.81*dH/2/1000/.0980665; print(' theta',d,'tau',round(tau,2),'SF 11:',round(11/tau,1),' with friction .65:',round(11*.65/tau,1))
z1=C  # CoG rise when lifted
print(' CoG rise at full lift',round((top*124.2+arm*62)/T,1),'mm')
