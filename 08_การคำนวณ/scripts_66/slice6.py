import trimesh,numpy as np,re,concurrent.futures as cf
S=r"E:\ARIA_V2_CAD\ARIA_R5\ARIA_R6_CAD\stl"+"\\"
ups={'R1_Door_right_rear':(0,0,1),'R2_Door_right_front':(0,0,1),'S1_Spine_rear':(0,0,1),'S2_Spine_front':(0,0,1),'Y60_Frame':(0,0,1),'Y61_Carrier':(0,0,1),'Y62_Yoke':(1,0,0),'H52_Frame':(1,0,0),'X1_Arm_servo':(0,1,0),'X5_Gear_arm_a_x4':(0,1,0)}
for k,u in ups.items():
    m=trimesh.load(S+k+'.stl'); m.apply_transform(trimesh.geometry.align_vectors(u,(0,0,1)))
    if max(m.extents[:2])>205: m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/4,(0,0,1)))
    b=m.bounds; m.apply_translation([110-(b[0][0]+b[1][0])/2,110-(b[0][1]+b[1][1])/2,-b[0][2]]); print(k,m.extents.round(1)); m.export('sl/'+k+'.stl')
src=open('../r5/slice.py').read(); src=src[:src.index("P=['P1")].replace("machine_width=430,machine_depth=430,machine_height=482","machine_width=220,machine_depth=220,machine_height=220").replace("go('A2_Drawer_bin',extra)","go('sl/X1_Arm_servo',extra)").replace("timeout=40","timeout=100")
src=src.replace('sl/X1_Arm_servo','sl/Y61_Carrier'); exec(src)
with cf.ThreadPoolExecutor(5) as e:
    T=F=0
    for p,(c,o) in zip(ups,e.map(lambda p:go('sl/'+p,extra),ups)):
        t=re.findall(r"Print time.*?: (\d+)",o); f=re.findall(r"Filament.*?: (\d+)",o); print(p,'exit',c,re.findall(r'Print time[^\n]*|Filament[^\n]*',o)[-3:] if c==0 else o[-300:])
