import sys,os,pickle,numpy as np,time,json
sys.path.insert(0,'../r6'); os.chdir('../r6')
from chk import man,A
from shell import solid
from asmb_mesh import mesh
os.chdir('../r7')
from scipy import ndimage as nd
from PIL import Image,ImageDraw
t=time.time(); O=np.array([-24.,-30.,0.]); SZ=(396,320,160)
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
R7=json.load(open('r7_parts.json',encoding='utf-8'))
DROP=lambda k:k[:2] in('X1','X2','X3','X4','X5','X6','X7','X8','X9') or k in('REF_Servo_lift','REF_Scissor_screws','Y60_Frame','Y61_Carrier')
G={k:ras([man(v,f)[0] for v,f in L]) for k,L in A.items() if not DROP(k)}
def box(a,b):
    m=np.zeros(SZ,bool); i=np.clip(np.floor(np.array(a)-O).astype(int),0,SZ); j=np.clip(np.ceil(np.array(b)-O).astype(int),0,SZ); m[i[0]:j[0],i[1]:j[1],i[2]:j[2]]=True; return m
LIFT=box((102.3,79.5,73),(213,187,151))
for x,y in((120.8,51.8),(186.8,51.8),(120.8,142.3),(186.8,154.3)): LIFT|=box((x-3,y-3,73),(x+13.4,y+13.4,98.6))
SERV=box((-24,91,13),(84,169,76))|box((117,187,30),(248,284,118))   # bin and battery removal volumes
os.chdir('../r6'); ins=ras([man(*mesh(solid(1)))[0]]); os.chdir('../r7')
OCC=np.zeros(SZ,bool)
for g in G.values(): OCC|=g
np.savez_compressed('vox.npz',OCC=OCC,LIFT=LIFT,SERV=SERV,ins=ins,wheels=G['REF_Wheels'],brush=G['E12_Sleeve_left']|G['E12_Sleeve_right'],
  doors=G['R1_Door_right_rear']|G['R2_Door_right_front']|G['R3_Door_left_rear']|G['R4_Door_left_front'])
pickle.dump({k:np.packbits(g) for k,g in G.items()},open('own.pkl','wb'))
print('sec',time.time()-t)
al=OCC|LIFT|SERV|~ins|nd.binary_dilation(G['REF_Wheels'],iterations=5); al[:,:,:18]=True
S=np.cumsum(np.cumsum(np.cumsum(np.pad(al.astype(np.int32),((1,0),)*3),0),1),2)
def find(sz,near,n=6):
    a,b,c=sz; q=S[a:,b:,c:]-S[:-a,b:,c:]-S[a:,:-b,c:]-S[a:,b:,:-c]+S[:-a,:-b,c:]+S[:-a,b:,:-c]+S[a:,:-b,:-c]-S[:-a,:-b,:-c]
    p=np.argwhere(q==0)
    if not len(p): return []
    cen=p+np.array(sz)/2+O; d=np.linalg.norm(cen-near,axis=1); o=np.argsort(d); out=[]
    for i in o:
        if all(np.linalg.norm(cen[i]-x)>14 for x in out): out.append(cen[i])
        if len(out)>=n: break
    return [list(np.round(x,0)) for x in out]
for nm,s,near in(('JB 54x34x18',(54,34,18),(300,190,95)),('JB 34x54x18',(34,54,18),(300,190,95)),('JB 54x18x34 up',(54,18,34),(300,245,90)),('JB 18x54x34 up',(18,54,34),(255,200,80)),('JB 44x26x16',(44,26,16),(300,190,90)),('JB 26x44x16',(26,44,16),(255,190,70)),('JS 34x20x16',(34,20,16),(200,60,60)),('JS 20x34x16',(20,34,16),(200,60,60)),('JS 20x16x34',(20,16,34),(200,60,60))): print(nm,find(s,np.array(near,float)))
