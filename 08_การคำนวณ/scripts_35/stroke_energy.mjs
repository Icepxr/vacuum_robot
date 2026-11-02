import fs from 'node:fs';
import assert from 'node:assert/strict';
import {state} from '../scripts_34/mass_cg_torque.mjs';
const rad=Math.PI/180,kgfcm=.0980665,theta0=20.25,theta1=50.25,stallReference=11;
const cases=[];
for(const [id,description,mTop] of [['A','FF6 lifted with camera',300.36],['B','FF6 fixed to chassis, excluded from mast',167.82]]){
  const rows=Array.from({length:7},(_,i)=>{
    const psi=i*10,s=state(theta0+psi/2,mTop);
    return {physicalServoDeltaAssumedDeg:psi,theta:s.theta,H:s.H,hMast:s.hMast,cgY:s.cg.y,
      tauIdealKgfCm:s.tauIdealKgfCm,tauEta08:s.tauIdealKgfCm/.8,tauEta065:s.tauIdealKgfCm/.65,
      stallRatioIdeal:stallReference/s.tauIdealKgfCm,stallRatioEta065:stallReference/(s.tauIdealKgfCm/.65)};
  });
  const first=state(theta0,mTop),last=state(theta1,mTop);
  const du=(last.mass*last.cg.y-first.mass*first.cg.y)*9.81/1e6;
  const N=200,h=(theta1-theta0)*rad/N;
  let integral=0,previous=Infinity,max={tau:-Infinity};
  for(let i=0;i<=N;i++){
    const th=theta0+(theta1-theta0)*i/N,s=state(th,mTop),tau=s.tauIdealKgfCm;
    assert.ok(tau<=previous+1e-10,'torque must decrease in this assumed stroke');previous=tau;
    if(tau>max.tau)max={theta:th,tau};
    integral+=(i===0||i===N?1:i%2?4:2)*tau*kgfcm*2;
  }
  integral*=h/3;
  assert.ok(Math.abs(integral-du)<1e-7,'virtual work integral must equal potential difference');
  cases.push({id,description,mTopG:mTop,massMastG:first.mass,rows,
    deltaCgY:last.cg.y-first.cg.y,deltaHMast:last.hMast-first.hMast,max,
    energyIdealJ:du,integralJ:integral,energyMechInputEta08J:du/.8,energyMechInputEta065J:du/.65,
    averageTorqueKgfCm:du/((theta1-theta0)*rad*2)/kgfcm,
    sensitivity:[1,.8,.65].map(eta=>({eta,requiredKgfCm:max.tau/eta,ratioToStall:stallReference/(max.tau/eta),requiredForHypotheticalSF15:1.5*max.tau/eta}))});
}
const result={date:'2026-10-13',assumptions:{theta0,theta1,physicalServoDeltaDeg:60,geometryOrigin:'CAD model base, positive y vertical',
  uiCalibration:'unmeasured; this is an assumed physical stroke, not verified UI 0–60',FF6Location:'unresolved, both cases retained',
  loading:'quasistatic raising; no angular acceleration or measured friction',eta:'1/.8/.65 hypothetical mechanical efficiencies during raising',
  torqueCapacity:'11 kgf.cm is catalog stall reference, not continuous rated torque'},cases,
  checks:'analytic torque vs CG derivative: 5 angles from imported script; Simpson work integral and monotonic torque: 201 samples per case'};
fs.writeFileSync(new URL('./values.json',import.meta.url),JSON.stringify(result,null,2));
console.log(JSON.stringify(result,null,2));
