from base import *
from kin import phi,H
L,A,X0=93.0,36.51,10.0; ZB=88.0-0.04388029574321; TH0=np.radians(10)
L1=(17.2,22.2);L2=(28.7,33.7);L3=(34.2,39.2)       # layers, distance from robot centre plane
MG=dict(hol=3.3)
def Y(s,a,b): return sorted((YC+s*a,YC+s*b))
def CYs(x,z,r,s,a,b): return CY(x,z,r,*Y(s,a,b))
def bar(p,q,w,s,lay):
    p,q=np.array(p),np.array(q); d=q-p; n=np.linalg.norm(d); a=np.degrees(np.arctan2(d[1],d[0])); y0,y1=Y(s,*lay)
    c=(p+q)/2; return Pos(c[0],(y0+y1)/2,c[1])*Rot(0,-a,0)*Box(n,y1-y0,w)
def arm_flat():        # local: u along X, centre pin at origin, thickness along Y 0..5
    b=B(-46.5,46.5,0,5,-4,4)+CY(0,0,7,0,5)
    for u in(-46.5,46.5): b+=CY(u,0,6,0,5)
    for u in(-46.5,0,46.5): b-=CY(u,0,1.65,-1,6)
    return b
def arm_horn():        # pocket for the Ø20 metal servo horn on the inner face (y=0)
    b=B(-46.5,46.5,0,5,-4,4)+CY(0,0,13,0,5)
    for u in(-46.5,46.5): b+=CY(u,0,6,0,5)
    for u in(-46.5,46.5): b-=CY(u,0,1.65,-1,6)
    b-=CY(0,0,10.3,-1,2.4)+CY(0,0,3.3,-1,6)
    for k in range(4):
        a=np.radians(45+90*k); b-=CY(7*np.cos(a),7*np.sin(a),1.1,-1,6)
    return b
def arm_servo():       # MG996R body window, flange on the inner face, output shaft at u=0
    b=B(-46.5,46.5,0,5,-4,4)+B(-21,34,0,5,-14,14)+B(33,41,0,5,-10,10)
    for u in(-46.5,46.5): b+=CY(u,0,6,0,5)
    for u in(-46.5,46.5): b-=CY(u,0,1.65,-1,6)
    b-=B(-10.3,31.0,-1,6,-10.2,10.2)
    for u in(-14.4,35.1):
        for v in(-5,5): b-=CY(u,v,1.65,-1,6)
    return b
def gear2d(half):      # m=1 z=20 involute, one tooth (or gap) centred on +X
    m,z=1.0,20;rp=10.;rb=rp*np.cos(np.radians(20));ra=10.9;rf=8.7
    inv=lambda r:np.sqrt(max((r/rb)**2-1,0))-np.arctan(np.sqrt(max((r/rb)**2-1,0)))
    ht=(np.pi/2-.16)/(2*rp)+inv(rp); pts=[]
    for i in range(z):
        c=2*np.pi*i/z+(np.pi/z if half else 0)
        R=[rf,rb]+list(np.linspace(rb+.15,ra,6))
        L_=[(r,c-(ht-inv(r))) for r in R]; R_=[(r,c+(ht-inv(r))) for r in R[::-1]]
        pts+=[(r*np.cos(a),r*np.sin(a)) for r,a in L_+R_]
    return pts
def gear_arm(half):    # local: gear centre origin, arm along +u, thickness 0..5 ; tooth/gap faces -u
    pts=[(-x,y) for x,y in gear2d(half)][::-1]
    f=make_face(Polyline(*[(x,0,z) for x,z in pts],close=True))
    g=extrude(f,5,dir=(0,1,0)); g=g+B(3,A,0,5,-4,4)+CY(A,0,6,0,5)
    # strip must not touch the partner gear: it leaves on the far side
    g-=CY(0,0,1.65,-1,6)+CY(A,0,1.65,-1,6); return one(g,'gear')
def place(part,x,z,ang,s,lay,flip=False):   # ang deg in x-z plane, part thickness 0..5 -> layer, y=0 face towards centre
    y=YC+s*lay[0]
    if s<0 and flip: part=Rot(0,0,180)*part
    elif s<0: part=mirror(part,Plane.XZ)
    elif flip: part=mirror(part,Plane.YZ)
    return Pos(x,y,z)*Rot(0,-ang,0)*part
def tube(x,z,a): return CY(x,z,4,YC-a,YC+a)-CY(x,z,1.65,YC-a-1,YC+a+1)
def servo_ref():       # MG996R [datasheet dims], shaft at origin along +Y, flange top at y=0 , body x -10..30.7
    return B(-10,30.7,-28.5,10,-9.85,9.85)+B(-16.9,37.6,-2.5,0,-9.85,9.85)+CY(0,0,3,10,14.5)+CY(0,0,10,11.6,13.9)
def linkage(th):
    p=float(phi(th));h=float(H(th));zt=ZB+h;zm=ZB+h/2;c,s_=np.cos(th),np.sin(th);hx=L/2*c;zl=ZB+A*np.sin(p);zu=zt-A*np.sin(p);t=np.degrees(th);pd=np.degrees(p)
    O={}
    # arm1 '/' inner layer, arm2 '\' outer layer ; servo on the right (s=-1)
    O['X1_Arm_servo']=place(arm_servo(),XM,zm,t,-1,L1); O['X2_Arm_inner']=place(arm_flat(),XM,zm,t,1,L1)
    O['X3_Arm_horn']=place(arm_horn(),XM,zm,-t,-1,L2); O['X4_Arm_outer']=place(arm_flat(),XM,zm,-t,1,L2)
    O['REF_Servo_lift']=Pos(XM,YC-L1[0],zm)*Rot(0,-t,0)*mirror(servo_ref(),Plane.XZ)
    for s,n in((-1,'r'),(1,'l')):
        O['X5_Gear_arm_a_bot_'+n]=place(gear_arm(0),XM+10,ZB,pd,s,L3)
        O['X6_Gear_arm_b_bot_'+n]=place(gear_arm(1),XM-10,ZB,-pd,s,L3,True)
        O['X5_Gear_arm_a_top_'+n]=place(gear_arm(0),XM+10,zt,-pd,s,L3)
        O['X6_Gear_arm_b_top_'+n]=place(gear_arm(1),XM-10,zt,pd,s,L3,True)
        for (x,z) in((XM-hx,zl),(XM+hx,zu)):       # arm1 -> gear arm spacer
            O[f'X8_Spacer_{n}_{int(x>XM)}']=CYs(x,z,4,s,L1[1]+.15,L3[0]-.15)-CYs(x,z,1.65,s,L1[1]-1,L3[0]+1)
    O['X7_Tube_34_a']=tube(XM-hx,zl,L1[0]-.1); O['X7_Tube_34_b']=tube(XM+hx,zu,L1[0]-.1)
    O['X9_Tube_57_a']=tube(XM+hx,zl,L2[0]-.1); O['X9_Tube_57_b']=tube(XM-hx,zu,L2[0]-.1)
    O['X10_Centre_spacer']=CYs(XM,zm,4,1,L1[1]+.15,L2[0]-.15)-CYs(XM,zm,1.65,1,L1[1]-1,L2[0]+1)
    # screws (reference): heads outside layer 3
    sc=None
    for s in(-1,1):
        for (x,z,a) in((XM-hx,zl,9),(XM+hx,zu,9),(XM+hx,zl,20),(XM-hx,zu,20),(XM-10,ZB,28.7),(XM+10,ZB,28.7),(XM-10,zt,28.7),(XM+10,zt,28.7)):
            q=CYs(x,z,1.5,s,a,L3[1])+CYs(x,z,2.85,s,L3[1],L3[1]+1.65); sc=q if sc is None else sc+q
    sc+=CYs(XM,zm,1.5,1,L1[0]-1,L2[1]+2)+CYs(XM,zm,2.85,1,L1[0]-1.65,L1[0]); O['REF_Scissor_screws']=sc
    return O,zt
def frame():
    f=B(102.3,213,81,179,73,76)
    for x,y in((126,69),(192,57)): f+=B(x-6,x+6,y,82,73,76)+CZ(x,y,6,73,76)
    for x,y in((126,69),(192,57),(126,159.5),(192,159.5)): f-=CZ(x,y,1.7,70,80)+cone(x,y,74.3,76.05,1.7,3.3)
    f-=B(134,184,112,148,70,80)                       # cable / weight opening
    for x in(112,150,196): f-=B(x,x+8,82.5,85,70,80)+B(x,x+8,175,177.5,70,80)   # zip-tie slots
    for s in(-1,1):
        y0,y1=Y(s,28.7,33.7); t=B(XM-18,XM+18,y0,y1,75,88)+CY(XM-10,88,4.5,y0,y1)+CY(XM+10,88,4.5,y0,y1)
        t+=B(XM-18,XM+18,*Y(s,24.7,28.7),75,79)
        for x in(XM-10,XM+10): t-=CY(x,88,1.6,y0-1,y1+1)
        f+=t
        for x in(103,203): f+=B(x,x+8,*Y(s,43,49),75,146)
        f+=B(103,111,*Y(s,43,49),75,76)
        # side ties between columns (open truss)
        f+=B(108,206,*Y(s,46,49),108,114)
    ring=B(102.3,213,81,179,144.4,148.4)-B(105.5,208.5,YC-43,YC+43,140,150)
    for s in(-1,1):
        ring+=B(103,213,*Y(s,43,57),145.8,148.2)
    f+=ring
    for sx in(-49.5,49.5):
        for sy in(-46,46): f-=CZ(XM+sx,YC+sy,1.3,136,150)
    return one(f,'frame')
TS=64.0; ZP,ZSEC=40,88      # tilt gear pair m=1: pinion r20 on the servo, sector r44 on the head, ratio 2.2
def carrier(zt):   # built for the folded pose, moves with the scissor
    z0=zt+12; z1=z0+3.4; top=zt+58.5; zs=top+55-TS
    c=B(115,185,95,165,z0,z1)
    for s in(-1,1):
        y0,y1=Y(s,28.7,33.7); t=B(XM-18,XM+18,y0,y1,zt,z0+1)+CY(XM-10,zt,4.5,y0,y1)+CY(XM+10,zt,4.5,y0,y1)
        for x in(XM-10,XM+10): t-=CY(x,zt,1.6,y0-1,y1+1)
        c+=t
    c+=B(115,185,132,136,z1-1,top)+B(115,185,98,102,z1-1,top)+B(181,185,98,136,z1-1,top)+B(115,119,98,136,z1-1,top)
    c-=B(125.9,167.4,120,140,zs-10.2,top+1)                       # tilt servo drops in from the top, screws from +Y
    for x in(121.9,171.4):
        for v in(-5,5): c-=CY(x,zs+v,1.65,125,140)
    for x,y in CS:
        c+=B(max(115,x-4.5),min(185,x+4.5),y-4,y+4,top-13,top); c-=CZ(x,y,1.3,top-12,top+1)
    c-=B(178,190,108,126,z1+4,top-16)+B(110,121,108,122,z1+4,top-16)
    c-=B(126,174,106,128,z0-1,z1+1)
    return one(c,'carrier'),zs,top
CS=((119,126.5),(181,134),(119,100),(181,100))
def gear_poly(z,phase):
    m_=1.0;rp=z/2;rb=rp*np.cos(np.radians(20));ra=rp+.92;rf=rp-1.25
    inv=lambda r:np.sqrt(max((r/rb)**2-1,0))-np.arctan(np.sqrt(max((r/rb)**2-1,0)))
    ht=(np.pi/2-.16)/(2*rp)+inv(rp); lo=max(rb+.02,rf+.05); pts=[]
    for i in range(z):
        c=2*np.pi*i/z+phase; R=([rf] if rf<lo else [])+list(np.linspace(lo,ra,6))
        pts+=[(r*np.cos(c-(ht-inv(max(r,rb)))),r*np.sin(c-(ht-inv(max(r,rb))))) for r in R]+[(r*np.cos(c+(ht-inv(max(r,rb)))),r*np.sin(c+(ht-inv(max(r,rb))))) for r in R[::-1]]
    return pts
def gear_solid(z,phase,x,zc,y0,y1): return extrude(make_face(Polyline(*[(x+a,y0,zc+b) for a,b in gear_poly(z,phase)],close=True)),y1-y0,dir=(0,1,0))
def yoke(top):
    ax=top+55.0; zb,zc=top,top+8
    y=B(141,173,54,96,zb,zc)+B(141,173,160,213.5,zb,zc)+B(114,186,95,161,zb,zc)
    y-=B(125,178.5,107,158,zb-1,zc+1)+B(118.8,175,135.6,139,zb-1,zb+1.2)
    y+=B(141,173,54,60,zb,ax)+CY(157,ax,16,54,60)
    src=load('Y55_Wire_cheek'); y+=Pos(0,0,ax-232)*(src&B(130,190,199,215,177.5,260))
    y-=CY(157,ax,5.8,50,61)
    y+=CY(157,ax,9.5,51.5,55)-CY(157,ax,5.8,50,61)-CY(157,ax,7.8,50,53.75)
    for z in(-1,1): y-=CY(157+z*12.5,ax,1.1,50,58)
    for x,yy in CS: y-=CZ(x,yy,1.7,zb-1,zc+1)+CZ(x,yy,3.2,zc-3.2,zc+1)
    y-=B(153.5,160.5,157,205,zc-6,zc+1)                              # USB cable groove
    y+=B(141,173,166,170,zc-1.5,zc)+B(141,173,186,190,zc-1.5,zc)
    return one(y,'yoke'),ax
def small(top,ax):
    O={}
    O['Y64_Hub']=CY(157,ax,5.6,53.7,60.9)+CY(157,ax,7.5,51.7,53.7)+B(153.3,160.7,60.5,63.2,ax-2.95,ax+2.95)-CY(157,ax,1.3,50,64)
    O['Y65_Hub_keeper']=(CY(157,ax,9.5,49.7,51.4)+B(140.5,173.5,49.7,51.4,ax-4,ax+4))-CY(144.5,ax,1.35,45,55)-CY(169.5,ax,1.35,45,55)-CY(157,ax,3,45,55)
    zc=top-21.4
    cap=extrude(Pos(XM,YC,zc)*RectangleRounded(108,94,8),2)-B(114.6,185.4,97.6,136.4,zc-1,zc+3)-B(114.6,185.4,136,163,zc-1,zc+3)
    O['Y63_Opening_cap']=one(cap,'cap')
    w=load('Y56_Wire_lid'); O['Y56_Wire_lid']=one(w&B(100,200,200,230,177.3,260),'lid')
    return O
GY=(149.8,155.8)
def head_sector(h52,ax):   # toothed sector under the head, centred on the tilt axis
    a=np.radians(42); w=extrude(make_face(Polyline((157,140,ax),(157-70*np.sin(a),140,ax-70*np.cos(a)),(157+70*np.sin(a),140,ax-70*np.cos(a)),close=True)),20,dir=(0,1,0))
    g=gear_solid(ZSEC,-np.pi/2,157,ax,*GY)&w; g=g-CY(157,ax,29.2,130,170)
    g=g-B(100,136.4,140,160,ax-29.6,ax)-B(175.6,220,140,160,ax-29.6,ax)
    g=g+(B(140,172,146,159.8,ax-31,ax-28.8))
    return one(h52+g,'H52')
def tilt(ax,zs,deg):   # head tilt deg (+ = look down) -> servo turns the other way x2.2
    O={}
    O['REF_Servo_tilt']=Pos(157,138.5,zs)*(B(-30.7,10,-28.5,10,-9.85,9.85)+B(-37.6,16.9,-2.5,0,-9.85,9.85)+CY(0,0,3,10,11.2))
    p=gear_solid(ZP,np.pi/2+np.pi/ZP,157,zs,*GY)-CY(157,zs,3.3,140,160)-CY(157,zs,10.3,GY[0]-1,GY[0]+2.4)
    for k in range(4):
        a=np.radians(45+90*k); p-=CY(157+7*np.cos(a),zs+7*np.sin(a),1.1,140,160)
    O['Y66_Tilt_pinion']=Pos(157,0,zs)*Rot(0,-deg*ZSEC/ZP,0)*Pos(-157,0,-zs)*one(p,'pinion')
    return O,-deg*ZSEC/ZP
