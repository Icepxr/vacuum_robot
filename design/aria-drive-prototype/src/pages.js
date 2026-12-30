// ชีวิตของหน้ายืนยันค่า บิล ห้อง ตั้งค่า · ห่อ render() เดิม: จำของเก่าไว้ก่อน วาดใหม่ แล้วพาของเก่าไปหาของใหม่
// ลูกล้อมิเตอร์หมุนจากเลขเดิมไปเลขใหม่ · แผ่นไฮไลต์วิ่งตามรายการ · ใบเสร็จเลื่อนไปที่ใหม่เมื่อกรอง · ฉากหลังเลื่อนตามแท็บ
(()=>{
const still=matchMedia('(prefers-reduced-motion:reduce)'),EASE='cubic-bezier(.22,1,.3,1)',ORDER=['home','review','bills','rooms','settings'];
const go=(el,frames,o)=>still.matches?null:el.animate(frames,{easing:EASE,...o});
const root=$('#page-content');
// เปิดจากไฟล์ (ไม่ใช่ https) เบราว์เซอร์ไม่มี randomUUID ทำให้หน้าต่างบิลที่อนุมัติแล้วไม่เปิด
crypto.randomUUID??=()=>{const h=[...crypto.getRandomValues(new Uint8Array(16))].map((b,i)=>(i===6?b&15|64:i===8?b&63|128:b).toString(16).padStart(2,'0')).join('');return[h.slice(0,8),h.slice(8,12),h.slice(12,16),h.slice(16,20),h.slice(20)].join('-')};
document.body.insertAdjacentHTML('afterbegin','<div class="scene" aria-hidden="true"><i class="shafts"></i><i class="floor"></i></div>');

// แถบบน: โลโก้ = กลับไปหน้าล็อกอิน (เหมือนหน้าหลัก) · ปุ่มเดิมกลายเป็นสลับแสง
const logo=$('.topbar .mobile-logo'),lamp=$('.again');
logo.innerHTML=`<button type="button" data-do="replay" title="กลับไปดูลำดับเข้าสู่ระบบ" aria-label="กลับไปดูลำดับเข้าสู่ระบบ">${logo.innerHTML}</button>`;
lamp.onclick=()=>{const flip=()=>{night=!night;light()};document.startViewTransition&&!still.matches?document.startViewTransition(flip):flip()};
function light(){document.body.classList.toggle('night',night);lamp.innerHTML=icon(night?'sun':'moon');lamp.setAttribute('aria-label',lamp.title=night?'ใช้แสงกลางวัน':'ใช้แสงกลางคืน')}
document.addEventListener('click',e=>{if(e.target.closest('[data-do=theme]'))light()});
light();

// ── ตัวเลขหมุน ── seen จำค่าล่าสุดของแต่ละช่อง
const seen=new Map(),TEN=[...'0123456789'].map(n=>`<ar-g>${n}</ar-g>`).join('');
const pen=document.createElement('canvas').getContext('2d'),wide=n=>{pen.font='400 100px Kanit';return(pen.measureText(n).width/100).toFixed(3)};   // เลข Kanit กว้างไม่เท่ากัน
function reel(el,text,key,drum){
 const old=(seen.get(key)??text.replace(/\d/g,'0')).replace(/\D/g,''),n=text.replace(/\D/g,'').length;let k=0,lead=true;seen.set(key,text);
 const dot=drum?text.indexOf('.'):-1,box=document.createElement('ar-n');box.className=drum?'drum':'roll';box.setAttribute('aria-hidden','true');
 [...text].forEach((ch,i)=>{
  if(!/\d/.test(ch)){if(!drum||ch==='–')box.insertAdjacentHTML('beforeend',`<ar-d>${drum?`<ar-r><ar-g>${ch}</ar-g></ar-r>`:ch}</ar-d>`);return}
  if(ch!=='0'||n-k===1)lead=false;
  const s=document.createElement('ar-d'),from=+(old[old.length-n+k]??0),to=+ch;s.className='d'+(dot>=0&&i>dot?' dec':'')+(drum&&lead?' pad':'');
  s.innerHTML=`<ar-r style="transform:translateY(${-to*1.36}em)">${TEN}</ar-r>`;if(!drum)s.style.width=wide(ch)+'em';box.append(s);
  if(from!==to)go(s.firstChild,[{transform:`translateY(${-from*1.36}em)`},{transform:`translateY(${-to*1.36}em)`}],{duration:620+(n-k)*70,easing:'cubic-bezier(.3,.05,.15,1)'});
  k++;
 });
 const said=document.createElement('span');said.className='sr';said.textContent=el.textContent;el.replaceChildren(box,said);
}
function dial(el,value,meter,key){
 const d=meter?.decimals??0,whole=Math.max(1,(meter?.digits??5)-d);
 reel(el,value==null||!Number.isFinite(+value)?'–'.repeat(whole):(+value).toFixed(d).padStart(whole+(d?d+1:0),'0'),key,true);
}
const money=(sel,key)=>{const el=$(sel);if(el&&/\d/.test(el.textContent))reel(el,el.textContent.trim(),key,false)};

// ── แผ่นไฮไลต์วิ่ง ── ขอบหน้าไปก่อน ขอบหลังตาม
const spots=new Map(),watch=new ResizeObserver(list=>list.forEach(x=>place(x.target,false)));
function place(box,move=true){
 const on=box.querySelector(':scope>.active')||box.querySelector('label:has(:checked)');if(!on)return;
 let p=box.querySelector(':scope>.glide');if(!p){p=document.createElement('i');p.className='glide';box.prepend(p)}
 const at={x:on.offsetLeft,y:on.offsetTop,w:on.offsetWidth,h:on.offsetHeight},key=box.id||box.className,was=spots.get(key);spots.set(key,at);
 const css=r=>({transform:`translate(${r.x}px,${r.y}px)`,width:r.w+'px',height:r.h+'px'});Object.assign(p.style,css(at));
 if(!move||!was||was.x===at.x&&was.y===at.y&&was.w===at.w)return;
 const x=Math.min(was.x,at.x),y=Math.min(was.y,at.y),span={x,y,w:Math.max(was.x+was.w,at.x+at.w)-x,h:Math.max(was.y+was.h,at.y+at.h)-y};
 const far=Math.max(span.w-Math.max(was.w,at.w),span.h-Math.max(was.h,at.h))>260;
 go(p,far?[css(was),css(at)]:[{...css(was),easing:'cubic-bezier(.4,0,.6,1)'},{...css(span),offset:.36,easing:EASE},css(at)],{duration:far?460:520});
}
root.addEventListener('change',e=>{const s=e.target.closest('.seg');if(s)place(s)});
root.addEventListener('toggle',e=>{if(e.target.open)e.target.querySelectorAll('.seg').forEach(s=>place(s,false))},true);

// ── ของที่ย้ายที่ (ใบเสร็จ แถวคิว) ──
const MOVERS='.bill-card[data-bill],.queue-item[data-reading]',nameOf=el=>el.dataset.bill?'b'+el.dataset.bill:'q'+el.dataset.reading;
function snap(){
 const m=new Map();root.querySelectorAll(MOVERS).forEach(el=>{const r=el.getBoundingClientRect();m.set(nameOf(el),{x:r.x,y:r.y,tone:el.className})});
 return{page:state.page,at:m,bar:[...root.querySelectorAll('.bs-bar i')].map(i=>+i.style.flexGrow),scroll:['.queue-list','.rm-items','.bill-filters'].map(s=>{const el=$(s);return[s,el?.scrollLeft||0,el?.scrollTop||0]})};
}
function settle(old,samePage){
 watch.disconnect();root.querySelectorAll('.queue-list,.rm-items,.bill-filters,.seg').forEach(b=>{place(b,samePage);watch.observe(b)});
 if(!samePage)return;
 old.scroll.forEach(([s,x,y])=>{const el=$(s);if(el){el.scrollLeft=x;el.scrollTop=y}});
 root.querySelectorAll(MOVERS).forEach(el=>{
  const was=old.at.get(nameOf(el)),r=el.getBoundingClientRect();
  if(!was){go(el,[{opacity:0,transform:'translateY(-22px)'},{opacity:1,transform:'none'}],{duration:420});return}
  const dx=was.x-r.x,dy=was.y-r.y;if(Math.abs(dx)+Math.abs(dy)>1)go(el,[{transform:`translate(${dx}px,${dy}px)`},{transform:'none'}],{duration:520});
  if(el.dataset.bill&&was.tone!==el.className)go(el.querySelector('.bc-state'),[{transform:'scale(1.7) rotate(-7deg)',opacity:0},{transform:'none',opacity:1}],{duration:480,easing:'cubic-bezier(.3,1.5,.5,1)'});
 });
 root.querySelectorAll('.bs-bar i').forEach((i,n)=>{const a=old.bar[n],b=+i.style.flexGrow;if(a!=null&&a!==b)go(i,[{flexGrow:a},{flexGrow:b}],{duration:700})});
 // รายการที่เลือกต้องเห็นเสมอ (แถบแนวนอนบนจอเล็ก)
 for(const s of['.queue-list','.rm-items','.bill-filters']){const box=$(s),on=box?.querySelector('.active');if(!on||box.scrollWidth<=box.clientWidth+1)continue;box.scrollTo({left:on.offsetLeft-(box.clientWidth-on.offsetWidth)/2,behavior:still.matches?'auto':'smooth'})}
}

// ── แต่งแต่ละหน้า ──
function review(){
 const box=$('.review-detail'),r=state.data.readings.find(x=>x.id===state.selectedReading);if(!box||!r)return;
 const see=document.createElement('div'),act=document.createElement('div'),log=document.createElement('div');see.className='rv-see';act.className='rv-do';log.className='rv-log';
 [...box.children].forEach(el=>{
  if(el.matches('.review-header'))return;
  (el.matches('.image-stage,.reading-comparison,.alert:not(.reopen-row),.dup-panel')?see:el.matches('.detail-grid,details.more,.history')?log:act).append(el);
 });
 // ตัวเลขก่อน แล้วค่อยรูปที่ไม่มี
 const cmp=see.querySelector('.reading-comparison'),none=see.querySelector('.crop-missing');if(none)cmp.after(none.parentNode);
 const warn=see.querySelector('.alert');if(warn&&warn.textContent.trim()===box.querySelector('.review-header .status')?.textContent.trim())warn.remove();   // ป้ายบนหัวบอกแล้ว
 box.append(see,act,log);
 const id=L.readingMeterId(r,mIdx),m=id?mIdx.get(id):null,cell=cmp.children[1],raw=cell.querySelector('strong').textContent.replace(/,/g,''),v=/\d/.test(raw)?raw:null;
 dial(cell.querySelector('strong'),v,m,'read');
 [0,2].forEach(i=>{const el=cmp.children[i].querySelector('strong');if(/\d/.test(el.textContent))reel(el,el.textContent.trim(),'cmp'+i,false)});
 if(r.confidence!=null&&r.source!=='manual'){
  const c=Number(r.confidence),low=c<L.LOW_CONFIDENCE,line=document.createElement('span');line.className='sure';line.style.cssText=`--sure:${c};--c:var(--${low?'warn':'good'})`;
  cell.querySelector('strong').after(line);go(line,[{'--sure':seen.get('sure')??0},{'--sure':c}],{duration:700});seen.set('sure',c);
 }
}
function rooms(){
 const id=state.selectedRoom,no=$('.rd-no');if(!id||!no)return;
 if(/^\d+$/.test(id))reel(no,id,'room',false);
 root.querySelectorAll('.rm-detail>.set-card .mt:not(.retired)').forEach(t=>{
  const m=mIdx.get(t.querySelector('.mt-id b').textContent.trim()),b=t.querySelector('.mt-val b'),raw=b.textContent.replace(/,/g,'');
  dial(b,/\d/.test(raw)?raw:null,m,m.type);
 });
}
const DRESS={review,rooms,bills(){money('.bs-sum>b','sum')}};

// ── ซุ้มแสงหลังหุ่น: หน้าปัดครึ่งวง ขีดที่สว่างหมุนตามตัวหุ่น (--turn มาจากตัววาดหุ่น) ──
window.archway=()=>{
 const ticks='<circle r="409" pathLength="360" stroke-width="13" stroke-dasharray=".42 2.58" stroke-dashoffset=".21"/><circle r="402" pathLength="360" stroke-width="25" stroke-dasharray=".7 29.3" stroke-dashoffset=".35"/>',svg=(c,x)=>`<svg class="${c}" viewBox="-500 -500 1000 1000">${x}</svg>`;
 return `<div class="arch" aria-hidden="true"><i></i>${svg('band','<circle r="457" stroke-width="42" opacity=".2"/><circle r="478" stroke-width="2.6"/><circle r="436" stroke-width="1.2" opacity=".6"/><circle r="330" stroke-width="1" opacity=".4"/>')}${svg('marks',ticks)}${svg('marks lit',ticks)}</div>`;
};
const paint=render;let at=null,pick='';
render=function(){
 if(!state.data)return paint();
 const old=snap();paint();
 const page=state.page,moved=page!==at,dir=Math.sign(ORDER.indexOf(page)-ORDER.indexOf(at))||1,now=state.selectedReading+'|'+state.selectedRoom;
 document.body.dataset.tab=page;document.body.style.setProperty('--at',ORDER.indexOf(page));light();
 if(page==='home'){if(moved)$('.deck')?.classList.add('opening')}
 else{
  DRESS[page]?.();settle(old,!moved&&old.page===page);
  // เข้าหน้า: หัวเรื่องกับเนื้อหาไหลมาจากทิศของแท็บ เหลื่อมกันเล็กน้อย
  if(moved&&at)[...root.querySelectorAll('.page>.page-head,.review-layout>*,.rm-layout>*,.set-layout>*,.page>:is(.bill-summary,.bill-filters,.bill-grid)')].forEach((el,i)=>go(el,[{opacity:0,transform:`translateX(${dir*(34+i*16)}px)`},{opacity:1,transform:'none'}],{duration:520+i*50,delay:i*30,fill:'backwards'}));
  else if(now!==pick)root.querySelectorAll('.review-header,.rv-do,.rv-log,.rd-head>:not(.rd-no),.rm-detail .set-form').forEach(el=>go(el,[{opacity:0},{opacity:1}],{duration:320}));
 }
 root.querySelectorAll('.rm-detail,.review-detail').forEach(el=>el.classList.remove('enter'));
 at=page;pick=now;
};

// ── หน้าต่างบิลงอกจากใบเสร็จที่กด ──
let from=null;document.addEventListener('click',e=>{const c=e.target.closest('.bill-card');from=c?c.getBoundingClientRect():null},true);
new MutationObserver(()=>{
 const box=$('#modal-root .modal');if(!box||box.dataset.born)return;box.dataset.born=1;if(!from)return;
 const r=box.getBoundingClientRect(),dx=from.x+from.width/2-r.x-r.width/2,dy=from.y+from.height/2-r.y-r.height/2;from=null;box.style.animation='none';
 go(box,[{opacity:.2,transform:`translate(${dx}px,${dy}px) scale(.42)`},{opacity:1,offset:.45},{opacity:1,transform:'none'}],{duration:460});
}).observe($('#modal-root'),{childList:true,subtree:true});
})();
