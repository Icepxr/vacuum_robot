import pickle,numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw
from chk import man,A
O=np.array([-24.,-30.,0.]); SZ=(396,320,160)
def ras(ms):
    G=np.zeros(SZ,bool)
    for m in ms:
        b=m.bounding_box()
        for k in range(max(0,int(b[2])),min(SZ[2],int(b[5])+1)):
            im=np.zeros(SZ[:2],bool)
            for p in m.slice(k+.5).to_polygons():
                I=Image.new('1',SZ[:2]); ImageDraw.Draw(I).polygon([tuple(x) for x in np.asarray(p)-O[:2]-.5],fill=1,outline=0); im^=np.array(I).T
            G[:,:,k]|=im
    return G
SHELL=lambda k:k[:3] in('S1_','S2_','S3_','S4_','R1_','R2_','R3_','R4_')
ALL=np.zeros(SZ,bool);G={}
for k,L in A.items(): G[k]=ras([man(v,f)[0] for v,f in L]); ALL|=G[k]
from shell import solid
from asmb_mesh import mesh
ins=ras([man(*mesh(solid(1)))[0]]); ins[:,:,:16]=0
idx=lambda p:np.clip(np.round(np.array(p)-O).astype(int),0,np.array(SZ)-1)
def owner(a,b):
    s=tuple(slice(x,max(y,x+1)) for x,y in zip(idx(a),idx(b))); return [k for k,g in G.items() if g[s].any()]
def depth(name,lo,hi,ax,sg,need,lim=80):
    lo=np.array(lo,float);hi=np.array(hi,float)
    for d in range(2,lim):
        a,b=lo.copy(),hi.copy()
        if sg>0:a[ax]=hi[ax]+d-1;b[ax]=hi[ax]+d
        else:b[ax]=lo[ax]-d+1;a[ax]=lo[ax]-d
        w=owner(a,b)
        if w: print(f"{name:32s} {d-1:3d} mm (need ~{need}) {'OK' if d-1>=need else '<<<'} -> {w}"); return
    print(f"{name:32s} >{lim-1} mm OK")
depth('Battery leads +X',(244,199,42),(247.6,215,48),0,1,25)
depth('Pi USB-C power -Y',(334,99.5,69),(346,101,75.5),1,-1,30)
depth('Pi micro-HDMI -Y',(321,99.5,69),(330,101,75),1,-1,25)
depth('Pi USB-A 1 -X',(263.5,103,70),(265.5,117,85),0,-1,35)
depth('Pi USB-A 2 -X',(263.5,121,70),(265.5,135,85),0,-1,35)
depth('Pi GPIO up',(294,151,72),(344,156,78),2,1,20)
depth('Encoder R +Y',(87.5,86,19),(101.5,88.4,23.5),1,1,16)
depth('Encoder L -Y',(87.5,171.6,19),(101.5,174,23.5),1,-1,16)
depth('Brush motor tail +Y',(284,248,12),(317,250.7,45),1,1,15)
depth('E-stop terminals down',(41,124,123.5),(53,136,125),2,-1,10)
depth('Splitter levers -Y',(179,6.8,86.5),(223,8.4,102),1,-1,15)
depth('Relay terminals +Y',(204.5,56,83.6),(224.5,63,92.6),1,1,10)
depth('Relay up',(201.5,30,107),(228.5,56,111.2),2,1,15)
depth('ESP32 blocks up',(267,163,83),(330,241,85.4),2,1,15)
depth('Main switch board up',(124.5,6,101),(177.5,57,103.6),2,1,15)
for nm,a,b in (('Buck A',(201,34.5,27),(242,95.5,54)),('Buck B',(143.5,36.5,27),(184.5,97.5,54)),('Buck 6V',(161,2,27),(215,25,44.5))): depth(nm+' up',(a[0],a[1],b[2]-1),b,2,1,12)
al=ALL|nd.binary_dilation(G['REF_Wheels'],iterations=5)|nd.binary_dilation(G['E12_Sleeve_left']|G['E12_Sleeve_right'],iterations=3)
# keep the swept volume of the scissor clear of wires
al[int(105+24):int(209+24),int(88+30):int(172+30),77:148]=True
free=ins&~al; print('inside',round(ins.sum()/1e6,1),'L free',round(free.sum()/1e6,1),'L')
E=nd.distance_transform_edt(free)
B={'battery':((244,197,40),(248,217,50)),'fuse':((157,234,35),(182,253,43)),'disconnect':((184,238,24),(213,282,51)),'main_sw':((124.5,6,79),(177.5,57,103.6)),'splitter':((177,6.8,81),(223,24.4,127)),'latch':((149,156,24),(175,181,37)),'alarm':((200,154.7,24),(240,181.7,37.7)),
'relay':((199.5,28.5,79),(233.5,63,111)),'buckA':((201,34.5,27),(242,95.5,54)),'buckB':((143.5,36.5,27),(184.5,97.5,54)),'buck6':((161,2,27),(215,25,44.5)),'buckESP':((134,61.5,79),(156,78.3,86)),'Pi_usbc':((334,97,69),(346,100,75)),'Pi_usbA':((262,103,70),(264,157,85)),'Pi_gpio':((294,151,75),(344,157,79)),
'ESP32':((267,163,68),(330,241,85.4)),'DRV_L':((87,190,63),(112,215,77.6)),'DRV_R':((54,190,63),(79,215,77.6)),'motorR':((78,76,17),(111,88.4,50)),'motorL':((78,171.6,17),(111,184,50)),'mosfet':((273,6.5,65),(293,86.5,93.6)),'blower':((4.6,80,78),(99,177,111)),'brush_motor':((282,240,12),(319,251,47)),
'mast_foot':((134,104,66),(184,156,72)),'estop':((39,122,118),(55,138,123)),'display':((235,111,120),(281,149,136)),'imu':((217,119,63),(238.6,138,71)),'us_R':((347,23,69),(352,69,90)),'us_L':((347,191,69),(352,237,90)),'tof_rear':((-14,121,88),(-11,139,102)),'tof_right':((229,-12,71),(247,-9,85)),'tof_left':((229,269,71),(247,272,85)),'air':((281,250,77),(303,256,97))}
R='battery fuse 7,fuse disconnect 7,disconnect latch 7,latch main_sw 7,main_sw splitter 7,splitter relay 5,splitter buckB 4,splitter buckA 5,relay buckA 5,relay buck6 4,splitter buckESP 4,buckESP ESP32 4,buckB Pi_usbc 5,buckA DRV_L 5,buckA DRV_R 5,buckA blower 5,buck6 mast_foot 5,buck6 mosfet 4,mosfet blower 4,mosfet brush_motor 4,DRV_L motorL 4,DRV_R motorR 4,ESP32 motorL 5,ESP32 motorR 5,ESP32 DRV_R 5,ESP32 mosfet 4,ESP32 us_R 5,ESP32 us_L 5,ESP32 tof_rear 4,ESP32 tof_right 4,ESP32 tof_left 4,ESP32 imu 4,ESP32 estop 3,estop relay 3,Pi_usbA ESP32 5,Pi_gpio display 7,Pi_gpio air 4,Pi_usbA mast_foot 5,battery alarm 3'
def zone(b,r):
    m=np.zeros(SZ,bool); lo=np.maximum((np.array(b[0])-O-r).astype(int),0);hi=(np.array(b[1])-O+r).astype(int)+1; m[lo[0]:hi[0],lo[1]:hi[1],lo[2]:hi[2]]=True; return m
Z={k:zone(b,10) for k,b in B.items()}; R=[x.split() for x in R.split(',')]; ok={}
for r in(1.5,2.5,3.5,4,5,6,8):
    lab,_=nd.label(E>=r); S={k:set(np.unique(lab[z]))-{0} for k,z in Z.items()}
    for a,b,_ in R:
        if S[a]&S[b]: ok[a,b]=r
from skimage.graph import route_through_array as rt
cost=np.where(E>=2.5,1.0,np.where(ins,40.,1000.))[::2,::2,::2]
for a,b,w in R:
    d=2*ok.get((a,b),0); w=int(w)
    p=lambda k:tuple(((np.array(B[k][0])+B[k][1])/2-O).astype(int)//2)
    path,_=rt(cost,p(a),p(b),fully_connected=True,geometric=True); q=np.array(path)*2.; L=np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
    print(f"{a:11s}->{b:12s} passes Ø{d:.0f} need {w} {'OK' if d>=1.5*w else '<<<'}  length ~{L:.0f} mm")
