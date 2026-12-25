// notch.js — เมนูของสี่หน้าข้อมูล (หน้าหลักยังใช้แถบล่างที่มีปุ่มเริ่มการทำงาน) · ย้ายมาจาก design/aria-drive-prototype/src/notch.js
// notch เมนูชิ้นเดียวใช้ทุกหน้า · จอเล็ก (≤880) เป็นแนวตั้งติดขอบขวา มีแค่ไอคอน · จอกว้าง: พักไว้เห็นไอคอน + ชื่อหน้าปัจจุบัน · ชี้แล้วยืดออก · แผ่นไฮไลต์วิ่งตามแบบสปริง ขอบนำไปก่อนขอบตาม
// หน้าปัจจุบันและเลขรอยืนยันอ่านจาก #side-nav ที่ render() อัปเดตอยู่แล้ว · การเปลี่ยนหน้าใช้ตัวจับ data-page เดิม
export function mountNotch(icon){
const app=document.getElementById('app'),side=document.getElementById('side-nav'),still=matchMedia('(prefers-reduced-motion:reduce)'),small=matchMedia('(max-width:880px)');
const nav=document.createElement('nav');nav.className='notch';nav.setAttribute('aria-label','เมนูหลัก');
nav.innerHTML='<i></i>'+[['home','หน้าหลัก'],['review','ยืนยันค่า'],['bills','บิล'],['rooms','ห้อง'],['settings','ตั้งค่า']].map(([p,n])=>`<button type="button" data-page="${p}" aria-label="${n}">${icon(p)}<span>${n}</span>${p==='review'?'<small hidden></small>':''}</button>`).join('');
app.prepend(nav);
const tabs=[...nav.querySelectorAll('button')],count=nav.querySelector('small');
let want=null,raf=0,last=0,calm=0,ready=false,L={x:0,v:0},R={x:0,v:0};
const here=()=>nav.querySelector('[aria-current]')||tabs[0];
function pull(e,goal,w,dt){const d=e.x-goal,k=e.v+w*d,m=Math.exp(-w*dt);e.x=goal+(d+k*dt)*m;e.v=(e.v-w*k*dt)*m;return Math.abs(e.x-goal)+Math.abs(e.v)*.02}
function step(t){
 raf=0;if(!nav.offsetWidth){ready=false;return}
 const dt=Math.min(.034,Math.max(.001,(t-last)/1000));last=t;
 const b=want||here(),l=small.matches?b.offsetTop:b.offsetLeft,r=l+(small.matches?b.offsetHeight:b.offsetWidth),right=l+r>L.x+R.x;
 let off=0;
 if(!ready||still.matches){ready=true;L={x:l,v:0};R={x:r,v:0}}else off=pull(L,l,right?15:26,dt)+pull(R,r,right?26:15,dt);
 nav.style.setProperty('--l',L.x.toFixed(2)+'px');nav.style.setProperty('--w',Math.max(20,R.x-L.x).toFixed(2)+'px');
 tabs.forEach(x=>x.classList.toggle('lit',x===b));
 calm=off<.3?calm+1:0;if(calm<45)raf=requestAnimationFrame(step);            // เผื่อเวลาชื่อเมนูยืดหดจนจบ
}
function run(){calm=0;if(!raf){last=performance.now();raf=requestAnimationFrame(step)}}
// วัดที่ตัวหนังสือเอง ไม่ใช่กล่อง (scrollWidth โตตามกล่อง วัดซ้ำแล้วยืดไม่หยุด)
function fit(){tabs.forEach(b=>{const s=b.querySelector('span'),g=document.createRange();g.selectNodeContents(s);const w=g.getBoundingClientRect().width;if(w)s.style.setProperty('--full',Math.ceil(w)+1+'px')});run()}
function sync(){
 const on=side.querySelector('[aria-current]')?.dataset.page,n=side.querySelector('em').textContent;
 tabs.forEach(b=>{if(b.dataset.page===on)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')});
 if(count.textContent!==n)count.textContent=n;count.hidden=!n;tabs[1].setAttribute('aria-label','ยืนยันค่า'+(n?` รอ ${n} ค่า`:''));run();
}
nav.addEventListener('pointerover',e=>{const b=e.target.closest('button');if(b&&e.pointerType==='mouse'){want=b;run()}});
nav.addEventListener('pointerleave',()=>{want=null;run()});
nav.addEventListener('focusin',e=>{if(e.target.matches(':focus-visible')){want=e.target;run()}});
nav.addEventListener('focusout',()=>{want=null;run()});
new MutationObserver(sync).observe(side,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['aria-current']});
small.addEventListener('change',()=>{ready=false;want=null;fit()});new ResizeObserver(run).observe(nav);document.fonts.ready.then(fit);document.fonts.addEventListener('loadingdone',fit);sync();
}
