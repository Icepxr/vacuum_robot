import json
D=open('mesh.json',encoding='utf8').read(); B=open('mesh.b64').read()
H='''<!DOCTYPE html>
<html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARIA R6 ประตูคู่ เสา scissor</title>
<meta name="claude:search" content="โมเดล 3D แบบโต้ตอบของหุ่น ARIA R6 เปิดประตูซ้ายขวา ยกเสา scissor ก้มเงยหัวกล้อง และแยกดูโซนอุปกรณ์ตามสี. Interactive 3D viewer of a robot vacuum redesign with symmetric side doors, a one-stage scissor camera mast and colour-coded component zones.">
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@400;500;700&display=swap');
:root{color-scheme:light dark;--bg:light-dark(#fff,#111318);--ink:light-dark(#15171c,#f2f3f5);--mut:light-dark(#5a6070,#a4abba);--line:light-dark(#d9dce3,#2d323d);--stage:light-dark(#dfe3ea,#1d212a);--acc:#e2483d}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}html,body{height:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 'IBM Plex Sans Thai',Thonburi,sans-serif;overflow-x:clip}
main{display:grid;grid-template-columns:minmax(0,1fr) 350px;min-height:100%}
#st{position:sticky;top:0;height:100vh;background:var(--stage);overflow:hidden}
canvas{display:block;width:100%;height:100%;touch-action:none;cursor:grab}
h1{font-size:clamp(24px,3vw,34px);line-height:1.1;margin:0;position:absolute;left:22px;top:18px;pointer-events:none}
#read{position:absolute;left:22px;bottom:16px;pointer-events:none;font-size:15px;color:var(--mut)}#read b{display:block;font-size:30px;line-height:1.1;color:var(--ink);font-variant-numeric:tabular-nums}
#name{position:absolute;right:16px;top:20px;background:var(--bg);padding:4px 12px;border-radius:6px;font-size:14px;pointer-events:none}#name:empty{display:none}
aside{padding:20px;display:grid;gap:18px;align-content:start}
h2{font-size:17px;margin:0 0 8px}
label.s{display:grid;grid-template-columns:1fr auto;font-size:15px}label.s output{font-weight:700;font-variant-numeric:tabular-nums}
input[type=range]{grid-column:1/-1;width:100%;height:32px;margin:0;accent-color:var(--acc)}
.b{display:grid;grid-template-columns:1fr 1fr;gap:8px}
button{font:inherit;font-size:15px;min-height:44px;border:1px solid var(--line);border-radius:8px;background:none;color:var(--ink);cursor:pointer;padding:4px 10px}button:hover{border-color:var(--ink)}
:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.z{display:grid;grid-template-columns:1fr 1fr;gap:0 10px}.z label{display:flex;align-items:center;gap:8px;min-height:40px;font-size:15px;cursor:pointer}.z input{width:18px;height:18px;margin:0;flex:none}.z i{width:14px;height:14px;border-radius:3px;flex:none}
p{margin:0;font-size:14px;color:var(--mut)}
@media(max-width:800px){main{display:block}#st{position:sticky;height:56vh;z-index:1}aside{padding:16px}}
</style></head><body><main>
<section id="st"><h1>ARIA R6</h1><div id="name" aria-live="polite">กำลังโหลดแบบ</div><canvas id="cv" tabindex="0" aria-label="แบบ 3 มิติของหุ่น ลากเพื่อหมุน เลื่อนล้อเพื่อซูม"></canvas><div id="read"><b id="hl"></b>เลนส์สูงจากพื้น</div></section>
<aside>
<div><h2>ท่าของหุ่น</h2><div class="b" id="ps"></div></div>
<div><label class="s" for="dr">ประตูขวา <output id="odr"></output><input type="range" id="dr" min="0" max="90" value="0"></label>
<label class="s" for="dl">ประตูซ้าย <output id="odl"></output><input type="range" id="dl" min="0" max="90" value="90"></label>
<label class="s" for="up">ยกเสา <output id="oup"></output><input type="range" id="up" min="0" max="100" value="0"></label>
<label class="s" for="ti">ก้ม / เงย <output id="oti"></output><input type="range" id="ti" min="-35" max="35" value="0"></label></div>
<div><h2>โซนอุปกรณ์</h2><div class="z" id="zs"></div></div>
<p>ลากเพื่อหมุน เลื่อนล้อหรือจีบเพื่อซูม แตะชิ้นงานเพื่อดูชื่อ มิเตอร์น้ำในฉากเป็นขนาดตัวอย่าง (กว้าง 100 สูง 60 มม.) เพราะยังไม่มีค่าวัดจริง สายไฟไม่ได้แสดงในแบบ</p>
</aside></main>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>{
const D=__D__;
const bin=Uint8Array.from(atob(document.currentScript.nextElementSibling?.textContent||''),c=>c.charCodeAt(0));
}</script>
<script type="text/plain" id="mesh">__B__</script>
<script>{
const D=__D__, $=i=>document.getElementById(i), T=THREE, rad=Math.PI/180;
const s=atob($('mesh').textContent.trim()), raw=new Uint8Array(s.length); for(let i=0;i<s.length;i++)raw[i]=s.charCodeAt(i);
const cv=$('cv'), R=new T.WebGLRenderer({canvas:cv,antialias:true,alpha:true}); R.setPixelRatio(Math.min(devicePixelRatio,2));
const S=new T.Scene(), C=new T.PerspectiveCamera(32,1,20,6000); C.up.set(0,0,1);
S.add(new T.HemisphereLight(0xffffff,0x8890a0,.75)); const L=new T.DirectionalLight(0xffffff,.65); L.position.set(500,-700,1200); S.add(L); const L2=new T.DirectionalLight(0xffffff,.25); L2.position.set(-600,700,300); S.add(L2);
const G={}, grp=k=>{ if(!G[k]){const o=new T.Group(), n=new T.Group(); o.add(n); S.add(o); G[k]={o,n}} return G[k].n };
const col=Object.fromEntries(D.zones.map(z=>[z[0],z[2]])), meshes=[], on={};
const mv=p=>p.z=='doorR'||p.z=='doorL'?p.z:p.m;
for(const p of D.parts){ const q=new Uint16Array(raw.buffer,p.a,p.v*3), ix=new Uint16Array(raw.buffer,p.a+p.v*6,p.f*3), v=new Float32Array(p.v*3);
 for(let i=0;i<v.length;i++)v[i]=q[i]*p.s+p.o[i%3];
 let g=new T.BufferGeometry(); g.setAttribute('position',new T.BufferAttribute(v,3)); g.setIndex(new T.BufferAttribute(ix,1)); g=g.toNonIndexed(); g.computeVertexNormals();
 const c=new T.Color(col[p.z]); if(p.n=='Wheels'||p.n=='Camera'||p.n=='Blower'||p.n.startsWith('Servo'))c.set('#30343c'); else if(p.n=='Emergency Stop')c.set('#d92b22'); else if(!p.r&&['bat','pow','ctl','drv'].includes(p.z))c.lerp(new T.Color('#fff'),.45);
 const m=new T.Mesh(g,new T.MeshLambertMaterial({color:c,flatShading:true,side:T.DoubleSide})); m.userData=p; grp(mv(p)).add(m); meshes.push(m) }
const mtr=new T.Group(), cy=new T.Mesh(new T.CylinderGeometry(50,50,60,48),new T.MeshLambertMaterial({color:'#1c39c4'})), lb=new T.Mesh(new T.BoxGeometry(24,74,1),new T.MeshLambertMaterial({color:'#fff'})); cy.rotation.x=Math.PI/2; lb.position.z=30.6; mtr.add(cy,lb); mtr.position.set(512,130,27.4); S.add(mtr);
const fl=new T.Mesh(new T.CircleGeometry(900,64),new T.MeshBasicMaterial({color:'#8a93a5',transparent:true,opacity:.16})); fl.position.set(172,130,-2.8); S.add(fl);
const ray=new T.Line(new T.BufferGeometry(),new T.LineDashedMaterial({color:'#e2483d',dashSize:10,gapSize:6})); S.add(ray);
// kinematics of the mast (same equations as the calculation sheet)
const LL=93,A=36.51,X0=10,XM=157,ZT=118.5,ZB=ZT-H(10*rad),AX=232,ZS=168;
function phi(t){return Math.acos((LL/2*Math.cos(t)-X0)/A)} function H(t){return 2*A*Math.sin(phi(t))+LL*Math.sin(t)}
const st={dr:0,dl:0,up:0,ti:0}, goal={dr:0,dl:0,up:0,ti:0};
const put=(k,x,z,a,x1,z1)=>{ const g=G[k]; if(!g)return; g.n.position.set(-x,0,-z); g.o.position.set(x1,0,z1); g.o.rotation.set(0,-a,0) };
function pose(){ const t0=10*rad,t=(10+55*st.up/100)*rad,p0=phi(t0),p=phi(t),h0=H(t0),h=H(t),dz=h-h0,zt0=ZT,zt=ZT+dz,m0=ZB+h0/2,m1=ZB+h/2;
 put('a1',XM,m0,t-t0,XM,m1); put('a2',XM,m0,-(t-t0),XM,m1); put('mid',XM,m0,0,XM,m1);
 put('gbr',XM+10,ZB,p-p0,XM+10,ZB); put('gbl',XM-10,ZB,-(p-p0),XM-10,ZB); put('gtr',XM+10,zt0,-(p-p0),XM+10,zt); put('gtl',XM-10,zt0,p-p0,XM-10,zt);
 const hx0=LL/2*Math.cos(t0),hx=LL/2*Math.cos(t),q0=A*Math.sin(p0),q=A*Math.sin(p);
 put('pll',XM-hx0,ZB+q0,0,XM-hx,ZB+q); put('plr',XM+hx0,ZB+q0,0,XM+hx,ZB+q); put('pul',XM-hx0,zt0-q0,0,XM-hx,zt-q); put('pur',XM+hx0,zt0-q0,0,XM+hx,zt-q);
 put('up',0,0,0,0,dz); put('tilt',XM,AX,-st.ti*rad,XM,AX+dz); put('pin',XM,ZS,st.ti*2.2*rad,XM,ZS+dz);
 for(const [k,y,g] of [['doorR',-20,1],['doorL',280,-1]]){ const a=(k=='doorR'?st.dr:st.dl)*rad*g; G[k].n.position.set(0,-y,-13); G[k].o.position.set(0,y,13); G[k].o.rotation.set(a,0,0) }
 const z=AX+dz,c=Math.cos(st.ti*rad),n=Math.sin(st.ti*rad),l=420; ray.geometry.setFromPoints([new T.Vector3(XM+20*c,130,z-20*n),new T.Vector3(XM+l*c,130,z-l*n)]); ray.computeLineDistances(); ray.visible=on.head!==false;
 $('hl').textContent=((z+2.65)/10).toFixed(1)+' ซม.';
}
const lab={dr:v=>Math.round(v)+'°',dl:v=>Math.round(v)+'°',up:v=>Math.round(H((10+55*v/100)*rad)-H(10*rad))+' มม.',ti:v=>v>0?'ก้ม '+Math.round(v)+'°':v<0?'เงย '+Math.round(-v)+'°':'ตรง'};
let az=-0.75,el=.5,dist=1500,tx=172,ty=130,tz=120,dirty=1; const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
function draw(){ const w=cv.clientWidth,h=cv.clientHeight; if(cv.width!=Math.round(w*R.getPixelRatio())||cv.height!=Math.round(h*R.getPixelRatio()))R.setSize(w,h,false); C.aspect=w/h; const k=dist*(w<h*1.15?h*1.15/w:1); C.position.set(tx+k*Math.cos(el)*Math.cos(az),ty+k*Math.cos(el)*Math.sin(az),tz+k*Math.sin(el)); C.lookAt(tx,ty,tz); C.updateProjectionMatrix(); R.render(S,C) }
function tick(){ let mvg=0; for(const k in goal){ const d=goal[k]-st[k]; if(Math.abs(d)>.05){st[k]+=calm?d:d*.14;mvg=1}else st[k]=goal[k] } if(mvg){pose();dirty=1} if(dirty){dirty=0;draw()} requestAnimationFrame(tick) }
const set=o=>{ for(const k in o)if(k in goal){goal[k]=+o[k];$(k).value=o[k];$('o'+k).textContent=lab[k](+o[k])} if(o.az!=null)az=o.az; if(o.el!=null)el=o.el; if(o.d)dist=o.d; tz=goal.up>50?190:120; dirty=1 };
for(const k in goal)$(k).addEventListener('input',e=>set({[k]:e.target.value}));
const PS=[['เปิดทั้งสองฝั่ง',{dr:90,dl:90,up:0,ti:0,az:-.7,el:.6,d:1650}],['ปิดครบ พร้อมวิ่ง',{dr:0,dl:0,up:0,ti:0,az:-.75,el:.45,d:1400}],['ถ่ายมิเตอร์น้ำ',{dr:0,dl:0,up:100,ti:35,az:-1.25,el:.2,d:1700}],['เปลี่ยนแบต',{dr:0,dl:90,up:0,ti:0,az:1.3,el:.7,d:1400}]];
$('ps').innerHTML=PS.map((p,i)=>`<button id="p${i}">${p[0]}</button>`).join(''); PS.forEach((p,i)=>$('p'+i).addEventListener('click',()=>set(p[1])));
$('zs').innerHTML=D.zones.map(z=>`<label for="z${z[0]}"><input type="checkbox" id="z${z[0]}" checked><i style="background:${z[2]}"></i>${z[1]}</label>`).join('');
D.zones.forEach(z=>$('z'+z[0]).addEventListener('change',e=>{on[z[0]]=e.target.checked;meshes.forEach(m=>{if(m.userData.z==z[0])m.visible=e.target.checked});pose();dirty=1}));
const pt=new Map(); let moved=0,pd=0,sel=null;
cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);pt.set(e.pointerId,[e.clientX,e.clientY]);moved=0});
cv.addEventListener('pointermove',e=>{const p=pt.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];moved+=Math.abs(dx)+Math.abs(dy);pt.set(e.pointerId,[e.clientX,e.clientY]);
 if(pt.size==1){az-=dx*.007;el=Math.max(-1.45,Math.min(1.5,el+dy*.007))}else{const[a,b]=[...pt.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pd)dist=Math.max(350,Math.min(3500,dist*pd/d));pd=d}dirty=1});
const end=e=>{pt.delete(e.pointerId);pd=0}; cv.addEventListener('pointercancel',end);
cv.addEventListener('pointerup',e=>{end(e);if(moved>6)return;const r=cv.getBoundingClientRect(),q=new T.Raycaster();q.setFromCamera({x:(e.clientX-r.left)/r.width*2-1,y:1-(e.clientY-r.top)/r.height*2},C);const h=q.intersectObjects(meshes.filter(m=>m.visible))[0];if(sel)sel.material.emissive.set(0);sel=h?.object||null;if(sel)sel.material.emissive.set('#444');$('name').textContent=sel?sel.userData.n:'';dirty=1});
cv.addEventListener('wheel',e=>{e.preventDefault();dist=Math.max(350,Math.min(3500,dist*Math.exp(e.deltaY*.001)));dirty=1},{passive:false});
cv.addEventListener('keydown',e=>{const k={ArrowLeft:[-.1,0],ArrowRight:[.1,0],ArrowUp:[0,.1],ArrowDown:[0,-.1]}[e.key];if(k){az+=k[0];el=Math.max(-1.45,Math.min(1.5,el+k[1]));dirty=1;e.preventDefault()}});
const ro=new ResizeObserver(()=>dirty=1); ro.observe(cv);
set(PS[0][1]); Object.assign(st,goal); pose(); $('name').textContent=''; tick();
}</script></body></html>'''
import re
H=re.sub(r"<script>\{\nconst D=__D__;\nconst bin.*?</script>\n",'',H,flags=re.S)
H=H.replace('__D__',D).replace('__B__',B); open('index.html','w',encoding='utf8').write(H); print(round(len(H)/1e6,2),'MB')
