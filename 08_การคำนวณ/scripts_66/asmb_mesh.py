import numpy as np
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location
from OCP.TopAbs import TopAbs_REVERSED
from OCP.BRep import BRep_Tool
def mesh(s,tol=.06,ang=.25,name=''):
    BRepMesh_IncrementalMesh(s.wrapped,tol,False,ang,True); V=[];F=[];n=0
    for f in s.faces():
        L=TopLoc_Location(); t=BRep_Tool.Triangulation_s(f.wrapped,L)
        if t is None: print('  no mesh on face',name,'area',round(f.area,5)); continue
        T=L.Transformation(); rev=f.wrapped.Orientation()==TopAbs_REVERSED
        for i in range(1,t.NbNodes()+1): p=t.Node(i).Transformed(T); V.append((p.X(),p.Y(),p.Z()))
        for i in range(1,t.NbTriangles()+1):
            a,b,c=t.Triangle(i).Get(); F.append((a-1+n,c-1+n,b-1+n) if rev else (a-1+n,b-1+n,c-1+n))
        n+=t.NbNodes()
    return np.array(V),np.array(F)
