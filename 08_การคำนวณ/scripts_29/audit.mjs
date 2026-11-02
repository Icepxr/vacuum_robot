import fs from 'node:fs';
import assert from 'node:assert/strict';
import * as lift from '../../motion-simulator/js/lift.mjs';
import * as power from '../../motion-simulator/js/power.mjs';
import {systemCurve,solveOperatingPoint} from '../../motion-simulator/js/airflow.mjs';
const parts=JSON.parse(fs.readFileSync(new URL('../../motion-simulator/assets/arm-parts.json',import.meta.url)));
const items=lift.buildMassModel(parts),p={...lift.LIFT_DEFAULTS};
// Independent FBD variant: insert separating radial components into the matrix,
// with magnitude |Ft|tan(alpha), then solve again. Production model is untouched.
let src=fs.readFileSync(new URL('../../motion-simulator/js/lift.mjs',import.meta.url),'utf8');
src=src.replace('const x = solveLinear(A, rhs), tanA = Math.tan((p.alpha ?? 20) * D2R);',
`const first=solveLinear(A,rhs), tanA=Math.tan((p.alpha??20)*D2R);
 for(const [prefix,c,y] of [['armB',gb,yb],['armT',gt,ytop]]) {
   const k=Math.sign(first[c])*tanA;
   add(prefix+'R',c,k,0,0,y,1); add(prefix+'L',c,k,0,0,y,-1);
 }
 const x=solveLinear(A,rhs);
 if(Math.abs(x[gb]-first[gb])>1e-8||Math.abs(x[gt]-first[gt])>1e-8) throw new Error('radial sign assumption must be re-solved');`);
src=src.replace("if (j.name.startsWith('หมุดฐาน')) F = Math.hypot(F, frB); if (j.name.startsWith('แท่น')) F = Math.hypot(F, frT);",'// All components are now in the solved Fx/Fy vector.');
const corrected=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const close=(a,b)=>assert.ok(Math.abs(a-b)<1e-7,`${a} != ${b}`);
const rows=[];
for(const th of [lift.thetaMin(p),20.25,30,45,60,lift.TH0]) {
  const old=lift.statics(th,items,p,{ax:3,ex:0}),st=corrected.statics(th,items,p,{ax:3,ex:0});
  close(old.tau,st.tau);close(old.FtBot,st.FtBot);close(old.FtTop,st.FtTop);
  for(const j of st.joints) {
    const o=old.joints.find(x=>x.name===j.name);
    const change=j.name==='หมุดฐาน L'?old.FrBot:j.name==='หมุดฐาน R'?-old.FrBot:j.name==='แท่น L'?-old.FrTop:j.name==='แท่น R'?old.FrTop:0;
    close(j.Fx,o.Fx+change);close(j.Fy,o.Fy);close(j.F,Math.hypot(j.Fx,j.Fy));
  }
  const q=lift.pose(th,p),c=lift.cog(th,items,p),s=corrected.statics(th,items,p);
  rows.push({th,H:q.H,total:q.total,phi:q.ph,psi:lift.degFromTheta(th,p),pulse:lift.usFromDeg(lift.degFromTheta(th,p),p),
    tau:lift.servoTorque(th,items,p)/lift.KGFCM,tauTop:(lift.servoTorque(th,items,p)-lift.servoTorque(th,items,p,0))/lift.KGFCM,
    cg:c.y,mass:c.m,loadedBase:st.joints.filter(x=>x.name.startsWith('หมุดฐาน')),gravityJoints:s.joints,
    link:s.links.reduce((a,b)=>a.M>b.M?a:b)});
}
const modes=Object.keys(power.MODES).map(id=>({id,name:power.MODES[id].name,...power.modePower(id)}));
const cycle=power.cycleEnergy(power.SCENARIOS.race.steps),peak=power.peakCheck(),battery=power.BATTERY_DEFAULTS;
const work=(lift.potential(lift.TH0,items,p)-lift.potential(20.25,items,p))/1000;
const result={date:'2026-10-12',scope:'standalone report calculation; no production or firmware changes',p,rows,modes,cycle,peak,battery,work,
 usableWh:battery.capacityWh*battery.usableFactor,cycles:battery.capacityWh*battery.usableFactor/cycle.wh};
const airParams={edgeFrontMm:8.16,edgeRearMm:27.16,bayWidMm:80,bayHgtMm:45,holeDiaMm:79.95};
result.air={point:solveOperatingPoint(airParams),curve:systemCurve(airParams,240)};
close(result.air.point.dpFan,168.835452472994); // rounded published reference within sub-micro Pa
fs.writeFileSync(new URL('./values.json',import.meta.url),JSON.stringify(result,null,2));
console.log(JSON.stringify({radialFBD:'6 angles passed vector and equilibrium-solver comparisons',work,cycle,peak:peak.rails.map(r=>({name:r.rail.name,I:r.amps,margin:1-r.ratio})),
  collect:modes.find(x=>x.id==='collect').pIn,cycles:result.cycles,baseAtSTL:rows.at(-1).loadedBase},null,2));
