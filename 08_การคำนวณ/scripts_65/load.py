# STEP -> meshes (one per solid), robot coordinates
import sys,glob,os,pickle,time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
SRC=r"E:\ARIA_V2_CAD\ARIA_R5\ARIA_R5_CAD\step"
def one(f):
    from OCP.STEPControl import STEPControl_Reader
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_SOLID,TopAbs_FACE,TopAbs_REVERSED
    from OCP.TopoDS import TopoDS
    from OCP.BRep import BRep_Tool
    from OCP.TopLoc import TopLoc_Location
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    r=STEPControl_Reader(); r.ReadFile(f); r.TransferRoots(); sh=r.OneShape()
    BRepMesh_IncrementalMesh(sh,0.08,False,0.35,True)
    out=[]; ex=TopExp_Explorer(sh,TopAbs_SOLID)
    face=getattr(TopoDS,'Face_s',None) or TopoDS.Face
    tri=getattr(BRep_Tool,'Triangulation_s',None) or BRep_Tool.Triangulation
    vp=getattr(BRepGProp,'VolumeProperties_s',None) or BRepGProp.VolumeProperties
    while ex.More():
        s=ex.Current(); V=[];F=[];n=0; fx=TopExp_Explorer(s,TopAbs_FACE)
        while fx.More():
            fc=face(fx.Current()); L=TopLoc_Location(); t=tri(fc,L)
            if t is not None:
                T=L.Transformation(); nb=t.NbNodes()
                for i in range(1,nb+1):
                    p=t.Node(i).Transformed(T); V.append((p.X(),p.Y(),p.Z()))
                rev=fc.Orientation()==TopAbs_REVERSED
                for i in range(1,t.NbTriangles()+1):
                    a,b,c=t.Triangle(i).Get(); F.append((a-1+n,c-1+n,b-1+n) if rev else (a-1+n,b-1+n,c-1+n))
                n+=nb
            fx.Next()
        g=GProp_GProps(); vp(s,g); c=g.CentreOfMass()
        out.append(dict(V=np.array(V),F=np.array(F),vol=g.Mass(),com=(c.X(),c.Y(),c.Z())))
        ex.Next()
    return os.path.basename(f)[:-5],out
if __name__=='__main__':
    t=time.time(); d={}
    with ProcessPoolExecutor(4) as p:
        for k,o in p.map(one,sorted(glob.glob(SRC+r"\*.step"))): d[k]=o
    pickle.dump(d,open('solids.pkl','wb'))
    for k,o in d.items():
        a=np.vstack([x['V'] for x in o]); print(f"{k:32s} n={len(o):3d} vol={sum(x['vol'] for x in o)/1000:8.2f} min={a.min(0).round(1)} max={a.max(0).round(1)}")
    print('sec',round(time.time()-t,1))
