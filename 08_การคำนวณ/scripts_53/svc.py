import numpy as np,pickle
from scipy import ndimage as nd
from scipy.ndimage import map_coordinates as mc
from net import *
W=pickle.load(open('wires.pkl','rb')); own=pickle.load(open('own.pkl','rb')); O=np.array([-24.,-30.,0.]); SZ=(396,320,160)
u=lambda k:np.unpackbits(own[k])[:np.prod(SZ)].reshape(SZ).astype(bool)
for nm,ks,y0,sg in(('ขวา',('R1_Door_right_rear','R2_Door_right_front','F1_Wheel_arch_right'),-20,1),('ซ้าย',('R3_Door_left_rear','R4_Door_left_front','F2_Wheel_arch_left'),280,-1)):
    g=np.zeros(SZ,bool)
    for k in ks: g|=u(k)
    E=nd.distance_transform_edt(~g).astype(np.float32); worst=(99,)
    for a in range(0,96,5):
        t=np.radians(a)*sg; c,s=np.cos(t),np.sin(t)
        for k,o in W.items():
            q=o['q'].copy(); y=q[:,1]-y0; z=q[:,2]-13; q[:,1]=y*c+z*s+y0; q[:,2]=-y*s+z*c+13
            e=mc(E,((q-O)-.5).T,order=1,mode='constant',cval=50)-o['r']; 
            if e.min()<worst[0]: worst=(round(float(e.min()),1),a,k,o['q'][e.argmin()].round().tolist())
    print('ประตู',nm,'ระยะใกล้สุดกับสาย',worst)
S=np.load('serv.npz')['S']
for k,o in W.items():
    i=np.clip(np.floor(o['q']-O).astype(int),0,np.array(SZ)-1); n=int(S[tuple(i.T)].sum())
    if n: print('อยู่ในทางถอดแบต/ถัง',k,n,'mm of',round(o['L']))
