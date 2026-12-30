import pickle,trimesh,numpy as np
D=pickle.load(open('solids.pkl','rb')); T=trimesh.transformations
for k,ax,ang in (('P1_Cover_rear_right',(0,1,0),-90),('P3_Cover_front_right',(0,1,0),90),('B1_Suction_hood',(1,0,0),-90),('A2_Drawer_bin',(1,0,0),0),('L51_Guide',(1,0,0),180)):
    m=trimesh.Trimesh(D[k][0]['V'],D[k][0]['F'],process=True); m.apply_transform(T.rotation_matrix(np.radians(ang),ax)); b=m.bounds; m.apply_translation([215-(b[0,0]+b[1,0])/2,215-(b[0,1]+b[1,1])/2,-b[0,2]]); m.export(k+'.stl'); print(k,m.extents.round(1))
