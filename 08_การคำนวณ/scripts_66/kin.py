import numpy as np
L,A,X0=93.0,36.51,10.0
d=np.radians
def phi(t): return np.arccos((L/2*np.cos(t)-X0)/A)
def H(t): return 2*A*np.sin(phi(t))+L*np.sin(t)
g=9.81
if __name__=='__main__':
    # moving masses (kg): top = camera 63 + head shell + yoke + tilt servo 55; arms at mid height
    top,arm=.300,.095
    zb=88; lens0=232; floor=2.65; t0=d(10)
    print('theta phi  H  stroke lens_from_floor psi_servo tau(kgf.cm) SF11 SF9.4 SF(eta.65) sway_mm half_width')
    for deg in (10,15,20,27,35,45,55,60,65,70):
        t=d(deg);h=1e-5;dH=(H(t+h)-H(t-h))/2/h
        tau=(top+arm/2)*g*dH/2/1000/ .0980665
        sway=2*.19/(L*np.cos(t))*H(t)
        print(f"{deg:4d} {np.degrees(phi(t)):5.1f} {H(t):6.1f} {H(t)-H(t0):6.1f} {lens0+floor+H(t)-H(t0):6.1f} {2*(deg-10):5d} {tau:5.2f} {11/tau:4.1f} {9.4/tau:4.1f} {11*.65/tau:4.1f} {sway:5.2f} {L/2*np.cos(t)+6:5.1f}")
    # camera views: BRIO dFOV 90 -> 1080p hFOV ~82, vFOV ~52 (spec to check); water meter top at h (estimate 40-70), distance from robot front
    lens_x=172-362  # lens behind front face
    print('water meter: elevation angle seen, tilt needed')
    for lens in (234.6,300,358.8):
        for hm in (40,70):
            for gap in (100,150,200):
                D=gap+50-lens_x+0; e=np.degrees(np.arctan2(lens-hm,D)); print(f" lens {lens:.0f} meter_h {hm} gap {gap}: horiz {D} mm, look-down {e:.0f} deg, digits foreshorten {np.sin(d(e)):.2f}")
    print('wall meter height visible at tilt +-30, vertical centre'); 
    for lens in (234.6,358.8):
        for gap in (100,200,300): D=gap+190; print(f" lens {lens:.0f} gap {gap}: centre {lens-D*np.tan(d(30)):.0f}..{lens+D*np.tan(d(30)):.0f} mm")
