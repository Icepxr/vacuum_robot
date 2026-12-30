from shell import *
def boss(x,y,z0,z1,r=3.2,h=1.3): return CZ(x,y,r,z0,z1)-CZ(x,y,h,z0-5,z1+1)
def hinge(xc):
    b=B(xc-11,xc+11,-8,15,15,19)+B(xc+5,xc+11,-20,-6,9.5,17)+CX(-20,13,4,xc+5,xc+11)+B(xc+5,xc+11,-10,-2,9.5,19)
    b-=CX(-20,13,1.8,xc+3,xc+13)
    for x,y in((xc-6,10),(xc+5,5)): b-=CZ(x,y,1.7,5,25)
    return b
def build():
    O={}
    O['H11_Hinge_right_x2']=hinge(170); O['H12_Hinge_left_x2']=mir(hinge(170))
    # power shelf over the buck tray
    s=B(124,236,4,79,76,79)+B(118,124,24,79,76,79)
    s-=B(227.6,240,0,24.1,70,85)
    s+=CZ(151,10,3.6,27,77)+cone(151,10,70,76,3.6,8)
    for x,y in((126,69),(192,57)): s-=CZ(x,y,6.4,70,77.6)-CZ(x,y,6.4,70,75.9) if False else CZ(x,y,1.7,70,85)
    s-=B(119,133,62.5,82,75,76.05)+B(185.5,198.5,50.5,82,75,76.05)       # clears nothing below, keeps tabs flush
    for x in(140,160): s-=B(x,x+8,30,32.5,70,85)
    for y in(20,): s-=B(230,232.5,y+20,y+28,70,85)
    s-=B(128,170,12,52,70,85)-B(128,170,30,34,70,85)                         # air opening under the switch board
    for x,y in((193,10.6),(196,18.6)): s-=CZ(x,y,1.3,70,85)
    O['T12_Power_shelf']=one(s,'shelf')
    # Pi tray on the hood deck, reuses the two screw holes of T8
    p=B(286,352,100,158,59,62)+B(286,306,99,158,59,62)
    for x,y in((347.5,104.5),(347.5,153.5),(289.5,104.5),(289.5,153.5)): p+=CZ(x,y,3.4,61,68); 
    for x,y in((347.5,104.5),(347.5,153.5),(289.5,104.5),(289.5,153.5)): p-=CZ(x,y,1.1,60,69)
    for y in(109,148): p-=CZ(296,y,1.7,50,70)
    p-=B(304,336,112,146,50,70); O['T13_Pi_tray']=one(p,'pi')
    # ToF bracket + shelf stop, clamps on the front door post
    r=CZ(234,13,10,69,76)+B(212,228,7,19,70,76)+B(228,240,-12.2,5,69,76)+B(225,251,-14.4,-12,68,88)+B(240,250,9,17,69,76)
    r=r-CZ(234,13,6.05,60,90)-B(238,252,12.3,13.7,60,90)-CY(246.5,72.5,1.6,0,30)
    for x in(228.5,247.5): r-=CY(x,78,1.1,-16,-10)
    O['G7_ToF_bracket_right']=one(r,'G7'); O['G8_ToF_bracket_left']=mir(O['G7_ToF_bracket_right'])
    # mast posts (shortened N41)
    n=load('N41_Camera_post_x4')&B(100,150,50,90,20,73); n-=CZ(126,69,1.3,61,75); O['N42_Mast_post_x4']=one(n,'N42')
    # base halves: longer slot behind the encoder plug
    cutr=B(84,105,84,99.3,3,25)+B(84,105,99,107,14,25); O['L1_Base_rear_right']=one(load('L1_Base_rear_right')-cutr,'L1'); O['L2_Base_rear_left']=one(load('L2_Base_rear_left')-mir(cutr),'L2')
    O['B3_Motor_saddle']=one(load('B3_Motor_saddle')-CZ(318,249.7,1.3,49,60),'B3')
    # stripe and soft bumper follow the new corner radius
    def ring(t,z0,z1): 
        o=Pos((362-18)/2,130,z0)*RectangleRounded(380+2*t,308+2*t,40+t); i=Pos((362-18)/2,130,z0)*RectangleRounded(380,308,40); return extrude(o-i,z1-z0)
    v=ring(1.3,51,56); w=ring(7,43.8,50.4)
    O['V1_Stripe_nose']=v&B(300,400,78.25,181.75,40,60); O['V2_Stripe_cheek_right']=v&B(338.25,400,-40,77.75,40,60); O['V3_Stripe_cheek_left']=mir(O['V2_Stripe_cheek_right'])
    O['V4_Stripe_door_right']=v&B(158,337.75,-40,77.75,40,60); O['V5_Stripe_door_left']=mir(O['V4_Stripe_door_right'])
    O['W3_Bumper_right']=w&B(338.25,400,-24,129.75,40,60); O['W4_Bumper_left']=mir(O['W3_Bumper_right'])
    return O
if __name__=='__main__':
    for k,s in build().items(): bb=s.bounding_box(); print(f"{k:24s} {s.volume/1000:6.2f} valid={s.is_valid} n={len(s.solids())} x[{bb.min.X:.1f},{bb.max.X:.1f}] y[{bb.min.Y:.1f},{bb.max.Y:.1f}] z[{bb.min.Z:.1f},{bb.max.Z:.1f}]")
