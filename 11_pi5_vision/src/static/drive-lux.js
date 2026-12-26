// ส่วนเสริมของสกินใหม่ โหลดก่อน drive.js · จัดที่วางปุ่มเดิม (พวงมาลัย เสา กล้อง ซูม) ปุ่มแสง ปุ่ม P และเลขความเร็วสด
// ไม่ส่งคำสั่งไปหุ่นเอง ทุกคำสั่งยังออกจาก drive.js
(()=>{
const root=document.documentElement;
let host=null;try{host=window.frameElement&&window.frameElement.aria||null}catch(_){}
const svg=p=>`<svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p}</svg>`;
const SUN=svg('<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.4 1.4m11.2 11.2L19 19M5 19l1.4-1.4M17.6 6.4 19 5"/>'),MOON=svg('<path d="M20 14.500A8.200 8.200 0 0 1 9.500 4 8.200 8.200 0 1 0 20 14.500Z"/>');
let night=root.dataset.theme!=='day';   // drive-intro.js ตั้งไว้ก่อนวาดหน้า
if(host)night=host.night();
const right=document.querySelector('.hud-r'),b=document.createElement('button');
b.type='button';b.id='theme-btn';b.className='icon';
const tint=document.querySelector('meta[name=theme-color]');
function paint(){root.dataset.theme=night?'night':'day';if(tint)tint.content=night?'#1b1236':'#ebe4fb';b.innerHTML=night?SUN:MOON;b.title=night?'ใช้แสงกลางวัน':'ใช้แสงกลางคืน';b.setAttribute('aria-label',b.title)}
b.onclick=()=>{night=host?host.theme():!night;try{localStorage.setItem('aria.drive.theme',night?'night':'day')}catch(_){}paint()};
right.prepend(b);paint();

/* ── จัดที่วางของเดิม ── */
const $=id=>document.getElementById(id),make=(tag,id,html='')=>{const e=document.createElement(tag);e.id=id;e.innerHTML=html;return e};
// พวงมาลัยเป็นค่าเริ่มต้นครั้งแรก · เปลี่ยนกลับเป็นปุ่มทิศทางได้ในตั้งค่า
let first=true;try{first=!localStorage.getItem('aria.drive.wheel');localStorage.setItem('aria.drive.wheel','1')}catch(_){}
if(first)document.addEventListener('DOMContentLoaded',()=>document.querySelector('[data-choice="driveUi:joy"]').click());
const cockpit=$('cockpit'),tools=document.querySelector('.task-panel'),safe=make('div','safe');safe.className='safe';
safe.append($('estop'));document.body.append(safe);   // นอก .cockpit เพื่อให้หยุดฉุกเฉินอยู่เหนือการ์ดเก็บรูปและแผ่นตั้งค่าเสมอ
/* ── เสาและกล้อง: ภาพหุ่นด้านข้าง · จับตัวกล้องเลื่อนขึ้นลง = เสา · จับปลายลำแสงหมุน = มุมกล้อง
   สั่งผ่านแถบเลื่อนเดิม (#lift-sl #tilt-sl) ขีดจำกัดและการหน่วงคำสั่งจึงเป็นของ drive.js เหมือนเดิม
   ตัวทึบ = เป้าที่สั่ง · ตัวจาง = มุมที่หุ่นรายงานกลับมา · ความสูงในภาพเป็นสัดส่วนของมุมเสา ไม่ใช่มิลลิเมตร */
const axes=make('div','axes',`<svg id="rig" viewBox="0 0 130 190" aria-hidden="true">
<g class="rig-body"><rect x="14" y="160" width="64" height="15" rx="6"/><circle cx="29" cy="177" r="6"/><circle cx="63" cy="177" r="6"/></g><path class="rig-mast"/>
<g class="rig-real"><path d="M-11-8h17a4 4 0 0 1 4 4v8a4 4 0 0 1-4 4h-17a4 4 0 0 1-4-4v-8a4 4 0 0 1 4-4Z"/></g>
<g class="rig-head"><path class="rig-arc" d="M0-58A58 58 0 0 1 0 58"/><path class="rig-ticks"/><g class="rig-aim"><path class="rig-beam" d="M10 0 56-13V13Z"/><rect class="rig-cam" x="-15" y="-10" width="26" height="20" rx="7"/><circle class="rig-lens" cx="6" cy="0" r="4"/><circle class="rig-tip" cx="58" cy="0" r="11"/><path class="rig-grip" d="M55-3.500v7m6-7v7"/></g></g></svg>`);axes.className='axes';tools.append(axes);
for(const [row,act] of [['lift-row','down'],['tilt-row','mid']]){const r=$(row);r.append(document.querySelector(`[data-cam=${act}]`));axes.append(r)}
$('tilt-row').querySelector('.cam-lbl').textContent='กล้อง';
{
 const rig=$('rig'),q=s=>rig.querySelector(s),L=$('lift-sl'),T=$('tilt-sl'),X=46,LOW=128,HIGH=64;
 q('.rig-ticks').setAttribute('d',[-90,-60,-30,0,30,60,90].map(a=>{const c=Math.cos(a*Math.PI/180),s=Math.sin(a*Math.PI/180);return `M${c*51} ${s*51}L${c*(a?47:43)} ${s*(a?47:43)}`}).join(''));
 const span=()=>Math.max(1,L.max-L.min),yOf=d=>LOW-(LOW-HIGH)*Math.max(0,Math.min(1,(d-L.min)/span())),deg=(id,s)=>{const v=parseFloat($(id).textContent);return Number.isFinite(v)?v:+s.value};
 const mast=y=>{const n=3,h=(160-y-8)/n;let d='';for(let i=0;i<n;i++){const a=160-h*i,b=a-h;d+=`M${X-13} ${a}L${X+13} ${b}M${X+13} ${a}L${X-13} ${b}`}return d+`M${X-15} ${y+8}h30`}
 const pose=()=>{
  const y=yOf(+L.value),real=yOf(deg('lift-v',L));
  q('.rig-head').setAttribute('transform',`translate(${X} ${y})`);q('.rig-aim').setAttribute('transform',`rotate(${90-T.value})`);
  q('.rig-real').setAttribute('transform',`translate(${X} ${real}) rotate(${90-deg('tilt-v',T)})`);q('.rig-mast').setAttribute('d',mast(real));
 }
 for(const id of ['lift-v','tilt-v'])new MutationObserver(pose).observe($(id),{childList:true});
 for(const s of [L,T])s.addEventListener('input',pose);
 let drag=null;
 const at=e=>{const r=rig.getBoundingClientRect(),k=130/r.width;return [(e.clientX-r.left)*k-X,(e.clientY-r.top)*k]},ang=(x,y)=>90-Math.atan2(y-yOf(+L.value),Math.max(x,.01))*180/Math.PI;
 rig.addEventListener('pointerdown',e=>{
  if(drag)return;e.preventDefault();
  const [x,y]=at(e),cy=yOf(+L.value),a=(90-T.value)*Math.PI/180,tip=Math.hypot(x-58*Math.cos(a),y-cy-58*Math.sin(a)),s=tip<Math.hypot(x,y-cy)||x>34?T:L;
  drag={id:e.pointerId,s,from:s===L?y:ang(x,y),v:+s.value};axes.dataset.drag=s===L?'lift':'tilt';
  try{rig.setPointerCapture(e.pointerId)}catch(_){}
  s.dispatchEvent(new PointerEvent('pointerdown'));
 });
 rig.addEventListener('pointermove',e=>{
  if(drag?.id!==e.pointerId)return;const [x,y]=at(e),{s,from,v}=drag;
  s.value=Math.round(s===L?v+(from-y)/(LOW-HIGH)*span():v+ang(x,y)-from);s.dispatchEvent(new Event('input'));
 });
 const drop=e=>{if(drag?.id!==e.pointerId)return;const s=drag.s;drag=null;delete axes.dataset.drag;s.dispatchEvent(new Event('change'))};
 for(const t of ['pointerup','pointercancel','lostpointercapture'])rig.addEventListener(t,drop);
 addEventListener('DOMContentLoaded',pose);pose();
}
// ปล่อยเซอร์โวอยู่ในตั้งค่า > ขั้นสูง: ปล่อยแล้วเสาไม่มีแรงยึด จึงไม่วางใกล้ปุ่มที่กดบ่อย
const rel=make('div','release-row','<span>ปล่อยเซอร์โว<small>เสาและกล้องจะไม่มีแรงยึด</small></span>'),relBtn=document.querySelector('[data-cam=release]');
rel.className='row';relBtn.className='btn';relBtn.textContent='ปล่อย';rel.append(relBtn);$('pane-advanced').prepend(rel);

const seg=make('div','zoom-seg',[1,2,3,5].map(z=>`<button type="button" data-z="${z}" aria-pressed="false" aria-label="ซูม ${z} เท่า">${z}×</button>`).join(''));
seg.setAttribute('role','group');seg.setAttribute('aria-label','ซูม');tools.append(seg);seg.append($('zoom-tag'));
seg.onclick=e=>{const b=e.target.closest('button');if(!b)return;const s=$('zoom-sl');s.value=b.dataset.z;s.dispatchEvent(new Event('input'));s.dispatchEvent(new Event('change'))};
const paintZoom=()=>{const z=parseFloat($('zoom-v').textContent),max=+$('zoom-sl').max;seg.querySelectorAll('button').forEach(b=>{b.disabled=!(z>0)||+b.dataset.z>max;b.setAttribute('aria-pressed',Math.abs(z-b.dataset.z)<.05)});seg.classList.toggle('exact',!!seg.querySelector('[aria-pressed=true]'))};
new MutationObserver(paintZoom).observe($('zoom-v'),{childList:true,characterData:true,subtree:true});paintZoom();

/* ── เซนเซอร์อากาศ: แถบระดับ AQI 1–5 อ่านจากเลขที่ drive.js แสดงแล้ว ── */
const aqi=$('air-hud-aqi'),bar=make('span','aqi-bar','<i></i><i></i><i></i><i></i><i></i>');bar.setAttribute('aria-hidden','true');aqi.before(bar);
const paintAqi=()=>{const n=parseInt(aqi.textContent)||0;[...bar.children].forEach((i,k)=>i.classList.toggle('on',k<n))};
new MutationObserver(paintAqi).observe(aqi,{childList:true,characterData:true,subtree:true});paintAqi();

/* ── ขอบเลนส์ของกระจก: หักภาพกล้องที่ริมแผง · Chromium เท่านั้น เบราว์เซอร์อื่นได้กระจกใสแบบไม่มีหักแสง ── */
if(/Chrom(e|ium)\//.test(navigator.userAgent)&&!matchMedia('(prefers-reduced-transparency:reduce)').matches){
 const NS='http://www.w3.org/2000/svg',defs=document.createElementNS(NS,'svg');defs.setAttribute('width',0);defs.setAttribute('height',0);defs.style.position='absolute';defs.setAttribute('aria-hidden','true');document.body.append(defs);
 const build=(el,n)=>{
  const w=el.offsetWidth,h=el.offsetHeight;if(w<20||h<20)return;
  const r=Math.min(parseFloat(getComputedStyle(el).borderRadius)||0,w/2,h/2),band=Math.min(26,h/3),c=document.createElement('canvas');c.width=w;c.height=h;
  const g=c.getContext('2d'),im=g.createImageData(w,h),p=im.data;
  for(let y=0,i=0;y<h;y++)for(let x=0;x<w;x++,i+=4){
   const dx=x+.5-w/2,dy=y+.5-h/2,qx=Math.abs(dx)-w/2+r,qy=Math.abs(dy)-h/2+r;
   let nx,ny,d;if(qx>0&&qy>0){const l=Math.hypot(qx,qy);nx=qx/l;ny=qy/l;d=r-l}else if(qx>qy){nx=1;ny=0;d=r-qx}else{nx=0;ny=1;d=r-qy}
   const s=d<band?(1-Math.max(0,d)/band)**2*127:0;
   p[i]=128-nx*Math.sign(dx)*s;p[i+1]=128-ny*Math.sign(dy)*s;p[i+2]=128;p[i+3]=255;
  }
  g.putImageData(im,0,0);
  const id='lens'+n,f=document.createElementNS(NS,'filter');f.id=id;f.setAttribute('x',0);f.setAttribute('y',0);f.setAttribute('width',w);f.setAttribute('height',h);f.setAttribute('filterUnits','userSpaceOnUse');f.setAttribute('color-interpolation-filters','sRGB');
  f.innerHTML=`<feImage href="${c.toDataURL()}" x="0" y="0" width="${w}" height="${h}" result="m"/><feDisplacementMap in="SourceGraphic" in2="m" scale="56" xChannelSelector="R" yChannelSelector="G"/>`;
  $(id)?.remove();defs.append(f);el.style.setProperty('--lens',`url(#${id})`);
 };
 ['#axes','#air','.review-card','#sheet'].forEach((s,n)=>{const el=document.querySelector(s);let t=0;new ResizeObserver(()=>{clearTimeout(t);t=setTimeout(()=>build(el,n),60)}).observe(el)});
}

/* ── พวงมาลัย: หมุนตามนิ้ว หรือตามอัตราเลี้ยวที่หุ่นรายงานเมื่อขับด้วยคีย์/เกมแพด ── */
const joy=$('joy'),knob=$('knob'),turn=x=>knob.style.setProperty('--turn',`${Math.round(Math.max(-1,Math.min(1,x))*95)}deg`);
knob.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9.7"/><circle cx="12" cy="12" r="2.2"/><path d="M2.7 10a34 34 0 0 1 8 .2m2.6 0a34 34 0 0 1 8-.2M11 14l-1 7m3-7 1 7"/></svg>';
const follow=()=>{const m=/translate\((-?[\d.e-]+)px/.exec(knob.style.transform);turn(m?m[1]/(joy.clientWidth*.3||1):0)};
for(const e of ['pointerdown','pointermove','pointerup','pointercancel'])joy.addEventListener(e,()=>queueMicrotask(follow));

/* ── ความเร็วสด ──
   v_meas (mm/s) + v_src ('enc' | 'enc+imu') = ค่าที่วัดได้ · เฟิร์มแวร์ปัจจุบันยังไม่ส่ง จึงแสดง v ซึ่งเป็นความเร็วที่สั่ง และบอกตรง ๆ ว่าไม่ใช่ค่าวัด */
const SRC={'enc':'วัดจากล้อ','enc+imu':'วัดจากล้อ + IMU'},speed=make('div','speed','<b>—</b><span>mm/s</span><small>รอข้อมูล</small>'),[num,unit,src]=speed.children;
speed.classList.add('lost');
let stale=0;
const noSpeed=()=>{speed.classList.add('lost');speed.dataset.src='';num.textContent='—';unit.textContent='mm/s';src.textContent='ไม่มีข้อมูลความเร็ว'};
addEventListener('mrc:ev',({detail:e})=>{
 if(e.t!=='tele')return;
 const real=Number.isFinite(e.v_meas)&&SRC[e.v_src],v=Math.round(real?e.v_meas:e.v)||0;
 speed.classList.remove('lost');speed.dataset.src=real?e.v_src:'cmd';
 num.textContent=Math.abs(v);unit.textContent=v<0?'mm/s ถอย':'mm/s';src.textContent=real||'ความเร็วที่สั่ง ยังไม่ได้วัด';
 if(!joy.classList.contains('active'))turn(-(e.w||0)/3200);
 clearTimeout(stale);stale=setTimeout(noSpeed,700);
});
/* ── ปุ่มสถานะวงเดียว (แนวไอคอนรวมของ iPhone Duo) ──
   วงนอก = พร้อมหรือไม่ · พัด = ข้อมูลจากหุ่นมาถึงจอนี้ลื่นแค่ไหน (วัดช่วงห่างของข้อมูล ไม่ใช่ความแรงไวไฟ) · สี่จุด = Pi ESP32 กล้อง อากาศ
   กดแล้วกางเป็นแผง: อ่านแต่ละส่วนเป็นคำ ปุ่มแสง และทางเข้าตั้งค่า · แบตอยู่ในแผง เพราะเฟิร์มแวร์ยังไม่ส่งแรงดัน */
{
 const hud=document.querySelector('.hud'),chips=document.querySelector('.chips'),at=(deg,r=19)=>{const a=deg*Math.PI/180;return `${(24+r*Math.cos(a)).toFixed(2)} ${(24+r*Math.sin(a)).toFixed(2)}`},arc=`M${at(151)}A19 19 0 1 1 ${at(29)}`;
 const fan=r=>{const d=r*Math.SQRT1_2;return `<path d="M${24-d} ${30-d}A${r} ${r} 0 0 1 ${24+d} ${30-d}"/>`};
 const PARTS=[['pi','Pi'],['esp','ESP32'],['cam','กล้อง'],['air','เซนเซอร์อากาศ'],['bat','แบต']];
 const box=make('div','status',`<button type="button" id="status-btn" aria-expanded="false" aria-controls="status-panel"><svg class="glyph" viewBox="0 0 48 48" aria-hidden="true"><path class="gl-track" d="${arc}"/><path class="gl-ring" pathLength="100" d="${arc}"/><g class="gl-fan"><circle cx="24" cy="29.4" r="2.500"/>${fan(6.6)}${fan(12)}</g><path class="gl-cut" d="M15 15 33 33"/><g class="gl-dots">${[122,100.7,79.3,58].map(a=>{const [x,y]=at(a).split(' ');return `<circle cx="${x}" cy="${y}" r="2.300"/>`}).join('')}</g></svg></button><div class="status-panel" id="status-panel" role="group" aria-label="สถานะหุ่นและตั้งค่า"><p class="sp-head"></p><dl class="sp-list">${PARTS.map(([k,n])=>`<div data-part="${k}"><i></i><dt>${n}</dt><dd></dd></div>`).join('')}</dl></div>`);
 box.className='status';
 const btn=box.querySelector('#status-btn'),panel=box.querySelector('.status-panel'),head=box.querySelector('.sp-head'),dots=box.querySelectorAll('.gl-dots circle');
 const read=make('div','readout'),alerts=make('div','alerts'),mode=$('mode');read.className='readout';alerts.className='alerts';
 const corner=make('div','corner'),airbox=make('div','airbox'),air=$('air');corner.className='corner';airbox.className='airbox';
 hud.append(read,alerts,corner);corner.append(airbox,box);read.append(speed);panel.append(right);
 alerts.append(mode,$('mast'),$('spin'),$('toast'));chips.hidden=true;chips.style.display='none';   // ลิงก์ แบต กล้อง: drive.js ยังเขียนค่าอยู่ แต่แสดงในแผงแทน
 let sys=null,seen=0,tele=0,gaps=[],was='',hello=0;
 addEventListener('mrc:ev',({detail:e})=>{
  if(e.t!=='sys'&&e.t!=='tele')return;const t=performance.now();
  if(e.t==='sys')sys=e;else{if(tele)gaps.push([t,t-tele]);tele=t}
  if(!seen)queueMicrotask(paintStatus);seen=t;
 });
 const put=(k,cls,text)=>{const d=panel.querySelector(`[data-part=${k}]`),dd=d.lastChild;if(d.className!==cls)d.className=cls;if(dd.textContent!==text)dd.textContent=text};
 function paintStatus(){
  const t=performance.now();gaps=gaps.filter(g=>t-g[0]<2000);
  const lost=mode.classList.contains('lost'),cut=mode.textContent==='ขาดการเชื่อมต่อ',pi=!!seen&&!cut,esp=pi&&!lost&&tele>0,cam=pi&&!!sys?.cam_ok,gas=pi?sys?.air:null,gap=Math.max(esp?t-tele:0,...gaps.map(g=>g[1]));
  const state=!seen&&!cut?'wait':!pi?'lost':!sys?'wait':esp&&cam?'ready':'warn',bars=!pi?0:!esp||gap<=350?3:gap<=800?2:1;
  const word={wait:'กำลังเชื่อมต่อ',lost:'ขาดการเชื่อมต่อ',ready:'พร้อมขับ',warn:!esp?'ESP32 ไม่ตอบ ยังขับไม่ได้':'ขับได้ แต่ไม่มีภาพกล้อง'}[state];
  const airOk=!!gas?.available&&!gas.error,v=[[pi?'ok':state==='wait'?'':'bad',pi?['','สะดุดมาก','สะดุดบ้าง','ต่ออยู่'][bars]:state==='wait'?'กำลังต่อ':'ขาด'],
   [esp?'ok':pi&&sys?'bad':'off',esp?(sys?.link?.age_s!=null?`${Math.round(sys.link.age_s*1000)} ms`:'ตอบแล้ว'):pi&&sys?'ไม่ตอบ':'ไม่ทราบ'],
   [cam?'ok':pi&&sys?'bad':'off',cam?'มีภาพ':pi&&sys?'ไม่มีภาพ':'ไม่ทราบ'],
   [airOk?'ok':gas?'bad':'off',airOk?'ทำงาน':gas?'ไม่พบ':pi&&sys?'ปิดอยู่':'ไม่ทราบ']];
  if(box.dataset.state!==state)box.dataset.state=state;if(box.dataset.bars!==String(bars))box.dataset.bars=bars;if(head.textContent!==word)head.textContent=word;
  v.forEach(([c,text],i)=>{put(PARTS[i][0],c,text);if((dots[i].getAttribute('class')||'')!==c)dots[i].setAttribute('class',c)});
  const volt=pi&&/\d+(\.\d+)? V/.exec($('bat').textContent);put('bat',volt?'':'off',volt?volt[0]:'ยังวัดไม่ได้');
  const label=`สถานะ ${word} เปิดรายละเอียดและตั้งค่า`;if(btn.getAttribute('aria-label')!==label)btn.setAttribute('aria-label',label);
  // คำใต้ความเร็ว: มีปัญหา = ค้างไว้ · กลับมาพร้อม = บอกแวบเดียว
  if(state!==was){if(state==='ready')hello=t+2600;was=state}
  const show=state==='lost'||(state==='warn'&&lost)||mode.classList.contains('mission')||(state==='ready'&&t<hello&&!lost);
  if(mode.classList.contains('show')!==show)mode.classList.toggle('show',show);
 }
 new MutationObserver(paintStatus).observe(mode,{childList:true,attributes:true,attributeFilter:['class']});
 setInterval(paintStatus,400);paintStatus();
 // ปุ่มอากาศ: drive.js ยังเขียนค่าลง #air เหมือนเดิม ปุ่มแค่อ่านระดับมาแสดง แล้วใช้ #air เป็นแผงที่กาง
 const seg=i=>{const g=5,w=(238-4*g*2.6)/5,a=151+i*(w+g*2.6);return `<path d="M${at(a)}A19 19 0 0 1 ${at(a+w)}"/>`};
 airbox.innerHTML=`<button type="button" id="air-btn" aria-expanded="false" aria-controls="air"><svg class="glyph" viewBox="0 0 48 48" aria-hidden="true"><g class="ag-ring">${[0,1,2,3,4].map(seg).join('')}</g><g class="ag-wind"><path d="M14 21h12.5a3.8 3.8 0 1 0-3.6-5"/><path d="M14 27h18.5a3.6 3.6 0 1 1-3.4 4.8"/><path d="M14 33h8.5"/></g></svg></button>`;
 const airBtn=airbox.firstChild,segs=airbox.querySelectorAll('.ag-ring path');airbox.append(air);
 const more=make('span','air-more','ดูรายละเอียด');more.className='air-more';air.append(more);
 const paintAir=()=>{const n=+$('air-hud-aqi').textContent||0;airbox.dataset.tone=air.dataset.tone;segs.forEach((p,i)=>p.setAttribute('class',i<n?'on':''));airBtn.setAttribute('aria-label',`อากาศ ${$('air-hud-state').textContent} ${n?`AQI ${n} จาก 5 `:''}เปิดดูค่าทั้งหมด`)};
 new MutationObserver(paintAir).observe(air,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['data-tone']});paintAir();
 // สองแผงกางได้ทีละอัน
 const pops=[[box,btn],[airbox,airBtn]],open=(which,on)=>pops.forEach(([el,b])=>{const v=!!on&&el===which;el.classList.toggle('open',v);b.setAttribute('aria-expanded',v)});
 pops.forEach(([el,b])=>{b.onclick=()=>open(el,!el.classList.contains('open'))});
 document.addEventListener('pointerdown',e=>{if(!corner.contains(e.target))open(null)});
 addEventListener('keydown',e=>{const p=e.key==='Escape'&&pops.find(([el])=>el.classList.contains('open'));if(p){open(null);p[1].focus()}});
 air.addEventListener('click',()=>open(null));
 $('settings-btn').addEventListener('click',()=>open(null));
 // ปิดตั้งค่าแล้ว drive.js คืนโฟกัสให้ปุ่มตั้งค่า ซึ่งอยู่ในแผงที่หุบไปแล้ว จึงคืนให้ปุ่มสถานะแทน
 new MutationObserver(()=>{if($('sheet').hidden&&!$('cockpit').inert)btn.focus({preventScroll:true})}).observe($('sheet'),{attributes:true,attributeFilter:['hidden']});
}
/* แคปซูลวิ่งไปหาปุ่มที่เลือก ขอบนำไปก่อนขอบตาม (สปริงตัวเดียวกับ notch ในเว็บ) */
const still=matchMedia('(prefers-reduced-motion:reduce)');
function pull(e,goal,w,dt){const d=e.x-goal,k=e.v+w*d,m=Math.exp(-w*dt);e.x=goal+(d+k*dt)*m;e.v=(e.v-w*k*dt)*m;return Math.abs(e.x-goal)+Math.abs(e.v)*.02}
function glide(el){
 const i=document.createElement('i');i.className='pearl';i.hidden=true;i.setAttribute('aria-hidden','true');el.prepend(i);
 let raf=0,last=0,L={x:0,v:0},R={x:0,v:0};
 const step=t=>{
  raf=0;const b=el.querySelector('button.on,button[aria-pressed=true]');
  if(!b||!b.offsetWidth){i.hidden=true;return}
  const dt=Math.min(.034,Math.max(.001,(t-last)/1000)),l=b.offsetLeft,r=l+b.offsetWidth,right=l+r>L.x+R.x;last=t;let off=0;
  if(i.hidden||still.matches){i.hidden=false;L={x:l,v:0};R={x:r,v:0}}else off=pull(L,l,right?15:26,dt)+pull(R,r,right?26:15,dt);
  i.style.setProperty('--l',L.x.toFixed(2)+'px');i.style.setProperty('--w',Math.max(20,R.x-L.x).toFixed(2)+'px');
  if(off>.3)raf=requestAnimationFrame(step);
 },run=()=>{if(!raf){last=performance.now();raf=requestAnimationFrame(step)}};
 new MutationObserver(run).observe(el,{subtree:true,attributes:true,attributeFilter:['class','aria-pressed']});
 new ResizeObserver(run).observe(el);run();
}
document.querySelectorAll('#zoom-seg,.pad-foot,.dial-presets,#tabs').forEach(glide);

// ปุ่ม P: ปล่อยการขับ ปิดดูดกับแปรงที่เปิดค้าง แล้วกลับหน้าเว็บ · เปิด /drive ตรงๆ ไม่มีหน้าให้กลับ จึงไม่มีปุ่ม
const park=host?()=>host.park():history.state?.ariaWeb?()=>{
 window.dispatchEvent(new Event('blur'));
 for(const id of ['suction','brush'])if($(id).classList.contains('on'))$(id).click();
 root.classList.add('arrived','arriving');setTimeout(()=>history.back(),320);
}:null;
if(park){
 const p=document.createElement('button');p.type='button';p.id='park-btn';p.innerHTML='<b>P</b>';p.title='จอด กลับหน้าหลัก';p.setAttribute('aria-label','เข้าเกียร์ P กลับหน้าหลัก');
 p.onclick=park;safe.prepend(p);
 if(host)addEventListener('mrc:ev',e=>host.event(e.detail));
}
})();
