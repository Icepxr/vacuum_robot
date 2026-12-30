import pickle,numpy as np,trimesh,manifold3d as mf
D=pickle.load(open('solids.pkl','rb'))
print('screws near roof/base/pi')
for i,o in enumerate(D['REF_Screws_Pins']):
    lo,hi=o['V'].min(0),o['V'].max(0);c=(lo+hi)/2
    if hi[2]>145 or hi[2]<40 or 70<hi[2]<86: print(i,c.round(1),(hi-lo).round(1),end=' ; ')
print()
qty=lambda k:int(k.rsplit('_x',1)[1]) if '_x' in k and k.rsplit('_x',1)[1].isdigit() else 1
PLA=set('E58 F1 F2 G1 G2 G3 G4 G5 H51 H52 H53 H54 H55 J10 J1 J2 J3 J4 J5 J6 J7 J8 J9 P1 P2 P3 P4 P5 Q1 Q2 Q3 Q4 Q5 V1 V2 V3 W1 W2 Y51 Y52 Y53 Y54 Y55 Y56'.split())
TPU={'B4','B5','E12_Sleeve_left','E12_Sleeve_right','W3','W4'}
def dens(k):
    a=k.split('_')[0]
    return 1.21 if (a in TPU or k in TPU) else 1.24 if a in PLA else 1.27
tot={};rows=[];P=[]
rep={'M1_Motor_cradle_right_x2':[(95,215.7)],'C1_Rear_caster_spacer_x2':[(50,185)],'C6_Rocker_hanger_x2':[(246,130)],'D_Cover_post_x4':None}
for k,os in D.items():
    if k.startswith('REF'): continue
    o=os[0]; m=trimesh.Trimesh(o['V'],o['F'],process=True); V=o['vol']; S=m.area; n=qty(k)
    r=[]
    for w,inf in ((0.9,.15),(1.2,.20),(9,1)):   # wall thickness mm, infill
        sh=min(V,S*w); r.append((sh+inf*(V-sh))*dens(k)/1000*n)
    rows.append((r[1],k,n,V*n/1000,r)); P.append((r[1],np.array(o['com']) if n==1 else None,k))
R=np.array([r[4] for r in rows]).sum(0); print('printed mass g: 2wall/15%%=%.0f  3wall/20%%=%.0f  solid=%.0f'%tuple(R))
for r in sorted(rows,reverse=True)[:14]: print(f"{r[1]:28s} x{r[2]} {r[3]:6.1f}cm3 {r[0]:6.0f} g")
cov=sum(r[0] for r in rows if r[1].startswith('P') and r[1][1].isdigit()); print('covers P1-P5',round(cov))
# hardware (g): project file 25.8 values, position from CAD
H=[('motor R',165,(94.5,55,34)),('motor L',165,(94.5,205,34)),('wheels',70,(94.5,130,41)),('casters F',20,(225,130,5)),('casters R',20,(50,130,7)),('blower',180,(52,129,94)),('brush motor',150,(300,228,28)),
('battery',231,(193,207,46)),('Pi+cooler',80,(190,211,88)),('ESP+screen',25,(290,195,80)),('bucks/DRV',115,(180,90,40)),('air',3,(292,259,87)),('servo lift',55,(152,108,108)),('servo tilt',55,(147,76,190)),('BRIO',63,(155,130,232)),
('wiring',100,(200,130,50)),('fasteners',120,(180,130,70)),('estop',20,(47,130,150)),('relay+splitter',60,(325,60,80))]
for name,j in (('light',0),('mid',1),('solid',2)):
    M=0;C=np.zeros(3)
    for r,k in zip(rows,P):
        g=r[4][j]; c=k[1]
        if c is None:
            c=np.array(D[r[1]][0]['com'])
            c={'D':np.array([170,130,86.]),'N41':np.array([159,113,86.]),'N':np.array([190,212,48.]),'M1':np.array([95,130,28.]),'C1':np.array([50,130,17.]),'C6':np.array([225,130,12.]),'K':np.array([133,130,21.]),'G1':np.array([355,130,78.]),'G3':np.array([110,55,90.]),'G5':np.array([110,55,95.]),'H1':np.array([190,260,20.]),'H3':np.array([190,0,20.])}[r[1].split('_')[0]]
        M+=g;C+=g*c
    for _,g,c in H: M+=g;C+=g*np.array(c)
    C/=M; hz=C[2]+2.65; W=M*9.81/1000
    Nd=(225-C[0])/(225-94.5); print(f"{name}: total {M:.0f} g  CoG {C.round(1)}  W={W:.1f} N  drive share {Nd*100:.0f}%  a_tip_back={9.81*(C[0]-94.5)/hz:.1f} a_tip_fwd={9.81*(225-C[0])/hz:.1f} side(half track 130)={9.81*130/hz:.1f}")
print('hardware',sum(h[1] for h in H))
