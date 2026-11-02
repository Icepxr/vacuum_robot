import fs from 'node:fs';
import * as lift from '../../motion-simulator/js/lift.mjs';
const p={...lift.LIFT_DEFAULTS};
const parts=JSON.parse(fs.readFileSync(new URL('../../motion-simulator/assets/arm-parts.json',import.meta.url)));
const items=lift.buildMassModel(parts),rad=Math.PI/180;
const rows=[lift.thetaMin(p),20.25,45,lift.TH0].map(theta=>{
  const q=lift.pose(theta,p),cg=lift.cog(theta,items,p);
  const hprime=p.L*Math.sin(theta*rad)/Math.tan(q.ph*rad)+p.n*p.L*Math.cos(theta*rad);
  const tau=lift.servoTorque(theta,items,p)/lift.KGFCM;
  const topAnalytic=p.mTop/1000*9.81*hprime/(2*98.0665);
  const topNumeric=(lift.servoTorque(theta,items,p)-lift.servoTorque(theta,items,p,0))/lift.KGFCM;
  if(Math.abs(topAnalytic-topNumeric)>1e-5) throw new Error('Analytic geometry derivative disagrees with virtual-work top torque');
  return {...q,CG:cg.y,mass:cg.m,hprime,topTorque:p.mTop/1000*9.81*hprime/(2*98.0665),totalTorque:tau,
    eta065Torque:tau/.65,stallRatio:11/tau,eta065StallRatio:11/(tau/.65)};
});
const result={date:'2026-10-13',status:'teaching estimates; no hardware or firmware changes',p,rows,
  deltaServoDeg:2*(lift.TH0-20.25),deltaPotentialJ:(lift.potential(lift.TH0,items,p)-lift.potential(20.25,items,p))/1000};
fs.writeFileSync(new URL('./values.json',import.meta.url),JSON.stringify(result,null,2));
console.log(JSON.stringify({rows:rows.map(q=>({theta:q.th,total:q.total,torque:q.totalTorque})),deltaServoDeg:result.deltaServoDeg,deltaPotentialJ:result.deltaPotentialJ}));
