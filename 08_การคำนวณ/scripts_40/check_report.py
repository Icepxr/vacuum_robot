"""Read-only numerical audit of the friend's camera mast report, 2026-10-16.

Geometry and stated input loads are accepted as report inputs. Conditional
alternatives do not assert the actual hardware's load or support conditions.
No STEP/FBD solver is available, so this cannot independently reproduce loads.
"""
from pathlib import Path
from math import pi, sin, cos, acos, sqrt, atan, radians, degrees
import json, hashlib

ROOT=Path(__file__).resolve().parents[2]
source=Path('/Users/daiyazwaehama/Downloads/รายการคำนวณแขนยกกล้อง.docx')
KGFCM=98.0665
A,L,n,x0=36.5,93.,3,10.
rows=[(0,6.32,7.14,173.4,709,7.23),(10,11.32,12.79,204.5,699,7.13),(20,16.32,18.44,235.1,684,6.97),(30,21.32,24.11,264.8,663,6.76),(40,26.32,29.79,293.6,636,6.49),(50,31.32,35.48,321.,605,6.16),(60,36.32,41.20,346.9,568,5.79),(70,41.32,46.94,371.1,527,5.37),(80,46.32,52.71,393.4,482,4.91),(90,51.32,58.52,413.6,432,4.40),(99.8,56.22,64.25,431.2,380,3.87)]
geometry=[]
for travel,theta,ph_report,H_report,tau_report,kg_report in rows:
    th=radians(theta); ph=acos((L/2*cos(th)-x0)/A)
    H=2*A*sin(ph)+n*L*sin(th)+22.1+111.5
    geometry.append(dict(travel=travel,theta=theta,phi=degrees(ph),H=H,
                         deltaPhi=degrees(ph)-ph_report,deltaH=H-H_report,
                         tauKgfCmFromRoundedNmm=tau_report/KGFCM,
                         deltaKgfCm=tau_report/KGFCM-kg_report))
mass_rows=[91.1,42.5,41.5,17.9,17.,26.6,19.9,17.9,17.,43.6,60.2,30.7,19.9,111.6,75.,63.4]
t=5.4; Aend=t*(8-3.4); Amid=t*(12-3.4); I=t*(12**3-3.4**3)/12
links=[]
for stage,P,V,M in [(1,35.4,2.7,126),(2,35.1,5.2,241),(3,22.5,1.5,72)]:
    normal=P/Amid+M*6/I;shear=1.5*V/(t*8)
    links.append(dict(stage=stage,axialEnd=P/Aend,bendingCenter=M*6/I,
                      shear=shear,combinedCenter=normal,SF=47/normal,
                      vonMisesIllustrative=sqrt(normal**2+3*shear**2)))
E=1500.;Iw8=8*t**3/12;Iw12=12*t**3/12
buckling=dict(E=E,L=L,K=1,Iwidth8=Iw8,Iwidth12=Iw12,
              PcrWidth8=pi*pi*E*Iw8/L**2,PcrWidth12=pi*pi*E*Iw12/L**2)
buckling['SFwidth8']=buckling['PcrWidth8']/35.4
buckling['SFwidth12']=buckling['PcrWidth12']/35.4
root=3-1.22687*.5
shafts=[]
for name,M in [('J3',243),('J4',212),('J12/J13',130),('J1/J2',220),('J14/J15',117)]:
    smooth=32*M/(pi*3**3); core=32*M/(pi*root**3)
    shafts.append(dict(joint=name,M=M,smoothSigma=smooth,smoothSF=240/smooth,
                       assumedThreadRoot=root,coreSigma=core,coreSF=240/core))
T=709.3;friction_report=141.;Tfr=T+friction_report
stall48,stall6=9.4*KGFCM,11*KGFCM
torque=dict(staticNmm=T,staticKgfCm=T/KGFCM,withFrictionNmm=Tfr,
            withFrictionKgfCm=Tfr/KGFCM,staticStallRatio48=stall48/T,
            staticStallRatio6=stall6/T,frictionStallRatio48=stall48/Tfr,
            frictionStallRatio6=stall6/Tfr,assistToHalfStall6=Tfr-.5*stall6,
            assistToHalfStall48=Tfr-.5*stall48)
hornF=709/(2*15)
horn=dict(FperScrew=hornF,shankArea=pi*2**2/4,threadTensileArea=2.07,
          shankShear=hornF/(pi*2**2/4),threadAreaShear=hornF/2.07,
          shankSF=120/(hornF/(pi*2**2/4)),threadAreaSF=120/(hornF/2.07),
          servoShaftShear=16*709/(pi*5.8**3),
          crossbarStrongSigma224=224*4/(4*8**3/12),
          crossbarWeakSigma224=224*2/(8*4**3/12))
th=radians(6.32);ph=acos((L/2*cos(th)-x0)/A);phiPrime=L*sin(th)/(2*A*sin(ph))
topSlope=(L*sin(th)/__import__('math').tan(ph)+n*L*cos(th))/2
payload=dict(topDyDpsiMmPerRad=topSlope,extraTorquePer10gNmm=.01*9.81*topSlope,
             additionalMassToStall48G=(stall48-T)/1.76,additionalMassToStall6G=(stall6-T)/1.76)
springWork=sum((rows[i][4]+rows[i+1][4])/2*(radians(rows[i+1][0]-rows[i][0])) for i in range(len(rows)-1))/1000
energy=dict(fromRoundedTorqueTableJ=springWork,fromRoundedCGJ=.6959*9.81*(.213-.063))
result=dict(date='2026-10-16',source=str(source),sourceSha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            status='report inputs accepted; no independent STEP/FBD verification',geometry=geometry,
            DOF=3*(12-1)-2*15-2,massSumRoundedG=sum(mass_rows),massReportG=695.9,
            sections=dict(Aend=Aend,Amid=Amid,I=I),links=links,buckling=buckling,shafts=shafts,
            torque=torque,horn=horn,payload=payload,energy=energy,
            materialUpgradeUsingReportStress=dict(steel88SF=640/91.6,stainlessA270SF=450/91.6),
            beamModelExample=dict(F=21.,span=92.6,UDLmaxM=21*92.6/8,
                                  centerPointMaxM=21*92.6/4,
                                  centerPointSmoothSigma=32*(21*92.6/4)/(pi*3**3)),
            tipping=dict(sideDeg=degrees(atan((33-.4)/213)),depthDeg=degrees(atan((46-4)/213))))
Path(__file__).with_name('values.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result,ensure_ascii=False,indent=2))
