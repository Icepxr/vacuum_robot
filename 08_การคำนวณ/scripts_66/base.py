import os,sys,numpy as np
from build123d import *
STEP=r"E:\ARIA_V2_CAD\ARIA_R5\ARIA_R5_CAD\step"
YC=130.0; XM=157.0            # robot centre line, mast centre
def B(x0,x1,y0,y1,z0,z1): return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)
def CZ(x,y,r,z0,z1): return Pos(x,y,(z0+z1)/2)*Cylinder(r,z1-z0)
def CY(x,z,r,y0,y1): return Pos(x,(y0+y1)/2,z)*Rot(90,0,0)*Cylinder(r,y1-y0)
def CX(y,z,r,x0,x1): return Pos((x0+x1)/2,y,z)*Rot(0,90,0)*Cylinder(r,x1-x0)
def cone(x,y,z0,z1,r0,r1): return Pos(x,y,(z0+z1)/2)*Cone(r0,r1,z1-z0)
def load(k):
    s=Rot(90,0,0)*import_step(os.path.join(STEP,k+'.step')); return s
def mir(s): return Pos(0,2*YC,0)*mirror(s,Plane.XZ)      # y -> 260-y
def one(s,name=''):
    sol=s.solids()
    if len(sol)>1:
        v=[round(q.volume,1) for q in sorted(sol,key=lambda q:-q.volume)]; print('  multi-body',name,v[:6])
        return max(sol,key=lambda q:q.volume)
    return s
