import {model,P,NAMES,COLORS} from './cg-explainer-model.mjs';
const $=id=>document.getElementById(id),NS='http://www.w3.org/2000/svg';
const fmt=(x,n=3)=>Number(x).toLocaleString('en-US',{minimumFractionDigits:n,maximumFractionDigits:n});
let data,parts,current,scope='all',selected=7,theta=20.25;
function el(tag,attrs,parent,text){const n=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);if(text!=null)n.textContent=text;parent.append(n);return n;}
function line(svg,x1,y1,x2,y2,color,width=1,dash=''){return el('line',{x1,y1,x2,y2,stroke:color,'stroke-width':width,'stroke-dasharray':dash},svg);}
function mark(svg,x,y,color,r=6){el('circle',{cx:x,cy:y,r,fill:'white',stroke:color,'stroke-width':2},svg);line(svg,x-r-3,y,x+r+3,y,color,1.3);line(svg,x,y-r-3,x,y+r+3,color,1.3);}
function text(svg,x,y,s,color='#53676e',size=13){return el('text',{x,y,fill:color,'font-size':size,'font-family':'Thonburi,Tahoma,sans-serif'},svg,s);}
function renderCad(){
  const svg=$('cad'),view=data.views[$('view').value],axis=$('view').value==='front'?0:2,meta=data.parts.find(i=>i.idx===selected);
  svg.replaceChildren();let vb=[0,0,view.width,view.height];
  const X=x=>(x-view.left)*view.pxPerMm,Y=y=>(view.top-y)*view.pxPerMm;
  if($('zoom').checked){const w=Math.max(meta.extent_mm[axis]+24,50)*3,h=Math.max(meta.extent_mm[1]+30,65)*3;vb=[X(meta.center_mm[axis])-w/2,Y(meta.center_mm[1])-h/2,w,h];}
  svg.setAttribute('viewBox',vb.join(' '));
  el('image',{href:`assets/${view.image}`,x:0,y:0,width:view.width,height:view.height},svg);
  const worldUnit=vb[3]/580;
  if($('all-points').checked)for(const r of current.rows.filter(i=>scope==='all'||i.group===scope)){
    const c=el('circle',{cx:X(r.com[axis]),cy:Y(r.referenceY),r:4*worldUnit,fill:COLORS[r.group],opacity:.8,'data-part':r.idx},svg);c.addEventListener('click',()=>pick(r.idx));
  }
  const cx=meta.center_mm[axis],cy=meta.center_mm[1],w=meta.extent_mm[axis],h=meta.extent_mm[1];
  el('rect',{x:X(cx-w/2),y:Y(cy+h/2),width:w*3,height:h*3,fill:'#ffc964','fill-opacity':.12,stroke:'#b87c18','stroke-width':1.7*worldUnit,'stroke-dasharray':`${5*worldUnit} ${3*worldUnit}`},svg);
  el('rect',{x:X(cx)-4*worldUnit,y:Y(cy)-4*worldUnit,width:8*worldUnit,height:8*worldUnit,fill:'#ffd36d',stroke:'#a07024','stroke-width':worldUnit},svg);
  mark(svg,X(meta.com_mm[axis]),Y(meta.com_mm[1]),'#bb4336',6*worldUnit);
  if(!$('zoom').checked){text(svg,14,40,`#${selected} · y ${fmt(meta.com_mm[1],2)} mm`,'#9d3c30',15*worldUnit);line(svg,0,Y(0),view.width,Y(0),'#657c6a',worldUnit);text(svg,14,Y(0)-8,'ฐาน CAD · y = 0','#476d58',12*worldUnit);}
}
function renderMechanism(){
  const svg=$('mechanism'),q=current.q;svgFix(svg);
  const X=x=>230+x,Y=y=>600-y,rad=Math.PI/180;
  for(let y=0;y<=450;y+=50){line(svg,60,Y(y),580,Y(y),'#e2e8e2');text(svg,12,Y(y)+4,`${y} mm`,'#7a8a8d',11);}
  line(svg,60,Y(0),580,Y(0),'#879d8e',2);text(svg,130,626,'y = 0 · ฐานพิกัด CAD', '#526e5f',12);
  el('rect',{x:X(-33),y:Y(P.yBot),width:66,height:P.yBot,rx:3,fill:'#d5ded2',stroke:'#8b9d85'},svg);
  const link=(a,b,color='#a2b7bd',width=7)=>line(svg,X(a[0]),Y(a[1]),X(b[0]),Y(b[1]),color,width);
  for(const y of [P.yBot,q.yTop])for(const sign of [-1,1]){el('circle',{cx:X(sign*P.x0),cy:Y(y),r:10,fill:'#c6d5dc',stroke:'#75949f'},svg);link([sign*P.x0,y],[sign*q.xPin,y===P.yBot?q.yBp:q.yTp]);}
  const stage=P.L*Math.sin(theta*rad);
  for(let k=0;k<3;k++){const y0=q.yBp+k*stage,y1=y0+stage;link([-q.xPin,y0],[q.xPin,y1]);link([q.xPin,y0],[-q.xPin,y1]);el('circle',{cx:X(0),cy:Y((y0+y1)/2),r:3,fill:'#506c78'},svg);}
  el('rect',{x:X(-55),y:Y(q.yTop+22),width:110,height:9,rx:2,fill:'#d1c7b5'},svg);
  el('rect',{x:X(-23),y:Y(q.total),width:46,height:P.topAbove-22,rx:7,fill:'#d8e0d8',stroke:'#9daa9a'},svg);
  el('circle',{cx:X(0),cy:Y(q.total-28),r:10,fill:'#83948a'},svg);
  text(svg,75,38,`θ = ${fmt(theta,2)}°`,'#246d59',18);text(svg,75,59,'รูปกลไกเชิงอธิบาย · ไม่ใช่ mesh ในท่าใหม่','#677b80',11);
  const group=current.groups[scope],gy=Y(group.y);
  line(svg,80,gy,385,gy,COLORS[scope],1.7,'5 4');
  const entries=Object.entries(current.groups).sort((a,b)=>b[1].y-a[1].y);let last=-Infinity;
  for(const [name,g] of entries){const sy=Y(g.y),labelY=Math.max(sy,last+39);last=labelY;mark(svg,370,sy,COLORS[name],scope===name?8:5);line(svg,380,sy,400,labelY,COLORS[name]);text(svg,409,labelY-3,NAMES[name],COLORS[name],12);text(svg,409,labelY+14,`${fmt(g.y,2)} mm`,COLORS[name],14);}
  const row=current.rows.find(r=>r.idx===selected);el('circle',{cx:348,cy:Y(row.y),r:10,fill:'none',stroke:'#c88a22','stroke-width':2,'stroke-dasharray':'3 2'},svg);
  $('pose-label').textContent=`θ ${fmt(theta,2)}° · ชิ้น #${selected} : y = ${fmt(row.y,3)} mm`;
}
// Clear the diagram without retaining annotations from a previous angle.
function svgFix(svg){svg.replaceChildren();}
function renderTrace(){
  const r=current.rows.find(i=>i.idx===selected),q=current.q,ref=current.ref;
  $('part-details').textContent=`ชิ้น #${r.idx} · ${NAMES[r.group]} · กลุ่มเรขาคณิต ${r.grp} · มวลจัดสรร ${fmt(r.m,4)} g`;
  const meta=data.parts.find(p=>p.idx===selected);
  $('source-values').innerHTML=`centroid = (${r.com.map(v=>fmt(v,2)).join(', ')}) mm<br>y centroid = ${fmt(r.referenceY,2)} mm<br>y กลางกรอบ = ${fmt(meta.center_mm[1],2)} mm<br>V CAD = ${fmt(r.vol,1)} mm³<small>centroid ของเนื้อ CAD ตัน ไม่ใช่ผลชั่ง/วัด CG จริง</small>`;
  let fraction,position;
  if(r.grp==='top'){fraction=`d = yต้นทาง − yTop,STL<br>= ${fmt(r.referenceY,2)} − ${fmt(ref.yTop,4)}<br>= ${fmt(r.dyTop,4)} mm`;position=`y = yTop + d<br>= ${fmt(q.yTop,4)} + (${fmt(r.dyTop,4)})<br>= ${fmt(r.y,4)} mm`;}
  else if(r.grp==='base'){fraction='ฐานอยู่กับที่<br>ไม่ต้องใช้ f';position=`y = yต้นทาง<br>= ${fmt(r.y,4)} mm`;}
  else {
    const top=r.grp==='armTop',bottom=r.grp==='armBot';
    const numerator=top?`${fmt(ref.yTop,4)} − ${fmt(r.referenceY,2)}`:bottom?`${fmt(r.referenceY,2)} − ${fmt(P.yBot,2)}`:`${fmt(r.referenceY,2)} − ${fmt(ref.yBp,4)}`;
    const denominator=top?ref.yTop-ref.yTp:bottom?ref.yBp-P.yBot:ref.yTp-ref.yBp;
    fraction=`f = (${numerator}) / ${fmt(denominator,4)}<br>= ${fmt(r.frac,7)}<small>สัดส่วนตำแหน่งในช่วงที่โมเดลจัดไว้ ไม่ใช่ infill</small>`;
    const start=top?q.yTop:bottom?P.yBot:q.yBp,span=top?q.yTop-q.yTp:bottom?q.yBp-P.yBot:q.yTp-q.yBp;
    position=`y = ${top?'yTop − f(yTop − yTp)':bottom?'yBot + f(yBp − yBot)':'yBp + f(yTp − yBp)'}<br>= ${fmt(start,4)} ${top?'−':'+'} ${fmt(r.frac,7)} × ${fmt(span,4)}<br>= ${fmt(r.y,4)} mm`;
  }
  $('fraction').innerHTML=fraction;$('position').innerHTML=position;
  $('part-warning').textContent=r.topProxy?'ชุดบน: มวลรายแถวถูกกระจายตาม CAD template เพื่ออธิบายที่มาของ CG เดิม ยังไม่ใช่มวลของชิ้นกล้อง/FF6 ที่จับคู่และยืนยันใหม่ หากแท่นคงแนว ระยะ d คงที่มีผลต่อ CG แต่ไม่เพิ่มอนุพันธ์ความสูง':r.servo?'เซอร์โวยก: ใช้มวล 55 g และตำแหน่งจากชิ้นแทนเซอร์โวใน CAD การเคลื่อนด้วย f คงที่ยังเป็นการประมาณ โดยเฉพาะถ้า CG เยื้องแนวก้านหรือตัวเซอร์โวหมุนตามก้าน':'ชิ้นพิมพ์: ใช้มวลรวม Model Filament แล้วจัดสรรตามสัดส่วน CAD เดิม ส่วน f คงที่เป็นวิธีประมาณตำแหน่ง ยังไม่ได้ตรวจการเคลื่อน CG จริงรายชิ้น';
}
function renderSum(){
  const g=current.groups[scope],keys=scope==='all'?['top','movingPrint','servo','base']:[scope];
  $('sum-title').textContent=`CG ของ${NAMES[scope]}`;
  const terms=keys.map(k=>{const a=current.groups[k];return `${fmt(a.mass,2)} × ${fmt(a.y,3)}`;}).join(' + ');
  $('sum-formula').innerHTML=`yG = Σ(m × y) / Σm<br>= (${terms}) / ${fmt(g.mass,2)}<br><span class="result">= ${fmt(g.y,3)} mm</span><br><span class="hint">Σm = ${fmt(g.mass,2)} g · Σ(m × y) = ${fmt(g.moment,3)} g·mm</span>`;
  $('group-table').innerHTML=keys.map(k=>{const a=current.groups[k];return `<tr><td><span class="swatch" style="background:${COLORS[k]}"></span>${NAMES[k]}</td><td>${fmt(a.mass,2)}</td><td>${fmt(a.y,3)}</td><td>${fmt(a.moment,3)}</td><td>${fmt(a.moment/g.mass,3)}</td></tr>`;}).join('');
  $('group-total').innerHTML=`<tr><td>รวม</td><td>${fmt(g.mass,2)}</td><td>${fmt(g.y,3)}</td><td>${fmt(g.moment,3)}</td><td>${fmt(g.y,3)}</td></tr>`;
  $('weight-bars').innerHTML=`<div class="weight-bar">${keys.map(k=>{const a=current.groups[k];return `<div style="width:${100*a.mass/g.mass}%;background:${COLORS[k]}" title="${NAMES[k]} ${fmt(100*a.mass/g.mass,1)}%">${fmt(100*a.mass/g.mass,1)}%</div>`;}).join('')}</div><div class="bar-legend">สัดส่วนมวลที่ใช้ถ่วงค่าเฉลี่ย · CG อยู่ระหว่างความสูงต่ำสุดและสูงสุดของชิ้นที่รวม</div>`;
  $('parts-table').innerHTML=current.rows.filter(r=>scope==='all'||r.group===scope).map(r=>`<tr data-id="${r.idx}" class="${r.idx===selected?'selected-row':''}"><td>#${r.idx}</td><td>${NAMES[r.group]}</td><td>${fmt(r.m,4)}</td><td>${fmt(r.referenceY,2)}</td><td>${fmt(r.y,4)}</td><td>${fmt(r.my,3)}</td></tr>`).join('');
  for(const tr of $('parts-table').querySelectorAll('tr'))tr.addEventListener('click',()=>pick(Number(tr.dataset.id)));
}
function render(){theta=Number($('angle').value);$('angle-value').textContent=`${fmt(theta,2)}°`;current=model(parts,theta,$('ff6').value==='moving');renderCad();renderMechanism();renderTrace();renderSum();}
function pick(id){selected=id;$('part').value=String(id);render();}
try {
  [data,parts]=await Promise.all([fetch('assets/cg-cad-source.json').then(r=>{if(!r.ok)throw Error('โหลดภาพ CAD ไม่สำเร็จ');return r.json();}),fetch('assets/arm-parts.json').then(r=>r.json())]);
  $('part').innerHTML=data.parts.map(p=>`<option value="${p.idx}">#${p.idx} · y STL ${fmt(p.com_mm[1],2)} mm</option>`).join('');$('part').value='7';
  $('provenance').textContent=`STL ${data.triangles.toLocaleString()} triangles · ${data.parts.length} รายการ CAD · SHA-256 ${data.sha256.slice(0,16)}… · ตาราง: ${data.metadataSource}`;
  for(const id of ['angle','ff6','view','zoom','all-points'])$(id).addEventListener('input',render);
  $('part').addEventListener('change',()=>pick(Number($('part').value)));
  for(const b of document.querySelectorAll('[data-sample]'))b.addEventListener('click',()=>{selected=Number(b.dataset.sample);$('part').value=String(selected);$('zoom').checked=selected===0;render();});
  for(const b of document.querySelectorAll('[data-angle]'))b.addEventListener('click',()=>{$('angle').value=b.dataset.angle;render();});
  for(const b of document.querySelectorAll('[data-scope]'))b.addEventListener('click',()=>{scope=b.dataset.scope;for(const btn of document.querySelectorAll('[data-scope]'))btn.setAttribute('aria-pressed',String(btn===b));const first=model(parts,theta,$('ff6').value==='moving').rows.find(r=>scope==='all'||r.group===scope);if(scope!=='all')selected=first.idx;$('part').value=String(selected);render();});
  render();
}catch(error){$('error').hidden=false;$('error').textContent=`เปิดภาพไม่ได้: ${error.message} · กรุณาเปิดผ่าน local web server`;console.error(error);}
