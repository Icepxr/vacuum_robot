import pickle,numpy as np,trimesh,manifold3d as mf,time
from PIL import Image,ImageDraw
from scipy import ndimage as nd
D=pickle.load(open('solids.pkl','rb')); O=np.array([-24.,-30.,0.]); SZ=(396,320,160)  # 1 mm voxels
def man(o,M=None):
    m=trimesh.Trimesh(o['V'],o['F'],process=True); m.merge_vertices(); v=m.vertices if M is None else (M(m.vertices))
    f=m.faces
    return mf.Manifold(mf.Mesh(np.asarray(v,np.float32),np.asarray(f,np.uint32)))
def ras(ms):
    G=np.zeros(SZ,bool)
    for m in ms:
        b=m.bounding_box()
        for k in range(max(0,int(b[2]-O[2])),min(SZ[2],int(b[5]-O[2])+1)):
            im=np.zeros(SZ[:2],bool)
            for p in m.slice(k+.5+O[2]).to_polygons():
                q=(np.asarray(p)-O[:2]-.5); I=Image.new('1',SZ[:2]); ImageDraw.Draw(I).polygon([tuple(x) for x in q],fill=1,outline=0)
                im^=np.array(I).T
            G[:,:,k]|=im
    return G
T=lambda dx,dy:(lambda v:v+np.array([dx,dy,0]))
rep={'D_Cover_post_x4':[(31,65),(31,195),(234,13),(234,247)],'N_Pi_post_x4':[(142,177),(155.5,229.5),(246,177),(246,230.5)],'N41_Camera_post_x4':[(126,69),(126,159.5),(192,57),(192,159.5)],'C1_Rear_caster_spacer_x2':[(50,75),(50,185)]}
def solids(k):
    o=D[k]
    if k in rep:
        c=(o[0]['V'].min(0)+o[0]['V'].max(0))/2; return [man(o[0],T(x-c[0],y-c[1])) for x,y in rep[k]]
    r=[man(x) for x in o]
    if k.startswith('M1'): r.append(man(o[0],lambda v:v*[-1,-1,1]+[189,260,0]))
    if k.startswith('G1'): r.append(man(o[0],T(0,158)))
    return r
if __name__=='__main__':
    t=time.time(); out={}
    for k in D:
        g=ras(solids(k)); out[k]=np.packbits(g)
    pickle.dump(out,open('vox.pkl','wb')); print('sec',time.time()-t)
