import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {AIR_DEFAULTS, solveOperatingPoint, systemDp} from '../js/airflow.mjs';
const cad = JSON.parse(readFileSync(new URL('../assets/airpath-assam3.json', import.meta.url)));
const near = (actual, expected, tolerance = .02) => assert.ok(Math.abs(actual-expected) < tolerance, `${actual} ≈ ${expected}`);
// Measure directly from the exported section lines, independently of metadata.
function hits(section, axis, coordinate) {
  const output=[];
  for (const line of section.contours) for (let i=1;i<line.length;i++) {
    const a=line[i-1], b=line[i], da=a[axis]-coordinate, db=b[axis]-coordinate;
    if (da*db < 0 || (da===0 && db!==0)) {
      const t=da/(da-db);output.push(a[1-axis]+t*(b[1-axis]-a[1-axis]));
    }
  }
  return output.sort((a,b)=>a-b);
}
function span(values, inside) { return Math.min(...values.filter(v=>v>inside))-Math.max(...values.filter(v=>v<inside)); }
test('Assam3 sections retain source coordinates and provenance',()=>{
  assert.equal(cad.triangleCount,199214);assert.match(cad.sha256,/^[a-f0-9]{64}$/);
  assert.equal(cad.side.positionMm,15.4);assert.equal(cad.top.positionMm,65);
  for(const [i,p] of cad.path3dMm.entries()) {
    assert.deepEqual(cad.paths.side.pts[i],[p[0],p[2]]);
    assert.deepEqual(cad.paths.top.pts[i],[p[0],p[1]]);
  }
});
test('STL section lines reproduce channel, bin and blower dimensions',()=>{
  near(span(hits(cad.cross.channel,1,65),15.4),cad.profile.chWidMm);
  near(span(hits(cad.cross.channel,0,15.4),65),cad.profile.chHgtMm);
  near(span(hits(cad.cross.bin,1,65),15.4),cad.profile.bayWidMm);
  const binFloor=Math.max(...hits(cad.cross.bin,0,15.4).filter(z=>z<65));
  const roof=Math.min(...hits(cad.cross.channel,0,15.4).filter(z=>z>65));
  near(roof-binFloor,cad.profile.bayHgtMm);
  near(span(hits(cad.cross.hole,0,0),15.4),cad.profile.holeDiaMm);
});
test('Latest reference areas give pressure balance and the updated bin velocity',()=>{
  const latest=solveOperatingPoint(cad.profile), old=solveOperatingPoint();
  near(latest.geometry.aBay*1e6,3600,.001);
  near(latest.v.bay,4.42559,.0001); // AVC U curve, filter = 0; replaces borrowed-Delta result.
  near(latest.dpFan,systemDp(latest.q,latest.params),1e-8);
  assert.ok(latest.v.bay>old.v.bay);
  assert.equal(AIR_DEFAULTS.bayWidMm,84.9);assert.equal(AIR_DEFAULTS.bayHgtMm,50);
  assert.throws(()=>solveOperatingPoint({...cad.profile,bayWidMm:0}),/bayWidMm/);
  assert.throws(()=>solveOperatingPoint({...cad.profile,bayHgtMm:NaN}),/bayHgtMm/);
});
