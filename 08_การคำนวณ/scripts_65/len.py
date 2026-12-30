import pickle,numpy as np
from scipy import ndimage as nd
from vox import SZ,O
P=pickle.load(open('vox.pkl','rb')); n=int(np.prod(SZ)); G={k:np.unpackbits(v)[:n].reshape(SZ).astype(bool) for k,v in P.items()}
ALL=np.zeros(SZ,bool)
for k,g in G.items(): ALL|=g
idx=lambda p:tuple(np.clip(np.round(np.array(p)-O).astype(int),0,np.array(SZ)-1))
def owner(b):
    lo,hi=idx(b[0]),idx(b[1]); s=tuple(slice(a,max(c,a+1)) for a,c in zip(lo,hi)); return [k for k,g in G.items() if g[s].any()]
print('== free depth in front of connectors (plug box section -> first obstacle)')
def depth(name,lo,hi,ax,sg,lim=90,ig=()):
    lo=np.array(lo,float);hi=np.array(hi,float)
    for d in range(1,lim):
        a,b=lo.copy(),hi.copy()
        if sg>0:a[ax]=hi[ax]+d-1;b[ax]=hi[ax]+d
        else:b[ax]=lo[ax]-d+1;a[ax]=lo[ax]-d
        if (a<O).any() or (b>O+SZ).any(): print(f"{name:42s} >{d-1} mm (edge)"); return
        w=[k for k in owner((a,b)) if k not in ig]
        if w and d>1: print(f"{name:42s} {d-1:3d} mm -> {w}"); return
    print(f"{name:42s} >{lim} mm")
# ---- routes
cov=np.zeros(SZ,bool)
for k in G:
    if k[0] in 'PLGFVWJ' and not k.startswith('L5'): cov|=G[k]
from scipy.spatial import ConvexHull
from PIL import Image,ImageDraw
ins=np.zeros(SZ,bool); shell=np.zeros(SZ,bool)
for k in G:
    if k.startswith(('P1','P2','P3','P4','P5')): shell|=G[k]
for z in range(16,147):
    p=np.argwhere(shell[:,:,z]); h=p[ConvexHull(p).vertices]; I=Image.new('1',SZ[:2]); ImageDraw.Draw(I).polygon([tuple(map(int,x)) for x in h],fill=1); ins[:,:,z]=np.array(I).T
# keep 5 mm away from wheels, 3 mm from brush
ALL|=nd.binary_dilation(G['REF_Wheels'],iterations=5)|nd.binary_dilation(G['E12_Sleeve_left']|G['E12_Sleeve_right'],iterations=3)
free=ins&~ALL; print('inside litres',ins.sum()/1e6,'free litres',free.sum()/1e6)
E=nd.distance_transform_edt(free)
B={'battery':((244,197,40),(248,217,50)),'fuse':((157,234,35),(182,253,43)),'disconnect':((184,238,24),(213,282,51)),'main_sw+latch':((270,103,62),(323,154,87)),'splitter':((306,80.8,61.5),(352,98.4,107.5)),
'latch_low':((149,156,24),(175,181,37)),'alarm':((200,154.7,24),(240,181.7,37.7)),'relay':((306,13.5,62),(340,48,94)),'buckA':((201,34.5,27),(242,95.5,54)),'buckB':((143.5,36.5,27),(184.5,97.5,54)),'buck6':((161,2,27),(215,25,44.5)),'buckESP':((309,53,62.8),(331,69.8,68.4)),
'Pi_usbc':((216,182,82),(228,184,87)),'Pi_usbA':((145,186,83),(147,240,98)),'Pi_gpio':((176,234,88),(226,238,92)),'ESP32':((267,163,68),(330,241,85.4)),'DRV_L':((87,190,63),(112,215,77.6)),'DRV_R':((54,190,63),(79,215,77.6)),
'motorR':((78,76,17),(111,88.4,50)),'motorL':((78,171.6,17),(111,184,50)),'mosfet':((273,6.5,65),(293,86.5,93.6)),'blower':((4.6,80,78),(99,177,111)),'brush_motor':((282,240,12),(319,251,47)),'servo_lift':((124.6,88,98),(179,128,118)),'estop':((39,122,123.5),(55,138,130)),
'display':((235,111,136),(281,149,148)),'imu':((217,119,63),(238.6,138,71)),'us_R':((347,28,69),(352,74,90)),'us_L':((347,186,69),(352,232,90)),'tof_rear':((-14,121,88),(-11,139,102)),'tof_right':((229,-20,71),(247,-18,85)),'air':((281,256,77),(303,262,97)),'neck_bottom':((116,84,80),(198,146,100))}
R=[('battery','fuse',7),('fuse','disconnect',7),('disconnect','main_sw+latch',7),('main_sw+latch','splitter',7),('splitter','relay',5),('splitter','buckB',4),('splitter','buckA',5),('relay','buckA',5),('relay','buck6',4),('splitter','buckESP',4),('buckESP','ESP32',4),
('buckB','Pi_usbc',5),('buckA','DRV_L',5),('buckA','DRV_R',5),('buckA','blower',5),('buck6','servo_lift',5),('buck6','mosfet',4),('mosfet','blower',4),('mosfet','brush_motor',4),('DRV_L','motorL',4),('DRV_R','motorR',4),('ESP32','motorL',5),('ESP32','motorR',5),('ESP32','DRV_R',5),('ESP32','mosfet',4),
('ESP32','us_R',5),('ESP32','us_L',5),('ESP32','tof_rear',4),('ESP32','tof_right',4),('ESP32','imu',4),('ESP32','estop',3),('estop','relay',3),('Pi_usbA','ESP32',5),('Pi_gpio','display',7),('Pi_gpio','air',4),('Pi_usbA','neck_bottom',5)]
gr=np.indices(SZ,dtype=np.int16)
def zone(b,r):
    lo=np.array(b[0])-O-r; hi=np.array(b[1])-O+r; m=np.zeros(SZ,bool); s=tuple(slice(max(0,int(a)),int(c)+1) for a,c in zip(lo,hi)); m[s]=True; return m

from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
q=3; e=E[1::q,1::q,1::q]; F=e>=4; ids=-np.ones(F.shape,int); ids[F]=np.arange(F.sum()); r=[];c=[];w=[]
for d in [(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,-1,0),(1,0,1),(1,0,-1),(0,1,1),(0,1,-1)]:
    a=ids[tuple(slice(max(0,-x),s-max(0,x)) for x,s in zip(d,F.shape))]; b=ids[tuple(slice(max(0,x),s-max(0,-x)) for x,s in zip(d,F.shape))]
    m=(a>=0)&(b>=0); r.append(a[m]);c.append(b[m]);w.append(np.full(m.sum(),q*np.linalg.norm(d)))
r,c,w=map(np.concatenate,(r,c,w)); g=coo_matrix((w,(r,c)),shape=(F.sum(),)*2).tocsr(); g=g+g.T
def zz(b):
    lo=((np.array(b[0])-O-12)/q).astype(int).clip(0); hi=((np.array(b[1])-O+12)/q).astype(int)+1; x=ids[tuple(slice(a,b) for a,b in zip(lo,hi))]; return x[x>=0]
src=sorted(set(a for a,_,_ in R)); print('== shortest clear path (8 mm bundle), + 40 mm for both ends')
for s0 in src:
    dist=dijkstra(g,indices=zz(B[s0]),min_only=True)
    for a,b,_ in R:
        if a==s0: print(f"{a:14s} -> {b:14s} {dist[zz(B[b])].min()+24+40:5.0f} mm")
