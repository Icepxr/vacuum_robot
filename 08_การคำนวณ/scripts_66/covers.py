from shell import *
import time
G=0.25              # half of the 0.5 mm seam gap
SY=52.0; SX=338.0   # door seam: |y-130|=52, nose seam x=338
def slot(x0,x1,y0,y1,z0=140,z1=160): return B(x0,x1,y0,y1,z0,z1)
def build():
    P={}
    sk=skin(); P1,P3,P4=load('P1_Cover_rear_right'),load('P3_Cover_front_right'),load('P4_Cover_front_left')
    # ---------- fixed centre spine + nose ----------
    sp=sk&B(-30,400,YC-SY+G,YC+SY-G,0,200)
    # reuse original details inside windows (bin opening, rear ToF, front ToF, button hole, E-stop boss)
    def win(s,src,b): return (s-b)+(src&b)
    sp=win(sp,P1,B(-19,20,84,176,0,120)); sp=win(sp,P3,B(340,363,84,176,58,110)); sp-=B(355,365,100,160,21,43)+CX(100,32,11,355,365)+CX(160,32,11,355,365)
    sp=win(sp,P1,B(18,76,98,162,140,170)); sp=win(sp,P3,B(220,304,88,172,140,170))
    # roof opening for the scissor mast (100 x 86) and its screws
    sp-=extrude(Pos(XM,YC,140)*RectangleRounded(100,86,6),20)
    for sx in(-49.5,49.5):
        for sy in(-46,46): sp-=CZ(XM+sx,YC+sy,1.7,140,160)+cone(XM+sx,YC+sy,149.3,151.05,1.7,3.3)
    for x in(311,318): sp-=B(x,x+3.2,YC-24,YC+24,130,160)      # Pi vents
    # lips under the door edges
    for x0,x1 in((15,34),(222,300)):
        for s in(-1,1):
            y0,y1=sorted((YC+s*(SY-6),YC+s*(SY+6))); ya,yb=sorted((YC+s*(SY-6),YC+s*(SY-.3))); sp+=B(x0,x1,y0,y1,146.0,148.2)+B(x0,x1,ya,yb,147,148.5)
    # foot on the hood deck, uses the two old splitter-shoe screw holes
    # split into rear / front pieces with a splice plate
    sp=one(sp,"spine"); xs=157.0
    rear=sp&B(-30,xs-.1,0,300,0,200); front=sp&B(xs+.1,400,0,300,0,200)
    foot=B(334,360,82.5,97,59,62)+B(316,336,82.5,96.5,59,62)+B(356,360.2,82.5,97,59,75)
    foot-=CZ(320,84.6,1.8,50,70)+CZ(323,92.6,1.8,50,70)
    front+=foot-Pos(0,0,0)*(B(300,400,0,300,0,200)-solid(0))
    P['S1_Spine_rear']=one(rear,'S1'); P['S2_Spine_front']=one(front,'S2')
    # ---------- nose cheeks ----------
    pad=P3&B(340,363,97.0,161.7,57.5,97.5)      # same sensor window as the front centre one
    def cheek(src,b):
        c=sk&(B(SX+G,400,-30,YC-SY-G,0,200))
        c=(c-B(340,363,13.0,77.7,57.5,97.5))+Pos(0,-84,0)*pad
        return c if b==0 else mir(c)
    nr,nl=cheek(P3,0),cheek(P4,1)
    keep=solid(0)
    f=B(308,360.4,14,46,59,62)+B(356.5,360.4,14,46,59,65.4); f-=CZ(314,20,1.8,50,70)+CZ(314,40,1.8,50,70); nr+=f&keep
    f=B(311,360.4,245.5,254,59,62)+B(338.5,360.4,243.5,256,59,62)+B(338.5,360.4,243.5,246,59,75); f-=CZ(318,249.7,1.8,50,70); nl+=f&keep
    # cheek <-> spine flange (M3 through)
    for s,name in((-1,'r'),(1,'l')):
        fl=B(347,359.8,*sorted((YC+s*(SY+.25),YC+s*(SY+3.25))),108,120)&keep
        fs=B(347,359.8,*sorted((YC+s*(SY-.25),YC+s*(SY-3.25))),108,120)&keep
        h=CY(351.5,113,1.7,YC+s*SY-8,YC+s*SY+8)
        if s<0: nr+=fl; nr-=h
        else: nl+=fl; nl-=h
        P['S2_Spine_front']=one(P['S2_Spine_front']+fs-h,'S2')
    P['S3_Nose_right']=one(nr,'S3'); P['S4_Nose_left']=one(nl,'S4')
    # ---------- doors: right one modelled, left one is its mirror ----------
    d=sk&B(-30,SX-G,-40,YC-SY-G,0,200)
    d-=CY(94.5,40.85,50,-40,-15)+B(44.5,144.5,-40,-15,0,40.85)             # wheel opening
    F1=load('F1_Wheel_arch_right')
    for i in range(6): d-=slot(42+i*9.4,42+i*9.4+7.4,28,75.5)              # exhaust / driver vents
    for y in(18,26,34,42,50): d-=slot(160,212,y,y+3.2)                       # vents over power shelf / battery
    d-=B(225,251,-40,-15,70,86)                                              # ToF window
    for x,y in((31,65),(234,13)): d-=CZ(x,y,1.8,140,160)+cone(x,y,149.2,151.05,1.8,3.2)
    # hinges: door lugs with bore, axis y=-20 z=13, M4 pins from the front
    for xc in(170,250):
        d-=B(xc-12,xc+28,-26,-14,0,18.6)
        lug=CX(-20,13,4,xc-9,xc+4)+B(xc-9,xc+4,-24,-21.4,13,26)+B(xc-9,xc+4,-24,-18,13,17)
        d=d+(lug-CX(-20,13,2.15,xc-20,xc+20))
    d=one(d,'door')
    xs=158.0
    a=d&B(-40,xs-.1,-60,300,0,200); b=d&B(xs+.1,400,-60,300,0,200)
    # splice tabs on the rear half, glued + M2.5
    a=a+B(xs-14,xs-.1,8,20,146,148.5)+B(xs-.2,xs+12,8,20,146,148.35)+B(xs-14,xs-.1,52,70,146,148.5)+B(xs-.2,xs+12,52,70,146,148.35)
    a=a+B(xs-11,xs-.1,-21.6,-19,60,92)+B(xs-.2,xs+12,-21.35,-19,60,92)
    P['R1_Door_right_rear']=one(a,'R1'); P['R2_Door_right_front']=one(b,'R2')
    P['R3_Door_left_rear']=mir(P['R1_Door_right_rear'])
    lf=mir(P['R2_Door_right_front'])-B(184.5,213,275,290,24,52)               # battery disconnect window
    P['R4_Door_left_front']=one(lf,'R4')
    return P
if __name__=='__main__':
    t=time.time(); P=build()
    import pickle
    for k,s in P.items():
        bb=s.bounding_box(); print(f"{k:22s} {s.volume/1000:6.1f}cm3 valid={s.is_valid} n={len(s.solids())} size={bb.size.X:.1f}x{bb.size.Y:.1f}x{bb.size.Z:.1f}"); export_brep(s,f'b_{k}.brep')
    print(round(time.time()-t,1))
