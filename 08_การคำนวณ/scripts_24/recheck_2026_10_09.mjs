// Independent analytic derivative, work-energy and global equilibrium audit.
// Does not modify the production model or firmware.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import { LIFT_DEFAULTS as P0, TH0, buildMassModel, partMass, pose, thetaMin,
  servoTorque, potential, statics, cog, gearCheck, KGFCM } from '../../motion-simulator/js/lift.mjs';

const items = buildMassModel(JSON.parse(fs.readFileSync(new URL('../../motion-simulator/assets/arm-parts.json', import.meta.url))));
const rad = Math.PI / 180;
const angles = [thetaMin(P0), 20.25, 30, 45, 60, TH0];
const close = (a, b, tol, label) => assert.ok(Math.abs(a-b) <= tol, `${label}: ${a} vs ${b}`);
const rows = [], checks = { geometry: 0, analyticTorque: 0, equilibrium: 0, gear: 0, mass: 0 };

function analytic(th, p) {
  const t = th * rad, c = (p.L * Math.cos(t) / 2 - p.x0) / p.A;
  assert.ok(Math.abs(c) < 1, 'geometry must have a real, nonsingular closure');
  const ph = Math.acos(c), b = p.A * Math.sin(ph), stack = p.n * p.L * Math.sin(t);
  const bp = p.L * Math.sin(t) / (2 * Math.tan(ph)); // dyBp/dθ from implicit closure
  const sp = p.n * p.L * Math.cos(t), topPrime = 2*bp + sp;
  let dU = p.mTop / 1000 * 9.81 * topPrime;
  let moving = 0, base = 0, massMoment = 0;
  for (const it of items) {
    const m = partMass(it, p);
    if (it.grp === 'top') continue;
    if (it.grp === 'base') { base += m; continue; }
    moving += m;
    const dy = it.grp === 'armBot' ? it.frac*bp : it.grp === 'armTop' ? topPrime-it.frac*bp : bp+it.frac*sp;
    dU += m/1000*9.81*dy;
    const y = it.grp === 'armBot' ? p.yBot+it.frac*b : it.grp === 'armTop' ? p.yBot+2*b+stack-it.frac*b : p.yBot+b+it.frac*stack;
    // The statics solver spreads stack mass uniformly, with servo at the middle-layer center.
    const ys = it.grp === 'stack' ? p.yBot+b+(it.servo ? (Math.floor(p.n/2)+.5)*stack/p.n : stack/2) : y;
    massMoment += m/1000*(ys-p.yBot);
  }
  return { phi: ph/rad, H: 2*b+stack, Hprime: topPrime, tau: dU/(2*p.eta), moving, base, massMoment };
}

for (const th of angles) {
  const q = pose(th,P0), a = analytic(th,P0), cg = cog(th,items,P0);
  close(q.H,a.H,1e-9,'height closure'); close(q.ph,a.phi,1e-9,'phi closure');
  close(q.xPin,P0.L/2*Math.cos(th*rad),1e-9,'horizontal pin closure'); checks.geometry++;
  close(cg.m,a.base+a.moving+P0.mTop,1e-9,'mass budget'); checks.mass++;
  for (const eta of [1,.65,.8]) for (const mTop of [95,305.8,400]) {
    const p = {...P0,eta,mTop}, exact = analytic(th,p).tau, numeric = servoTorque(th,items,p);
    close(numeric,exact,Math.abs(exact)*1e-6,'analytic virtual work torque'); checks.analyticTorque++;
  }
  const s0 = statics(th,items,P0), numeric = servoTorque(th,items,P0);
  const baseLeft = [];
  for (const ax of [-3,0,3]) for (const ex of [-10,0,10]) {
    const s = statics(th,items,P0,{ax,ex}), base = s.joints.filter(j=>j.name.startsWith('หมุดฐาน'));
    const massKg = (a.moving+P0.mTop)/1000;
    close(base.reduce((sum,j)=>sum+j.Fx,0),massKg*ax,1e-8,'global Fx');
    close(base.reduce((sum,j)=>sum+j.Fy,0),massKg*9.81,1e-8,'global Fy');
    const moment = base.reduce((sum,j)=>sum+j.px*j.Fy,0) + ax*(a.massMoment+P0.mTop/1000*(q.yTop+30-P0.yBot)) - ex*P0.mTop/1000*9.81;
    close(moment,0,1e-7,'global moment about base'); checks.equilibrium++;
    for (const share of [1,2]) for (const ft of [s.FtBot,s.FtTop]) {
      const p = {...P0,gearShare:share}, g = gearCheck(ft,p), pair = Math.abs(ft)*share/p.gearPairs;
      close(g.F,pair,1e-10,'per-pair force'); close(g.Fn,Math.hypot(g.F,g.Fr),1e-10,'tooth force vector');
      close(g.sL*p.gearB*p.gearM*.296,pair,1e-10,'Lewis load recovery'); checks.gear++;
    }
    if (ex===0 && ax===3) {
      const j = base.find(j=>j.name.endsWith('L'));
      baseLeft.push({ Fx:j.Fx,Fy:j.Fy,Fr:s.FrBot,Fxy:Math.hypot(j.Fx,j.Fy),Flegacy:j.F,
        FsignedCandidates:[Math.hypot(j.Fx+s.FrBot,j.Fy),Math.hypot(j.Fx-s.FrBot,j.Fy)] });
    }
  }
  rows.push({th,phi:a.phi,H:a.H,Hprime:a.Hprime,tauAnalyticKgfcm:a.tau/KGFCM,
    tauFiniteKgfcm:numeric/KGFCM,tauStaticsKgfcm:s0.tau/KGFCM,
    staticsVsVirtualPercent:100*(s0.tau-numeric)/numeric,baseLeft:baseLeft[0]});
}

// Check net work independently by integrating τ dψ, where dψ=2 dθ in radians.
const lo=angles[0],hi=TH0,N=4000,h=(hi-lo)/N;
let sum=0;
for(let i=0;i<=N;i++) sum+=(i===0||i===N?1:i%2?4:2)*servoTorque(lo+i*h,items,P0);
const integratedWorkNmm = sum*h/3*rad*2;
const potentialChangeNmm = potential(hi,items,P0)-potential(lo,items,P0);
close(integratedWorkNmm,potentialChangeNmm,.001,'work-energy integral');
const report={date:'2026-10-09',status:'software/model audit; not physical validation',checks,rows,
  work:{integratedWorkNmm,potentialChangeNmm},
  unresolved:['Legacy base/platform F adds Fr by RSS after solving Fx/Fy; spur-gear radial force is in the same plane. This is not a verified bearing reaction.',
    'Statics spreads stack mass uniformly; virtual work uses individual CAD centroid fractions.',
    'Equal two-plane sharing, material proxies, nominal clearances, efficiency and pulse calibration remain unmeasured.']};
fs.writeFileSync(new URL('./recheck_2026_10_09.json',import.meta.url),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report,null,2));
