from math import radians, cos, sin, sqrt
# mm, X forward, Y left. Normal points from robot toward tape.
S=[(353.5,17),(353.5,243),(-9.5,24),(-9.5,236)]
B=[(300.4+sign*sqrt(25.65**2-24.15**2),y) for sign in (-1,1) for y in (-10,192)]
W=[(94.5,y) for y in (-17.51,277.51)]
C=[(225,41),(225,219),(50,75),(50,185)]
def gap(angle,part,stop=0):
    x,y=cos(radians(angle)),sin(radians(angle))
    def h(points):
        return max(a*x+b*y for a,b in points)
    return h(S)-h(part)-stop*abs(x)

if __name__=='__main__':
    assert abs(gap(0,B)-44.458)<0.01
    assert gap(-80,B)<0<gap(80,B)
    assert gap(100,W)<0 and gap(160,W)>0
    for angle in [0,-45,-60,-80,80,90,100,160,180]:
        print(angle, [round(gap(angle,p),2) for p in (B,W,C)],round(min(gap(angle,p,16) for p in (B,W,C)),2))
    for side in (-1,1):
        for a,b in [(0,45),(45,80),(80,100),(100,160),(160,180)]:
            print(side,a,b,[(round(g,2),i) for g,i in
                  (min((gap(side*i,p),i) for i in range(a,b+1)) for p in [B,W,C])])
        for p in [B,W]:
            for s in (0,16):
                bad=[i/100 for i in range(18001) if gap(side*i/100,p,s)<=0]
                print(side,'brush' if p is B else 'wheel',s,(min(bad),max(bad)) if bad else None)
