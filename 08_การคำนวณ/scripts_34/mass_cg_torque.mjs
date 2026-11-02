import fs from 'node:fs';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import * as lift from '../../motion-simulator/js/lift.mjs';

// Standalone estimate: preserve production masses, geometry, firmware and UI.
const p={...lift.LIFT_DEFAULTS},rad=Math.PI/180;
const parts=JSON.parse(fs.readFileSync(new URL('../../motion-simulator/assets/arm-parts.json',import.meta.url)));
const items=lift.buildMassModel(parts),isPrint=i=>i.grp!=='top'&&i.grp!=='base'&&!i.servo;
const oldPrint=items.filter(isPrint).reduce((s,i)=>s+lift.partMass(i,p),0);
const oldBase=items.filter(i=>i.grp==='base').reduce((s,i)=>s+lift.partMass(i,p),0);
const oldTop=items.filter(i=>i.grp==='top').reduce((s,i)=>s+lift.partMass(i,p),0);
const printScale=249.65/oldPrint,baseScale=91.12/oldBase;

export function state(th,mTop=300.36){
  const q=lift.pose(th,p),phi=q.ph*rad;
  const bpPrime=p.L*Math.sin(th*rad)/(2*Math.tan(phi));
  const stackPrime=p.n*p.L*Math.cos(th*rad),topPrime=2*bpPrime+stackPrime;
  const groups={top:{m:mTop,mx:0,my:0,mz:0,tau:0},movingPrint:{m:0,mx:0,my:0,mz:0,tau:0},servo:{m:0,mx:0,my:0,mz:0,tau:0},base:{m:0,mx:0,my:0,mz:0,tau:0}};
  let topOffset=0,topX=0,topZ=0;
  for(const it of items){
    const oldM=lift.partMass(it,p);
    if(it.grp==='top'){topOffset+=oldM*it.dyTop;topX+=oldM*it.com[0];topZ+=oldM*it.com[2];continue;}
    let y,yp;
    if(it.grp==='base'){y=it.com[1];yp=0;}
    else if(it.grp==='armBot'){y=p.yBot+it.frac*(q.yBp-p.yBot);yp=it.frac*bpPrime;}
    else if(it.grp==='stack'){y=q.yBp+it.frac*(q.yTp-q.yBp);yp=bpPrime+it.frac*stackPrime;}
    else {y=q.yTop-it.frac*(q.yTop-q.yTp);yp=topPrime-it.frac*bpPrime;}
    const group=it.servo?'servo':it.grp==='base'?'base':'movingPrint';
    const m=it.servo?55:oldM*(group==='base'?baseScale:printScale),g=groups[group];
    g.m+=m;g.mx+=m*it.com[0];g.my+=m*y;g.mz+=m*it.com[2];
    g.tau+=m/1000*9.81*yp/2/98.0665;
  }
  // Top CG template retains the original CAD group's centroid for all top masses.
  // This does not establish separate camera, servo and FF6 physical CGs.
  const tg=groups.top;
  tg.mx=mTop*topX/oldTop;tg.my=mTop*(q.yTop+topOffset/oldTop);tg.mz=mTop*topZ/oldTop;
  tg.tau=mTop/1000*9.81*topPrime/2/98.0665;
  for(const g of Object.values(groups)){g.cg={x:g.mx/g.m,y:g.my/g.m,z:g.mz/g.m};g.dyDpsiMmPerRad=g.tau*98.0665/(g.m/1000*9.81);}
  const sum=key=>Object.values(groups).reduce((s,g)=>s+g[key],0),m=sum('m');
  const tau=sum('tau');
  return {theta:th,physicalServoDeltaFromReference:2*(th-20.25),H:q.H,hMast:q.total,groups,mass:m,cg:{x:sum('mx')/m,y:sum('my')/m,z:sum('mz')/m},tauIdealKgfCm:tau,tauEta065:tau/.65,stallRatio:11/tau,eta065StallRatio:11/(tau/.65)};
}

// Independent check: derivative of M*y_CG is the aggregate virtual-work torque.
for(const th of [20.25,30.25,40.25,50.25,lift.TH0]){
  const d=.001,a=state(th-d),b=state(th+d),s=state(th);
  const numeric=(b.mass*b.cg.y-a.mass*a.cg.y)/1000*9.81/(2*d*rad)/2/98.0665;
  assert.ok(Math.abs(numeric-s.tauIdealKgfCm)<1e-6);
  assert.ok(Math.abs(s.mass-696.13)<1e-8);
}
const ref=state(20.25),final=state(50.25);
const result={date:'2026-10-13',status:'user-confirmed aggregate masses; CAD distribution estimate; FF6 location pending',p,
  massEvidence:'7 user-attached slicer screenshots; Model Filament only; source-images/manifest.json',
  printedTotalG:523.13,hardwareReferenceG:63+55+55,
  geometryOrigin:'CAD model base; positive CAD y is vertical; not floor coordinates',
  calibration:'UI 0–60 degrees uncalibrated. Reference theta 20.25 is an assumption, not a measured zero.',
  masses:{topG:300.36,movingPrintG:249.65,liftServoG:55,baseG:91.12},oldPrintG:oldPrint,oldBaseG:oldBase,printScale,baseScale,
  rows:[20.25,30.25,40.25,50.25,lift.TH0].map(th=>state(th)),
  alternateFF6Fixed:state(20.25,300.36-132.54),
  energy20p25to50p25J:(final.mass*final.cg.y-ref.mass*ref.cg.y)/1000/1000*9.81,
  noteAlternate:'FF6 mass 132.54 is excluded from the mast in alternate case; its chassis CG has not been assigned.'};
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  fs.writeFileSync(new URL('./values.json',import.meta.url),JSON.stringify(result,null,2));
  textSummary();
}
function textSummary(){console.log(JSON.stringify({oldPrintG:oldPrint,printScale,reference:ref,rows:result.rows.map(s=>({theta:s.theta,hMast:s.hMast,cgY:s.cg.y,tau:s.tauIdealKgfCm})),alternate:result.alternateFF6Fixed,energy:result.energy20p25to50p25J,checks:'analytic vs mass-CG derivative passed 5 angles'},null,2));}
