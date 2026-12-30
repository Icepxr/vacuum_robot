// จาก P→D เข้าหน้าขับ: ซูมเข้าเลนส์หุ่น → โลโก้ ARIA เติมสีตามสถานะการต่อ → ทะลุโลโก้เข้าภาพกล้อง
// ใช้ $, night, shift จากหน้าหลัก · AriaLoader จาก aria-loader.js · สถานะมาจากเหตุการณ์จริงของหน้า /drive (hello, sys) ไม่ใช่ตัวจับเวลา
const cab=(()=>{
const PAGE=()=>new TextDecoder().decode(Uint8Array.from(atob('__DRIVE__'),c=>c.charCodeAt(0)));
const still=()=>matchMedia('(prefers-reduced-motion:reduce)').matches,wait=ms=>new Promise(r=>setTimeout(r,ms));
const ease='cubic-bezier(.6,0,.25,1)',circle=(p,r)=>`circle(${r}px at ${p[0]}px ${p[1]}px)`,far=()=>Math.hypot(innerWidth,innerHeight);
const lens=()=>{const r=$('.deck .display').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height*.3]};
const SIMS=[['ok','พร้อมขับ'],['warn','ESP32 ไม่ตอบ'],['off','ต่อไม่ได้']];
let sim='ok',frame=null,gate=null,mark=null,busy=false,done=true,run=0,piSeen=false,timers=[];
const later=(f,ms)=>{const id=run;timers.push(setTimeout(()=>id===run&&f(),ms))};
const fonts=()=>[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(_){return []}}).filter(r=>r instanceof CSSFontFaceRule&&/Kanit/.test(r.cssText)).map(r=>r.cssText).join('');
const state=(tone,level,text,rate)=>{mark.tone(tone);mark.level(level,rate);mark.say(text)};

function reset(){run++;timers.forEach(clearTimeout);timers=[];piSeen=false;frame?.remove();frame=null}
function connect(){
 reset();done=false;gate.querySelector('.gate-ask').hidden=true;
 gate.querySelectorAll('[data-sim]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.sim===sim));
 state('link',.42,'กำลังต่อหุ่น',1.300);
 frame=document.createElement('iframe');frame.id='drive';frame.title='หน้าขับ ARIA (ข้อมูลจำลอง)';frame.dataset.sim=sim;frame.inert=true;
 const id=run;
 frame.aria={night:()=>night,theme:()=>{$('.deck [data-do="theme"]').click();return night},park:leave,event:e=>id===run&&heard(e)};
 frame.srcdoc=PAGE().replace('/*FONTS*/',()=>fonts());
 gate.before(frame);
 later(()=>{if(!piSeen)fail()},4200);
}
function heard(e){
 if(done)return;
 if(e.t==='hello'&&!piSeen){piSeen=true;state('link',.76,'ต่อ Pi แล้ว รอบอร์ด ESP32',2.200);later(()=>open('warn','บอร์ด ESP32 ไม่ตอบ ดูกล้องได้ แต่ยังขับไม่ได้',1900),2600)}
 if(e.t==='sys'&&e.link?.alive)open('ok','ต่อหุ่นแล้ว พร้อมขับ',950);
}
function fail(){
 done=true;state('bad',.3,'ต่อหุ่นไม่ได้ ตรวจว่าหุ่นเปิดอยู่และใช้ Wi-Fi เดียวกัน',4);
 const a=gate.querySelector('.gate-ask');a.hidden=false;a.querySelector('.main').focus();
}
// โลโก้เต็ม → วงแสง → พุ่งทะลุตัวโลโก้ เห็นภาพกล้องข้างหลัง
function open(tone,text,hold){
 if(done)return;done=true;state(tone,1,text,7);later(()=>mark.burst(),300);
 later(()=>{
  const root=frame.contentDocument.documentElement;root.classList.add('arriving');void root.offsetWidth;
  gate.classList.add('open');mark.through(()=>{gate?.remove();gate=mark=null;busy=false});
  setTimeout(()=>{root.classList.add('arrived');root.classList.remove('arriving');frame.inert=false;frame.contentWindow.focus();},still()?0:560);
  setTimeout(()=>root.classList.remove('arrived'),2400);
 },hold);
}
async function enter(){
 if(frame||gate||busy)return;
 busy=true;$('#app').inert=true;
 if(!still()){const t=performance.now();await wait(620);while(!$('.deck .view.centered')&&performance.now()-t<1300)await wait(30)}
 gate=document.createElement('div');gate.id='gate';gate.className=night?'night':'';gate.setAttribute('aria-label','กำลังต่อหุ่น ARIA');
 gate.innerHTML=`<div class="gate-ui"><div class="gate-ask" hidden><button class="main" data-gate="retry">ลองอีกครั้ง</button><button data-gate="park">กลับเกียร์ P</button></div><div class="gate-sim" role="group" aria-label="เลือกสถานะจำลอง"><span>ลองสถานะ</span>${SIMS.map(([k,t])=>`<button data-sim="${k}">${t}</button>`).join('')}</div></div>`;
 document.body.append(gate);mark=AriaLoader(gate,'idle');gate.prepend(mark.el);mark.jump(0);mark.level(.16,1.500);mark.draw();mark.say('กำลังเช็คสถานะ');
 gate.onclick=e=>{const b=e.target.closest('button');if(!b||gate.classList.contains('open'))return;if(b.dataset.sim){sim=b.dataset.sim;connect()}else if(b.dataset.gate==='retry')connect();else abort()};
 if(!still()){
  const p=lens(),a=$('.deck .display').animate([{transform:'translate(-50%,-50%) scale(1)',transformOrigin:'50% 30%'},{transform:'translate(-50%,-50%) scale(7)',transformOrigin:'50% 30%'}],{duration:1000,easing:ease,fill:'forwards'});
  const b=gate.animate([{clipPath:circle(p,0),offset:0},{clipPath:circle(p,9),offset:.25},{clipPath:circle(p,far())}],{duration:1100,easing:ease,fill:'both'});
  await b.finished;b.cancel();a.cancel();
 }
 if(gate&&done&&!frame)connect();
}
function home(){busy=false;done=true;$('#app').inert=false;shift(false)}
async function abort(){
 gate.onclick=null;reset();
 if(!still())await gate.animate([{clipPath:circle(lens(),far())},{clipPath:circle(lens(),0)}],{duration:560,easing:ease,fill:'forwards'}).finished;
 mark.stop();gate.remove();gate=mark=null;home();
}
async function leave(){
 if(!frame||busy)return;
 busy=true;frame.inert=true;frame.contentWindow.dispatchEvent(new Event('blur'));   // blur = ปล่อยปุ่มขับทุกตัว
 if(!still()){
  const r=frame.contentDocument.documentElement;r.classList.add('arrived','arriving');await wait(300);
  const p=lens();await frame.animate([{clipPath:circle(p,far())},{clipPath:circle(p,0)}],{duration:620,easing:ease,fill:'forwards'}).finished;
 }
 reset();home();
}
return {enter};
})();
