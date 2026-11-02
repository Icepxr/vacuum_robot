// Separate teaching model: no writes to firmware or the production simulator.
import {LIFT_DEFAULTS, TH0, pose, buildMassModel, partMass} from './lift.mjs';
export const P = {...LIFT_DEFAULTS};
export const COLORS = {top:'#bd4d22',movingPrint:'#2879a7',servo:'#7955b6',base:'#647568',all:'#172a38'};
export const NAMES = {top:'ชุดบน',movingPrint:'ชิ้นพิมพ์เคลื่อนที่',servo:'เซอร์โวยก',base:'ฐานอยู่กับที่',all:'รวมชุดเสา'};
export function model(parts, theta, ff6Moving = true) {
  const items = buildMassModel(parts), q = pose(theta,P), ref = pose(TH0,P), rad = Math.PI/180;
  const prints = items.filter(i=>i.grp!=='top'&&i.grp!=='base'&&!i.servo);
  const scale = 249.65/prints.reduce((s,i)=>s+partMass(i,P),0);
  const baseOld = items.filter(i=>i.grp==='base').reduce((s,i)=>s+partMass(i,P),0);
  const topOld = items.filter(i=>i.grp==='top').reduce((s,i)=>s+partMass(i,P),0);
  const topMass = ff6Moving?300.36:167.82;
  const bpPrime = P.L*Math.sin(theta*rad)/(2*Math.tan(q.ph*rad));
  const stackPrime = P.n*P.L*Math.cos(theta*rad), topPrime=2*bpPrime+stackPrime;
  const rows = items.map(i=>{
    const group=i.servo?'servo':i.grp==='top'?'top':i.grp==='base'?'base':'movingPrint';
    // Top row masses are proxy allocations for tracing the old CAD template only.
    const m=group==='servo'?55:partMass(i,P)*(group==='top'?topMass/topOld:group==='base'?91.12/baseOld:scale);
    let y, slope;
    if(i.grp==='top'){y=q.yTop+i.dyTop;slope=topPrime/2;}
    else if(i.grp==='base'){y=i.com[1];slope=0;}
    else if(i.grp==='armBot'){y=P.yBot+i.frac*(q.yBp-P.yBot);slope=i.frac*bpPrime/2;}
    else if(i.grp==='stack'){y=q.yBp+i.frac*(q.yTp-q.yBp);slope=(bpPrime+i.frac*stackPrime)/2;}
    else {y=q.yTop-i.frac*(q.yTop-q.yTp);slope=(topPrime-i.frac*bpPrime)/2;}
    return {...i,group,m,y,slope,my:m*y,referenceY:i.com[1],topProxy:group==='top'};
  });
  const groups={};
  for(const group of ['top','movingPrint','servo','base','all']) {
    const selected=rows.filter(r=>group==='all'||r.group===group);
    const mass=selected.reduce((s,r)=>s+r.m,0),moment=selected.reduce((s,r)=>s+r.my,0);
    groups[group]={mass,y:moment/mass,moment,slope:selected.reduce((s,r)=>s+r.m*r.slope,0)/mass};
  }
  return {rows,groups,q,ref,scale,bpPrime,stackPrime,topPrime};
}
