import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {cadSpriteRect} from '../js/motion-cad.mjs';
const asset = name => JSON.parse(readFileSync(new URL(`../assets/${name}.json`,import.meta.url)));
const cad = asset('motion-assam3');
const near = (a,b) => assert.ok(Math.abs(a-b)<1e-7,`${a} ≈ ${b}`);
test('Drive and airflow views reference the same Assam3 source',()=>{
  assert.equal(cad.sha256,asset('airpath-assam3').sha256);
  assert.equal(cad.triangleCount,199214); assert.equal(cad.forwardAxis,'+x');
  const tyres=asset('robot-parts').filter(p=>p.cat==='tyre');
  near(cad.axleMidpointMm[0],tyres.reduce((s,p)=>s+p.com_mm[0]/2,0));
  near(cad.axleMidpointMm[1],tyres.reduce((s,p)=>s+p.com_mm[1]/2,0));
});
test('CAD image registration keeps the axle at C at every display scale',()=>{
  for (const scale of [288,576,1152]) {
    const rect=cadSpriteRect(cad,scale), [[xmin,ymin],[xmax,ymax]]=cad.topBoundsMm;
    const [axleX,axleY]=cad.axleMidpointMm;
    // Position of C reconstructed from its fraction across the actual raster.
    near(rect.x+(axleX-xmin)/(xmax-xmin)*rect.width,0);
    near(rect.y+(ymax-axleY)/(ymax-ymin)*rect.height,0);
    near(rect.width/scale,(xmax-xmin)/1000);
    near(rect.height/scale,(ymax-ymin)/1000);
    assert.ok(rect.x<0 && rect.x+rect.width>0);
    assert.ok(rect.x+rect.width>Math.abs(rect.x)); // Longer nose is forward (+x).
  }
  assert.throws(()=>cadSpriteRect(cad,0),/CAD/);
});
