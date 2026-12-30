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
depth('Battery leads +X',(244,199,42),(247.6,215,48),0,1)
depth('Pi USB-C power -Y (12x7)',(216,183,81.5),(228,185,88.5),1,-1)
depth('Pi micro-HDMI -Y',(203,183,81.5),(212,185,88),1,-1)
depth('Pi USB-A stack1 -X',(146,186,83),(148,200,98),0,-1)
depth('Pi USB-A stack2 -X',(146,204,83),(148,218,98),0,-1)
depth('Pi GPIO up',(176,234,85),(226,238,91.2),2,1)
depth('Motor R encoder plug -> +Y',(87.5,86,19),(101.5,88.4,24.5),1,1)
depth('Motor L encoder plug -> -Y',(87.5,171.6,19),(101.5,174,24.5),1,-1)
depth('Motor R encoder plug -> down',(87.5,79,19),(101.5,88,24),2,-1)
depth('Motor R tail +Y',(88.5,86,28),(100.5,88.4,40),1,1)
depth('Brush motor tail +Y',(284,248,12),(317,250.7,45),1,1)
depth('Blower outlet cable? top +Z',(10,90,109),(90,170,111),2,1)
depth('E-stop terminals down',(41,124,123.5),(53,136,125),2,-1)
depth('Display flex/rear down',(241,117,136),(275,143,137),2,-1,ig=('REF_Display_Switch',))
depth('Splitter levers -Y (right hatch)',(308,80.8,66.5),(350,82,103),1,-1)
depth('Relay terminals +Y',(311,41,66.6),(331,48,75.6),1,1)
depth('Relay up',(308,15,90),(335,41,94.2),2,1)
depth('Disconnect up',(184,238,49),(213,282,51),2,1)
depth('Fuse up',(157,234,41),(182,253,43.2),2,1)
depth('ESP32 screw blocks up',(267,163,83),(330,241,85.4),2,1)
depth('ESP32 USB end +X',(325,195,72),(330,209,82),0,1)
depth('ESP32 USB end -X',(267,195,72),(272,209,82),0,-1)
depth('ESP32 USB end +Y',(291,238,72),(305,241,82),1,1)
depth('ESP32 USB end -Y',(291,163,72),(305,166,82),1,-1)
depth('MOSFET blocks +X',(290,12.5,69.6),(292.1,84.5,78.6),0,1)
for nm,a,b in (('Buck A',(201,34.5,27),(242,95.5,54)),('Buck B',(143.5,36.5,27),(184.5,97.5,54)),('Buck 6V',(161,2,27),(215,25,44.5))):
    depth(nm+' up',(a[0],a[1],b[2]-1),b,2,1); depth(nm+' -Y',a,(b[0],a[1]+1,b[2]),1,-1); depth(nm+' +Y',(a[0],b[1]-1,a[2]),b,1,1); depth(nm+' -X',a,(a[0]+1,b[1],b[2]),0,-1);depth(nm+' +X',(b[0]-1,a[1],a[2]),b,0,1)
# ---- routes
cov=np.zeros(SZ,bool)
for k in G:
    if k[0] in 'PLGFVWJ' and not k.startswith('L5'): cov|=G[k]
ins=np.zeros(SZ,bool)
for z in range(16,147): ins[:,:,z]=nd.binary_fill_holes(nd.binary_closing(np.pad(cov[:,:,z]|(cov[:,:,max(z-1,0)]),4),iterations=3))[4:-4,4:-4]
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
Z={k:zone(b,10) for k,b in B.items()}
rs=[1,1.5,2,2.5,3,3.5,4,5,6,8,10,12]; ok={}
for r in rs:
    lab,_=nd.label(E>=r); S={k:set(np.unique(lab[z&(lab>0)])) for k,z in Z.items()}
    for a,b,_ in R:
        if S[a]&S[b]: ok[(a,b)]=r
print('== widest round bundle that can pass (diameter mm) vs assumed bundle'); 
for a,b,w in R:
    d=2*ok.get((a,b),0); print(f"{a:14s} -> {b:14s} passes {d:4.0f} mm  need ~{w} {'' if d>=w*1.5 else '<<< TIGHT' if d>=w else '<<< NO'}")
np.save('E.npy',E.astype(np.float32)); pickle.dump((B,R),open('BR.pkl','wb'))
