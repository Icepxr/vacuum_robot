import subprocess,os,re,sys,concurrent.futures as cf
R=r"C:\Program Files\UltiMaker Cura 5.11.0"; d=R+r"\share\cura\resources"; env=dict(os.environ,CURA_ENGINE_SEARCH_PATH=d+r"\definitions;"+d+r"\extruders")
base=dict(machine_width=430,machine_depth=430,machine_height=482,layer_height=.2,layer_height_0=.2,wall_line_count=3,top_layers=5,bottom_layers=5,infill_line_distance=4.2,infill_sparse_density=20,speed_print=120,speed_wall_0=80,speed_wall_x=120,speed_infill=150,speed_topbottom=100,speed_support=120,speed_support_infill=120,speed_travel=250,speed_layer_0=30,speed_print_layer_0=30,material_diameter=1.75,support_enable='true',support_angle=50,support_line_distance=4.2,support_type='everywhere',center_object='false',mesh_position_x=0,mesh_position_y=0,mesh_position_z=0,machine_center_is_zero='false',acceleration_enabled='true',roofing_layer_count=0,flooring_layer_count=0,machine_start_gcode='',machine_end_gcode='',adhesion_type='none')
for k in 'line_width wall_line_width wall_line_width_0 wall_line_width_x infill_line_width skin_line_width support_line_width'.split(): base[k]=.42
def go(p,extra):
    s=dict(base,**extra)
    a=[R+r"\CuraEngine.exe","slice","-j",d+r"\definitions\elegoo_neptune_4max.def.json"]
    for k,v in s.items(): a+=["-s",f"{k}={v}"]
    a+=["-l",p+".stl","-o",p+".gcode"]
    try: r=subprocess.run(a,env=env,capture_output=True,text=True,errors='ignore',timeout=40)
    except subprocess.TimeoutExpired: return 'timeout',''
    return r.returncode,r.stdout+r.stderr
extra=dict(min_wall_line_width=.34,min_even_wall_line_width=.34,min_odd_wall_line_width=.34,min_bead_width=.34,min_feature_size=.1)
for t in range(25):
    c,o=go('A2_Drawer_bin',extra); m=re.findall(r"no value given: '?\"?(\w+)",o)
    if not m: break
    for x in m: extra[x]=.4
print('settings added',extra,'exit',c)
if c: print([l for l in o.splitlines() if 'rror' in l][:5]); sys.exit()
P=['P1_Cover_rear_right','P3_Cover_front_right','B1_Suction_hood','A2_Drawer_bin','L51_Guide']
with cf.ThreadPoolExecutor(5) as e:
    for p,(c,o) in zip(P,e.map(lambda p:go(p,extra),P)):
        h=open(p+'.gcode',errors='ignore').read(3000) if c==0 else ''
        print(p,c,re.findall(r"Print time.*|Filament.*",o)[-4:],re.findall(r";TIME:.*|;Filament used.*",h))
