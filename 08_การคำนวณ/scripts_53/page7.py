D=open('data.json',encoding='utf8').read(); B=open('mesh.b64').read()
H=r'''<!DOCTYPE html>
<html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARIA R7 จำลองเดินสายไฟ</title>
<meta name="claude:search" content="แบบจำลอง 3D การเดินสายไฟทั้งตัวของหุ่น ARIA R7 กดเลือกสถานะเพื่อดูว่าสายเส้นไหนมีไฟ แตะสายเพื่อดูขั้วต้นทาง ปลายทาง ขนาดและความยาว มีผังไฟและตารางตัดสาย. Interactive 3D wiring harness simulator for a robot vacuum with power states, emergency stop, cut list and pin table on a dark stage.">
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@400;500;700&family=Manrope:wght@500;700&display=swap');
:root{color-scheme:light dark;--bg:light-dark(#fff,#101418);--ink:light-dark(#101418,#f3f4f5);--mut:light-dark(#565d66,#a9b0b8);--line:light-dark(#dcdfe3,#2c333b);--hi:#ffd84a;--soft:light-dark(#f4f4f2,#181d23)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:16px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Manrope,'IBM Plex Sans Thai',Thonburi,sans-serif;overflow-x:clip}
#app{display:grid;grid-template-columns:minmax(0,1fr) 372px;height:max(620px,100vh);height:max(620px,100dvh)}
#st{position:relative;background:#15191e;color:#f3f4f5;overflow:hidden}
canvas{display:block;width:100%;height:100%;touch-action:none;cursor:grab}
h1{font-size:clamp(24px,3vw,36px);line-height:1.1;margin:0;position:absolute;left:22px;top:18px;pointer-events:none}
#read{position:absolute;left:0;bottom:0;background:var(--hi);color:#101418;padding:10px 22px 12px;max-width:min(520px,94%);pointer-events:none}
#read b{font-size:30px;line-height:1.1;display:block;font-variant-numeric:tabular-nums}
#tag{position:absolute;right:16px;top:18px;background:#f3f4f5;color:#101418;padding:5px 12px;border-radius:6px;font-size:14px;pointer-events:none;max-width:60%}#tag:empty{display:none}
aside{overflow:auto;padding:18px;display:grid;gap:18px;align-content:start}
h2{font-size:18px;margin:0 0 8px;line-height:1.25}
.b{display:grid;grid-template-columns:1fr 1fr;gap:8px}
button{font:inherit;font-size:15px;min-height:44px;border:1px solid var(--line);border-radius:8px;background:none;color:var(--ink);cursor:pointer;padding:4px 10px;text-align:start}button:hover{border-color:var(--ink)}
button[aria-pressed=true]{background:var(--hi);border-color:var(--hi);color:#101418;font-weight:700}
#s_fold[aria-pressed=true],#s_safe[aria-pressed=true]{background:#e2483d;border-color:#e2483d;color:#fff}
:focus-visible{outline:3px solid #4a9df0;outline-offset:2px}
.g{display:grid;grid-template-columns:1fr 1fr;gap:0 10px}.g label{display:flex;align-items:center;gap:8px;min-height:40px;font-size:15px;cursor:pointer}.g input{width:18px;height:18px;margin:0;flex:none;accent-color:var(--ink)}.g i{width:22px;height:5px;border-radius:3px;flex:none}
label.s{display:grid;grid-template-columns:1fr auto;font-size:15px}label.s output{font-weight:700;font-variant-numeric:tabular-nums}
input[type=range]{grid-column:1/-1;width:100%;height:32px;margin:0;accent-color:#4a9df0}
select{font:inherit;width:100%;min-height:44px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);padding:4px 8px}
#info{font-size:15px;min-height:150px}#info dl{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;margin:8px 0 0}#info dt{color:var(--mut)}#info dd{margin:0;overflow-wrap:anywhere}
.band{padding:clamp(28px,4vw,56px) max(5vw,16px)}.band>*{max-width:1240px;margin-inline:auto}
.band h2{font-size:clamp(22px,2.6vw,32px);margin-bottom:6px}.soft{background:var(--soft)}
.band>p{color:var(--mut);max-width:70ch;margin-inline:auto;margin-block:0 18px;margin-inline-start:max(0px,calc((100% - 1240px)/2))}
.scroll{overflow-x:auto}#sld{display:block;min-width:900px;width:100%}
table{border-collapse:collapse;width:100%;font-size:15px}th{text-align:start;font-weight:500;color:var(--mut);padding:8px 10px 8px 0;border-bottom:2px solid var(--ink)}td{padding:8px 10px 8px 0;border-bottom:1px solid var(--line);vertical-align:top}
td.n,th.n{text-align:end;font-variant-numeric:tabular-nums;white-space:nowrap}tr.on td{background:var(--hi);color:#101418}tbody tr[data-i]{cursor:pointer}td i{display:inline-block;width:18px;height:5px;border-radius:3px;margin-inline-end:8px;vertical-align:middle}
ul{margin:0;padding-inline-start:20px;display:grid;gap:8px}li b{font-weight:700}.two{display:grid;grid-template-columns:1fr 1fr;gap:28px 48px}
@media(max-width:860px){#app{display:block;height:auto}#st{height:62vh;min-height:380px}aside{overflow:visible}.two{grid-template-columns:minmax(0,1fr)}}
@media(max-width:600px){table{font-size:14px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:7.5em;text-align:start!important;white-space:normal!important}.stack td::before{content:attr(data-l);float:inline-start;width:7em;margin-inline-start:-7.5em;color:var(--mut)}.stack td:empty{display:none}#read b{font-size:24px}}
</style></head><body>
<div id="app"><section id="st"><h1>ARIA R7 เดินสายไฟ</h1><div id="tag" aria-live="polite">กำลังโหลดแบบ</div><canvas id="cv" tabindex="0" aria-label="แบบ 3 มิติของหุ่นพร้อมสายไฟ ลากเพื่อหมุน เลื่อนล้อเพื่อซูม แตะสายเพื่อดูรายละเอียด"></canvas><div id="read" aria-live="polite"><b id="ra"></b><span id="rt"></span></div></section>
<aside><div><h2>สถานะไฟ</h2><div class="b" id="ss"></div></div>
<div><h2>สายที่เลือก</h2><label for="cs" style="position:absolute;clip-path:inset(50%)">เลือกสาย</label><select id="cs"></select><div id="info"></div></div>
<div><h2>แสดงสาย</h2><div class="g" id="gs"></div></div>
<div><h2>มุมมองและท่า</h2><div class="b" id="vs"></div>
<label class="s" for="gh">ความทึบของตัวหุ่น <output id="ogh"></output><input type="range" id="gh" min="0" max="100" value="18"></label>
<label class="s" for="dr">ประตูขวา <output id="odr"></output><input type="range" id="dr" min="0" max="90" value="90"></label>
<label class="s" for="dl">ประตูซ้าย <output id="odl"></output><input type="range" id="dl" min="0" max="90" value="90"></label>
<label class="s" for="up">ยกกล้อง <output id="oup"></output><input type="range" id="up" min="0" max="55" value="0"></label>
<label class="s" for="ti">ก้ม / เงย <output id="oti"></output><input type="range" id="ti" min="-35" max="35" value="0"></label></div>
</aside></div>
<section class="band soft"><h2>กดปุ่มฉุกเฉินแล้วล้อ พัดลม และแปรงดับ แต่เสายังพับลงได้</h2><p>ผังนี้เปลี่ยนตามสถานะที่เลือกด้านบน เส้นสีคือมีไฟ เส้นเทาคือไม่มีไฟ ตัวเลขเป็นกระแสที่คำนวณ ยังไม่ได้วัดจริง</p><div class="scroll"><svg id="sld" viewBox="0 0 1180 560" role="img" aria-label="ผังไฟเส้นเดียวของหุ่น"></svg></div></section>
<section class="band"><h2>ตารางตัดสาย 52 มัด</h2><p>ความยาวตัด = แนวจริงในแบบ + 5% + ปลายรวม 40 มม. แตะแถวเพื่อดูสายในแบบ 3D ควรวัดกับชิ้นพิมพ์จริงก่อนตัด</p><table class="stack"><thead><tr><th>สาย</th><th>จาก</th><th>ถึง</th><th class="n">ตัวนำ × AWG</th><th class="n">ตัดยาว (มม.)</th><th class="n">พีค / รับได้ (A)</th><th class="n">ตก (mV)</th><th>หัวต่อ</th></tr></thead><tbody id="tb"></tbody></table></section>
<section class="band soft"><h2>ขา ESP32</h2><p>คอลัมน์ WROOM ตามฐาน 38 ขาที่อยู่ในแบบ คอลัมน์ S3 คือขาที่เฟิร์มแวร์ปัจจุบันใช้ ต้องยืนยันรุ่นบอร์ดก่อนต่อ</p><table class="stack"><thead><tr><th>สัญญาณ</th><th>WROOM-32</th><th>ESP32-S3</th><th>ไปที่</th></tr></thead><tbody id="pn"></tbody></table></section>
<section class="band"><div class="two"><div><h2>ต้องแก้ในแบบก่อนเดินสาย</h2><ul id="fx"></ul></div><div><h2>ยังไม่ยืนยัน</h2><ul id="op"></ul></div></div></section>
<script type="text/plain" id="mesh">__B__</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>{
const D=__D__, $=i=>document.getElementById(i), T=THREE, rad=Math.PI/180, calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const GC={bat:['#ff5a4f','แบต 14–16.8 V'],v12:['#ff9f2e','12 V'],v6:['#b18cff','6 V'],v5:['#3ecf8e','5 V'],sig:['#4aa8ff','สัญญาณ 3.3 V'],usb:['#e4e8ee','USB']};
const ST={off:['ปิดสวิตช์','แบตเสียบอยู่ มีไฟถึงสวิตช์หลักเท่านั้น'],run:['เก็บขยะ','ล้อ พัดลม แปรง และ Pi ทำงาน'],lift:['ยกกล้อง','รถหยุด เซอร์โวยกทำงาน Pi อ่านเลข'],peak:['พีคพร้อมกัน','กรณีแย่สุด ทุกมอเตอร์ติดขัดพร้อมกัน ราง 6 V เกินบัค 5 A'],fold:['กดฉุกเฉิน: กำลังพับ','K1 ปล่อย ล้อ พัดลม แปรงดับทันที ราง 6 V ยังจ่ายเซอร์โวพับเสา'],safe:['กดฉุกเฉิน: พับเสร็จ','เซอร์โวหยุดรับคำสั่ง Pi กับ ESP32 ยังรายงานสถานะ']};
const V0=new Set(['P01','P02','P03','P04','B01','S04','S05']), DEAD=new Set(['P11','P12','P13','P14','P15','P16','P17','P18','P21','P22','P23']);
let state='run', sel=null; const vis={}; for(const g in GC)vis[g]=true;
const live=(id,s=state)=>s=='off'?V0.has(id):!((s=='fold'||s=='safe')&&DEAD.has(id));
const amp=(c,s=state)=>c.I[s]??0;
// ---- scene
const s0=atob($('mesh').textContent.trim()), raw=new Uint8Array(s0.length); for(let i=0;i<s0.length;i++)raw[i]=s0.charCodeAt(i);
const cv=$('cv'), R=new T.WebGLRenderer({canvas:cv,antialias:true,alpha:true}); R.setPixelRatio(Math.min(devicePixelRatio,2));
const S=new T.Scene(), C=new T.PerspectiveCamera(30,1,20,6000); C.up.set(0,0,1);
S.add(new T.HemisphereLight(0xffffff,0x707680,.85)); const L1=new T.DirectionalLight(0xffffff,.6); L1.position.set(500,-700,1200); S.add(L1);
const col=Object.fromEntries(D.zones.map(z=>[z[0],z[2]])), G={}, meshes=[], ghost=[], solid=[];
const grp=k=>{ if(!G[k]){const g=new T.Group(); g.matrixAutoUpdate=false; S.add(g); G[k]=g} return G[k] };
for(const p of D.parts){ const q=new Uint16Array(raw.buffer,p.a,p.v*3), ix=new Uint16Array(raw.buffer,p.a+p.v*6,p.f*3), v=new Float32Array(p.v*3);
 for(let i=0;i<p.v;i++)for(let j=0;j<3;j++)v[i*3+j]=q[i*3+j]*p.s+p.o[j];
 let g=new T.BufferGeometry(); g.setAttribute('position',new T.BufferAttribute(v,3)); g.setIndex(new T.BufferAttribute(ix,1)); g=g.toNonIndexed(); g.computeVertexNormals();
 const dev=/^REF_|^JB|^JS|^E51/.test(p.k)&&!/Wheels|Casters|Foam/.test(p.k)||p.z=='plug', c=new T.Color(col[p.z]); if(dev){ c.set(p.z=='plug'?'#d9dde2':/^J[BS]/.test(p.k)?'#ffd84a':'#5b6570'); if(/Emergency/.test(p.k))c.set('#d92b22'); if(p.k=='REF_Battery')c.set('#8f3a34') }
 const m=new T.Mesh(g,new T.MeshLambertMaterial({color:c,side:T.DoubleSide,transparent:true,opacity:1})); m.userData=p; (dev?solid:ghost).push(m);
 grp(p.z=='doorR'?'dr':p.z=='doorL'?'dl':p.m||'fix').add(m); meshes.push(m) }
// ---- cables: every conductor is its own tube, twisted inside its bundle
const V=a=>new T.Vector3(...a), GND=/^(GND|B0)$/, cab={};
function strandMat(c,sig){ return new T.MeshLambertMaterial({color:GND.test(sig)?'#59616b':GC[c.g][0]}) }
function spine(P){ const c=new T.CatmullRomCurve3(P.map(V),false,'centripetal'), n=Math.max(8,Math.round(c.getLength()/4)); c.arcLengthDivisions=n*3; return c.getSpacedPoints(n) }
function tube(pts,r,seg,geo){ const n=pts.length, pos=new Float32Array(n*seg*3), t=new T.Vector3(),u=new T.Vector3(),w=new T.Vector3(); let N0=null;
 for(let i=0;i<n;i++){ t.subVectors(pts[Math.min(i+1,n-1)],pts[Math.max(i-1,0)]).normalize(); if(!N0){N0=new T.Vector3(Math.abs(t.z)<.9?0:1,0,Math.abs(t.z)<.9?1:0)} u.copy(N0).addScaledVector(t,-N0.dot(t)).normalize(); N0.copy(u); w.crossVectors(t,u);
  for(let j=0;j<seg;j++){const a=j/seg*6.2832,c=Math.cos(a)*r,s=Math.sin(a)*r,k=(i*seg+j)*3; pos[k]=pts[i].x+u.x*c+w.x*s;pos[k+1]=pts[i].y+u.y*c+w.y*s;pos[k+2]=pts[i].z+u.z*c+w.z*s} }
 if(geo){geo.attributes.position.array.set(pos);geo.attributes.position.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();return geo}
 const ix=[]; for(let i=0;i<n-1;i++)for(let j=0;j<seg;j++){const a=i*seg+j,b=i*seg+(j+1)%seg; ix.push(a,b,a+seg,b,b+seg,a+seg)}
 const g=new T.BufferGeometry(); g.setAttribute('position',new T.BufferAttribute(pos,3)); g.setIndex(ix); g.computeVertexNormals(); return g }
function strands(c,pts,A,Bt){ const n=c.w.length, tot=pts.length; let ro=n==1?0:n==2?Math.max(...c.w.map(w=>w[2]))/2*1.02:Math.max(.1,c.r-c.w[0][2]/2); const out=c.w.map(()=>[]); const t=new T.Vector3(),u=new T.Vector3(),w=new T.Vector3(); let N0=null;
 for(let i=0;i<tot;i++){ t.subVectors(pts[Math.min(i+1,tot-1)],pts[Math.max(i-1,0)]).normalize(); if(!N0)N0=new T.Vector3(Math.abs(t.z)<.9?0:1,0,Math.abs(t.z)<.9?1:0); u.copy(N0).addScaledVector(t,-N0.dot(t)).normalize(); N0.copy(u); w.crossVectors(t,u);
  for(let k=0;k<n;k++){ const inner=n>7&&k>=8, m=n>7?(inner?n-8:8):n, a=k/m*6.2832+i*.22, r=inner?ro*.35:ro, p=pts[i].clone().addScaledVector(u,Math.cos(a)*r).addScaledVector(w,Math.sin(a)*r);
   if(A){const f=Math.max(0,1-i/3.5); if(f)p.lerp(V(A[k]).add(pts[i].clone().sub(pts[0])),f*f*(3-2*f))} if(Bt){const f=Math.max(0,1-(tot-1-i)/3.5); if(f)p.lerp(V(Bt[k]).add(pts[i].clone().sub(pts[tot-1])),f*f*(3-2*f))} out[k].push(p) } } return out }
const add=(c,pts,A,Bt,g,o)=>{ const segs=c.w[0][2]>2?8:6; strands(c,pts,A,Bt).forEach((q,k)=>{ const m=new T.Mesh(tube(q,c.w[k][2]/2,segs),strandMat(c,c.w[k][0])); m.userData={cable:c.id,sig:c.w[k][0]}; grp(g).add(m); o.m.push(m); meshes.push(m) }) };
for(const c of D.cables){ const o=cab[c.id]={c,m:[],p:spine(c.P)}; const fx=c.id in D.FL; add(c,o.p,c.a,fx?null:c.b,'fix',o); if(c.id=='U02'){ add(c,spine(D.UP),null,null,'up',o); add(c,spine(D.TI),null,null,'ti',o) } }
// flexible loops: constant length, sag solved for the current lift
function loop(A,Bq,Len){ const f=h=>new T.CubicBezierCurve3(A,A.clone().add(V([-6,0,-h])),Bq.clone().add(V([2,0,-h*.9])),Bq); let a=0,b=260; for(let i=0;i<16;i++){const m=(a+b)/2; f(m).getLength()<Len?a=m:b=m} return f(a).getSpacedPoints(26) }
const FX=[['U02',V([181,145,158])],['P25',V([176,122,168])]].map(([id,b])=>{const o=cab[id],n0=o.m.length; add(o.c,loop(o.p[o.p.length-1],b,D.FL[id]),null,null,'fix',o); return {id,b,o,ms:o.m.slice(n0)}});
// current beads
const bead=new T.InstancedMesh(new T.SphereGeometry(1,10,8),new T.MeshBasicMaterial({color:'#fff'}),700), BL=[]; bead.frustumCulled=false; S.add(bead);
for(const c of D.cables)if(c.I.peak>.05){ const o=cab[c.id],pts=o.p,n=Math.max(2,Math.round(c.L/34)); for(let i=0;i<n;i++)BL.push({c,pts,f:i/n,r:c.r+1.1}) }
// ---- pose (same mechanism as the R7 model page)
const K=D.K, st={dr:0,dl:0,up:0,ti:0}, goal={...st}, M=(x,z,a,dx,dz)=>new T.Matrix4().makeTranslation(x+dx,0,z+dz).multiply(new T.Matrix4().makeRotationY(-a)).multiply(new T.Matrix4().makeTranslation(-x,0,-z)), T0=Math.atan2(K.ZT-K.ZB,K.X0-K.XF);
const setM=(k,m)=>{if(G[k]){G[k].matrix.copy(m);G[k].matrixWorldNeedsUpdate=true}};
function pose(){ const dz=st.up,th=Math.asin(Math.sin(T0)+dz/K.L),x=K.XF+K.L*Math.cos(th),dx=x-K.X0,LK=36.580301720679415,ex=x-K.XS,ez=K.ZB-K.ZS,d=Math.hypot(ex,ez),q=(K.RC**2-LK**2+d*d)/2/d,h=Math.sqrt(Math.max(0,K.RC**2-q*q)),px=K.XS+(q*ex-h*ez)/d,pz=K.ZS+(q*ez+h*ex)/d,px0=K.XS+K.RC*Math.cos(K.P0),pz0=K.ZS+K.RC*Math.sin(K.P0),lk=Math.atan2(pz-K.ZB,px-x)-Math.atan2(pz0-K.ZB,px0-K.X0),mx=(K.XF+K.X0)/2,mz=(K.ZB+K.ZT)/2,t=st.ti*rad;
 setM('a1',M(mx,mz,th-T0,dx/2,dz/2)); setM('a2',M(mx,mz,T0-th,dx/2,dz/2)); setM('sb',M(0,0,0,dx,0)); setM('st',M(0,0,0,dx,dz)); setM('up',M(0,0,0,0,dz)); setM('lk',M(K.X0,K.ZB,lk,dx,0)); setM('cr',M(K.XS,K.ZS,Math.atan2(pz-K.ZS,px-K.XS)-K.P0,0,0)); setM('ti',M(157,232,-t,0,dz)); setM('pi',M(157,168,2.2*t,0,dz));
 for(const [k,y,g] of [['dr',-20,1],['dl',280,-1]])setM(k,new T.Matrix4().makeTranslation(0,y,13).multiply(new T.Matrix4().makeRotationX(st[k]*rad*g)).multiply(new T.Matrix4().makeTranslation(0,-y,-13)));
 for(const f of FX){ const p=loop(f.o.p[f.o.p.length-1],f.b.clone().add(V([0,0,dz])),D.FL[f.id]); strands(f.o.c,p,null,null).forEach((q,k)=>tube(q,f.o.c.w[k][2]/2,f.o.c.w[0][2]>2?8:6,f.ms[k].geometry)) } }
function paint(){ for(const id in cab){ const {c,m}=cab[id], on=live(id); for(const x of m){ x.visible=vis[c.g]&&(!only||sel==id); const dead=!on||(id=='P02'&&0)||(state=='safe'||state=='fold')&&x.userData.sig=='LOOP'; x.material.color.set(sel==id?'#ffe36b':dead?'#4a5058':GND.test(x.userData.sig)?'#6b747f':GC[c.g][0]); x.material.emissive.set(sel==id?'#5a4a00':dead?'#000':GND.test(x.userData.sig)?'#000':new T.Color(GC[c.g][0]).multiplyScalar(.28)) } }
 const o=+$('gh').value/100; for(const m of ghost){m.material.opacity=o;m.visible=o>.01;m.material.depthWrite=o>.95} for(const m of solid){m.material.opacity=1} dirty=1 }
let only=false, az=-.9, el=.75, dist=1250, tx=172, ty=130, tz=80, dirty=1, clock=0, prev=0; const mat=new T.Matrix4();
function beads(dt){ let i=0,mv=0; for(const b of BL){ const I=amp(b.c); let s=0,p; if(I>.02&&live(b.c.id)&&vis[b.c.g]&&(!only||sel==b.c.id)){ if(!calm)b.f=(b.f+dt*(.02+.05*Math.sqrt(I))*120/b.c.L)%1; const x=b.f*(b.pts.length-1),k=Math.floor(x); p=b.pts[k].clone().lerp(b.pts[Math.min(k+1,b.pts.length-1)],x-k); s=b.r; mv=1 } else p=b.pts[0]; mat.makeScale(s,s,s).setPosition(p); bead.setMatrixAt(i++,mat) } bead.count=i; bead.instanceMatrix.needsUpdate=true; return mv }
function draw(){ const w=cv.clientWidth,h=cv.clientHeight; if(cv.width!=Math.round(w*R.getPixelRatio())||cv.height!=Math.round(h*R.getPixelRatio()))R.setSize(w,h,false); C.aspect=w/h; const k=dist*(w<h*1.15?h*1.15/w:1); C.position.set(tx+k*Math.cos(el)*Math.cos(az),ty+k*Math.cos(el)*Math.sin(az),tz+k*Math.sin(el)); C.lookAt(tx,ty,tz); C.updateProjectionMatrix(); R.render(S,C) }
let seen=true; const io=new IntersectionObserver(e=>seen=e[0].isIntersecting); io.observe(cv);
function tick(now){ const dt=Math.min(.05,(now-prev)/1000||0); prev=now; let mv=0; for(const k in goal){const d=goal[k]-st[k]; if(Math.abs(d)>.05){st[k]+=calm?d:d*.14;mv=1}else st[k]=goal[k]} if(mv){pose();dirty=1} if(seen){ if(beads(dt)&&!calm)dirty=1; if(dirty){dirty=0;draw()} } requestAnimationFrame(tick) }
// ---- controls
const lab={dr:v=>Math.round(v)+'°',dl:v=>Math.round(v)+'°',up:v=>Math.round(v)+' มม.',ti:v=>v>0?'ก้ม '+Math.round(v)+'°':v<0?'เงย '+Math.round(-v)+'°':'ตรง'};
const set=o=>{for(const k in o)if(k in goal){goal[k]=+o[k];$(k).value=o[k];$('o'+k).textContent=lab[k](+o[k])} if(o.az!=null){az=o.az;el=o.el;dist=o.d;tx=o.x??172;ty=o.y??130;tz=o.z??80} dirty=1};
for(const k in goal)$(k).addEventListener('input',e=>set({[k]:e.target.value})); const gh=()=>{$('ogh').textContent=$('gh').value+'%';paint()}; $('gh').addEventListener('input',gh);
const VW=[['ทั้งตัว',{dr:90,dl:90,az:-.9,el:.75,d:1250}],['มองจากบน',{dr:90,dl:90,az:-1.5708,el:1.5,d:1150}],['โซนแบต (ซ้าย)',{dl:90,az:1.35,el:.55,d:720,x:200,y:200,z:60}],['โซนจ่ายไฟ (ขวา)',{dr:90,az:-1.7,el:.5,d:700,x:190,y:60,z:75}],['โซนควบคุม (หน้า)',{dr:90,dl:90,az:.15,el:.8,d:760,x:290,y:150,z:80}],['ยกกล้องสุด',{dr:0,dl:0,up:55,ti:25,az:-1.2,el:.3,d:1350,z:150}]];
$('vs').innerHTML=VW.map((v,i)=>`<button id="v${i}">${v[0]}</button>`).join(''); VW.forEach((v,i)=>$('v'+i).addEventListener('click',()=>set({up:0,ti:0,...v[1]})));
$('ss').innerHTML=Object.keys(ST).map(k=>`<button id="s_${k}">${ST[k][0]}</button>`).join(''); for(const k in ST)$('s_'+k).addEventListener('click',()=>{state=k; set(k=='lift'?{up:55}:k=='safe'||k=='off'||k=='run'?{up:0}:k=='fold'?{up:0}:{}); if(k=='fold'&&st.up<5){st.up=55;pose()} upd()});
$('gs').innerHTML=Object.entries(GC).map(([k,v])=>`<label for="g_${k}"><input type="checkbox" id="g_${k}" checked><i style="background:${v[0]}"></i>${v[1]}</label>`).join('')+'<label for="only"><input type="checkbox" id="only">เฉพาะเส้นที่เลือก</label>';
for(const k in GC)$('g_'+k).addEventListener('change',e=>{vis[k]=e.target.checked;paint()}); $('only').addEventListener('change',e=>{only=e.target.checked&&!!sel;paint()});
$('cs').innerHTML='<option value="">แตะสายในแบบ หรือเลือกที่นี่</option>'+D.cables.map(c=>`<option value="${c.id}">${c.id} ${c.n}</option>`).join(''); $('cs').addEventListener('change',e=>pick(e.target.value||null));
const awg=c=>{const m={};c.w.forEach(w=>m[w[1]]=(m[w[1]]||0)+1);return Object.entries(m).map(([a,n])=>+a?n+' × '+a:'USB').join(', ')};
function info(){ const c=sel&&cab[sel].c; if(!c){$('info').innerHTML='<p style="color:var(--mut);margin:8px 0">แตะสายเพื่อดูว่าต่อจากขั้วไหนไปขั้วไหน ใช้สายเบอร์อะไร และตัดยาวเท่าไร</p>';return}
 const I=amp(c); $('info').innerHTML=`<dl><dt>จาก</dt><dd>${c.f}</dd><dt>ถึง</dt><dd>${c.t}</dd><dt>เส้น</dt><dd>${c.w.map(w=>w[0]).join(', ')}</dd><dt>ขนาด</dt><dd>${awg(c)}${c.w[0][1]?' AWG':''}</dd><dt>ตัดยาว</dt><dd>${c.id=='P24'||c.id=='P25'?'ใช้สายติดเซอร์โว 300 มม.':c.cut+' มม.'}</dd><dt>ตอนนี้</dt><dd>${live(c.id)?(I>.02?I.toFixed(2)+' A':'มีไฟ กระแสน้อยมาก'):'ไม่มีไฟ'}</dd>${c.note?`<dt>หมายเหตุ</dt><dd>${c.note}</dd>`:''}</dl>` }
function pick(id){ sel=id; if(!id)only=false; $('only').checked=only; $('cs').value=id||''; $('tag').textContent=id?id+' '+cab[id].c.n:''; document.querySelectorAll('#tb tr').forEach(r=>r.classList.toggle('on',r.dataset.i==id)); info(); paint() }
function upd(){ for(const k in ST)$('s_'+k).setAttribute('aria-pressed',k==state); const t=D.tot[state]; $('ra').textContent=t.total.toFixed(1)+' A จากแบต · '+Math.round(t.W)+' W'; $('rt').textContent=ST[state][1]; info(); paint(); sld() }
// ---- one-line diagram
function sld(){ const on=(id)=>live(id), W=(id,d,g,w=4)=>`<path d="${d}" fill="none" stroke="${on(id)?GC[g][0]:'#9aa1a9'}" stroke-width="${w}" ${on(id)?'':'stroke-dasharray="3 6"'} stroke-linejoin="round"/>`;
 const bx=(x,y,w,h,a,b,f)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="6" fill="${f||'var(--bg)'}" stroke="var(--ink)" stroke-width="1.5"/><text x="${x+w/2}" y="${y+h/2+(b?-3:5)}" text-anchor="middle" font-size="15" font-weight="700" fill="${f?'#101418':'var(--ink)'}">${a}</text>${b?`<text x="${x+w/2}" y="${y+h/2+16}" text-anchor="middle" font-size="13" fill="${f?'#101418':'var(--mut)'}">${b}</text>`:''}`;
 const A=(x,y,id)=>{const v=amp(cab[id].c);return `<text x="${x}" y="${y}" font-size="13" font-weight="700" fill="var(--ink)">${on(id)?(v?v.toFixed(v<1?2:1):'0')+' A':'0 A'}</text>`}, k=state!='fold'&&state!='safe'&&state!='off';
 $('sld').innerHTML=W('P01','M130 60H190','bat',6)+W('P02','M290 60H340','bat',6)+W('P03','M440 60H490','bat',6)+W('P05','M610 60H1130','bat',6)+A(140,48,'P01')
 +bx(20,32,110,56,'แบต 4S','2200 mAh','#ff8a80')+bx(190,32,100,56,'ฟิวส์','15 หรือ 20 A')+bx(340,32,100,56,'ตัวตัดไฟ','ดึงด้วยมือ')+bx(490,32,120,56,'สวิตช์หลัก','ปุ่มจอสั่ง')+`<text x="1130" y="48" text-anchor="end" font-size="14" fill="var(--mut)">ขั้วแยกไฟ E33</text>`
 +W('P07','M690 60V130','bat')+bx(630,130,120,54,'บัค 5 V','ESP32')+A(700,118,'P07')+W('P26','M690 184V240','v5')+bx(630,240,120,54,'ESP32','เซนเซอร์ JB')
 +W('P08','M830 60V130','bat')+bx(770,130,120,54,'บัค 5 V','Pi')+A(840,118,'P08')+W('P27','M830 184V240','v5')+bx(770,240,120,54,'Pi 5','กล้อง จอ อากาศ')
 +W('P09','M1040 60V130','bat')+bx(980,130,120,54,'บัค 6 V','5 A')+A(1050,118,'P09')+W('P19','M1070 184V240','v6')+bx(1000,240,150,54,'แผงเซอร์โว JS','ยก และ ก้มเงย')+W('P20','M1010 184V210H960V330H700V372','v6')
 +W('P10','M625 60V350H550V372','bat')+A(520,340,'P10')+bx(480,372,300,64,'รีเลย์ K1 สองขั้ว',k?'ดูดอยู่ หน้าสัมผัสต่อ':'ปล่อย หน้าสัมผัสขาด',k?'#ffd84a':'#c9ced4')
 +`<path d="M480 404H400" stroke="${k?GC.v5[0]:'#9aa1a9'}" stroke-width="4" ${k?'':'stroke-dasharray="3 6"'}/>`+bx(270,376,130,56,'ปุ่มฉุกเฉิน',k||state=='off'?'ปกติ (NC ต่อ)':'กดอยู่ (ขาด)',state=='fold'||state=='safe'?'#ff8a80':'')+W('S01','M335 376V312H600V280H630','v5',3)
 +W('P11','M550 436V480H470','bat')+bx(340,453,130,54,'บัค 12 V','8 A')+W('P13','M340 470H250','v12')+bx(90,440,160,50,'ไดรเวอร์ + ล้อ × 2')+A(262,462,'P13')+W('P15','M340 494H300V526H250','v12')+bx(90,502,160,46,'พัดลมดูด')+A(262,546,'P15')
 +W('P21','M700 436V480H860','v6')+bx(860,453,160,54,'มอเตอร์แปรง','ผ่าน MOSFET')+A(790,472,'P21') }
// ---- tables
$('tb').innerHTML=D.cables.map(c=>`<tr data-i="${c.id}"><td><i style="background:${GC[c.g][0]}"></i>${c.id} ${c.n}</td><td>${c.f}</td><td>${c.t}</td><td class="n">${awg(c)}</td><td class="n">${c.id=='P24'||c.id=='P25'?'สายเซอร์โว 300':c.cut}</td><td class="n">${c.cap&&c.ipk>.05?c.ipk.toFixed(1)+' / '+c.cap:'น้อยมาก'}</td><td class="n">${c.cap&&c.ipk>.05?Math.round(c.dv):'–'}</td><td>${c.c.filter(Boolean).join(' ถึง ')}</td></tr>`).join('');
$('tb').addEventListener('click',e=>{const r=e.target.closest('tr');if(!r)return;pick(r.dataset.i);$('st').scrollIntoView({behavior:calm?'auto':'smooth'})});
$('pn').innerHTML=[['ล้อซ้าย IN1 / IN2','25 / 26','4 / 5','DRV8871 ซ้าย'],['ล้อขวา IN1 / IN2','27 / 33','6 / 7','DRV8871 ขวา'],['เอนโคดเดอร์ซ้าย A / B','13 / 14','11 / 12','ผ่าน JB'],['เอนโคดเดอร์ขวา A / B','16 / 17','13 / 14','ผ่าน JB'],['พัดลม / แปรง','32 / 4','21 / 16','บอร์ด MOSFET'],['เซอร์โวยก / ก้มเงย','18 / 19','17 / 18','แผง JS'],['I2C SDA / SCL','21 / 22','8 / 9','TCA9548A บน JB: ToF 4 ตัว และ IMU'],['TRIG / ECHO ซ้าย / ECHO ขวา','2 / 5 / 15','15 / 41 / 42 (เคยตัดออก)','HC-SR04 ผ่านตัวแบ่งแรงดันบน JB'],['วัดแบต','36','10','วงจรล็อกไฟ E20'],['PWR_SENSE / HOLD','39 / 23','ยังไม่กำหนด','วงจรล็อกไฟ E20'],['ESTOP_SENSE','34','ยังไม่กำหนด','รีเลย์ K1'],['PI_DONE','35','ยังไม่กำหนด','Pi GPIO26'],['คุยกับ Pi','USB','UART 43 / 44','Pi 5']].map(r=>'<tr>'+r.map(x=>`<td>${x}</td>`).join('')+'</tr>').join('');
document.querySelectorAll('.stack tbody tr').forEach(r=>[...r.cells].forEach((c,i)=>c.dataset.l=r.closest('table').rows[0].cells[i].textContent));
$('fx').innerHTML=['<b>เลื่อนฟิวส์ E21 ถอยหลัง 14 มม.</b> เดิมห่างตัวตัดไฟ 2 มม. สาย 14 AWG เลี้ยวไม่ได้','<b>บากชั้นจ่ายไฟ T12 เพิ่ม 26 × 13 มม.</b> หลังรีเลย์ ให้สาย K1 ลงไปหาบัค 12 V','<b>เปลี่ยน K1 เป็นรีเลย์สองขั้ว 5 V</b> ขั้วหนึ่งตัดบัค 12 V อีกขั้วตัดแปรง และย้ายขั้วสัญญาณไปด้านหน้า เพราะด้านขวาติดขั้วแยกไฟ 4 มม.','<b>เพิ่มแผงเซนเซอร์ JB 54 × 34 มม.</b> ข้าง ESP32 ฝั่งซ้าย มี TCA9548A ตัวแบ่งแรงดัน ECHO และจุดรวม 3.3 V','<b>เพิ่มแผงเซอร์โว JS 24 × 20 มม.</b> พร้อมตัวเก็บประจุ 1000 µF','<b>ใช้หัว USB งอ 90° ที่ ESP32</b> หัวตรงชนปลั๊กบนหัว GPIO ของ Pi','<b>สาย HC-SR04 ซ้ายต้องบัดกรีตรง</b> ปลั๊กหัว 2.54 ชนฐาน ESP32'].map(x=>`<li>${x}</li>`).join('');
$('op').innerHTML=['ชุดยกของ R7 ในหน้านี้วาดย่อจากตำแหน่งแกน เพราะยังไม่มีไฟล์ CAD ช่วงสายที่ผ่านในชุดยกจึงเป็นแนวประมาณ','กระแสทุกค่าเป็นการคำนวณจากโหลดประมาณการ ยังไม่เคยวัดบนหุ่น','รุ่น ESP32: แบบใช้ฐาน WROOM 38 ขา เฟิร์มแวร์เป็น S3','ฟิวส์ 15 หรือ 20 A สาย 14 AWG ใช้ได้ทั้งสองค่า','ตำแหน่งสายออกของพัดลมและขั้วจริงของฟิวส์ ตัวตัดไฟ และบอร์ดบัค','ราง 6 V พีค 8 A เกินบัค 5 A ถ้าแปรงติดพร้อมเซอร์โวค้างสองตัว'].map(x=>`<li>${x}</li>`).join('');
// ---- pointer
const pt=new Map(); let moved=0,pd=0;
cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);pt.set(e.pointerId,[e.clientX,e.clientY]);moved=0});
cv.addEventListener('pointermove',e=>{const p=pt.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];moved+=Math.abs(dx)+Math.abs(dy);pt.set(e.pointerId,[e.clientX,e.clientY]);
 if(pt.size==1){ if(e.shiftKey){const k=dist/900;tx+=(dx*Math.sin(az))*k*.6+dy*Math.cos(az)*k*-.6;ty+=(-dx*Math.cos(az))*k*.6-dy*Math.sin(az)*k*.6}else{az-=dx*.007;el=Math.max(-1.45,Math.min(1.5,el+dy*.007))} }else{const[a,b]=[...pt.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pd)dist=Math.max(200,Math.min(3000,dist*pd/d));pd=d}dirty=1});
const end=e=>{pt.delete(e.pointerId);pd=0}; cv.addEventListener('pointercancel',end);
cv.addEventListener('pointerup',e=>{end(e);if(moved>6)return;const r=cv.getBoundingClientRect(),q=new T.Raycaster(),op=+$('gh').value/100; let best=null; for(const [ox,oy] of [[0,0],[3,0],[-3,0],[0,3],[0,-3]]){ q.setFromCamera({x:(e.clientX+ox-r.left)/r.width*2-1,y:1-(e.clientY+oy-r.top)/r.height*2},C); const h=q.intersectObjects(meshes.filter(m=>m.visible&&(m.userData.cable||m.material.opacity>.5)))[0]; if(h&&(h.object.userData.cable||!best)){best=h.object;if(best.userData.cable)break} }
 if(best?.userData.cable)pick(best.userData.cable); else {pick(null); $('tag').textContent=best?best.userData.n:''}});
cv.addEventListener('wheel',e=>{e.preventDefault();dist=Math.max(200,Math.min(3000,dist*Math.exp(e.deltaY*.001)));dirty=1},{passive:false});
cv.addEventListener('keydown',e=>{const k={ArrowLeft:[-.1,0],ArrowRight:[.1,0],ArrowUp:[0,.1],ArrowDown:[0,-.1]}[e.key];if(k){az+=k[0];el=Math.max(-1.45,Math.min(1.5,el+k[1]));dirty=1;e.preventDefault()}});
const ro=new ResizeObserver(()=>dirty=1); ro.observe(cv);
set({...VW[0][1],up:0,ti:0}); Object.assign(st,goal); pose(); gh(); upd(); $('tag').textContent=''; requestAnimationFrame(tick);
}</script></body></html>'''
H=H.replace('__D__',D).replace('__B__',B); open('index.html','w',encoding='utf8').write(H); print(round(len(H)/1e6,2),'MB')
