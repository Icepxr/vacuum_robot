#pragma once

#include <Arduino.h>

static const char WEB_UI_HTML[] PROGMEM = R"HTML(
<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<meta name="theme-color" content="#07111f">
<title>MRC-001 Full System Test</title>
<style>
:root{color-scheme:dark;--bg:#07111f;--card:#102036;--line:#294664;--cyan:#35d6ff;--green:#43e49a;--red:#ff596d;--amber:#ffc264;--text:#f5f9ff;--muted:#96aac3}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}body{margin:0;min-height:100svh;background:radial-gradient(circle at 50% -10%,#1a416b 0,var(--bg) 48%);color:var(--text);font-family:system-ui,"Noto Sans Thai",sans-serif;overscroll-behavior:none}.app{width:min(100%,620px);margin:auto;padding:16px 14px 36px}header{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}h1{font-size:21px;margin:0}.sub,.hint,.warning{color:var(--muted);font-size:12px;line-height:1.55}.online{display:flex;gap:7px;align-items:center;font-size:12px;color:var(--muted)}.dot{width:10px;height:10px;border-radius:50%;background:#66788e}.online.ok .dot{background:var(--green);box-shadow:0 0 14px var(--green)}
.card{background:linear-gradient(145deg,#142944,#0d1929);border:1px solid var(--line);border-radius:21px;padding:16px;box-shadow:0 12px 32px #0005;margin-bottom:13px}.card h2{font-size:17px;margin:0 0 12px;display:flex;justify-content:space-between;align-items:center}.tag{font-size:11px;color:var(--cyan);font-weight:600}.status{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}.stat{text-align:center;background:#091522;border:1px solid #203954;border-radius:12px;padding:9px 3px}.stat b{display:block;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.stat span{font-size:9px;color:var(--muted)}
.joy-wrap{display:grid;place-items:center}.joy{position:relative;width:min(66vw,250px);aspect-ratio:1;border-radius:50%;background:radial-gradient(circle,#172d47 0 20%,#0a1727 21% 48%,#17304a 49% 50%,#091421 51%);border:2px solid #315270;box-shadow:inset 0 0 36px #0009,0 0 28px #21bde522;touch-action:none}.joy:before,.joy:after{content:"";position:absolute;background:#31506e}.joy:before{left:12%;right:12%;height:1px;top:50%}.joy:after{top:12%;bottom:12%;width:1px;left:50%}.arrow{position:absolute;color:#6b87a5}.up{top:8px;left:50%;transform:translateX(-50%)}.down{bottom:8px;left:50%;transform:translateX(-50%)}.lt{left:12px;top:50%;transform:translateY(-50%)}.rt{right:12px;top:50%;transform:translateY(-50%)}.knob{position:absolute;width:34%;aspect-ratio:1;border-radius:50%;left:33%;top:33%;background:radial-gradient(circle at 35% 30%,#a7f4ff,var(--cyan) 34%,#087b9d 78%);box-shadow:0 8px 20px #0008,0 0 25px #31d7ff66;border:2px solid #c4f7ff;pointer-events:none}.readout{text-align:center;height:23px;margin-top:7px;color:#bfd0e2;font-variant-numeric:tabular-nums}.row{display:flex;gap:10px;align-items:center}.row>*{flex:1}.range{display:grid;grid-template-columns:auto 1fr 48px;gap:10px;align-items:center;margin:10px 0}.range input{accent-color:var(--cyan);width:100%}.range output{text-align:right;color:var(--cyan);font-weight:700}
button{border:1px solid #335675;background:#162c48;color:var(--text);border-radius:15px;padding:12px 8px;font:700 14px inherit;min-height:49px;touch-action:manipulation}button:active,.hold.held{transform:scale(.97);filter:brightness(1.25)}button:disabled{opacity:.4;pointer-events:none}.on{background:#154739;border-color:#43dc9c;color:#a5ffdc}.off{background:#4b361b;border-color:#b98543;color:#ffdaa0}.danger{background:linear-gradient(180deg,#ee5062,#b82036);border-color:#ff8592}.wide{width:100%}.two{display:grid;grid-template-columns:1fr 1fr;gap:10px}.three{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.hold{min-height:82px;font-size:16px;touch-action:none;user-select:none}.hold span{display:block;font-size:27px}.servoRead{text-align:center;font-variant-numeric:tabular-nums;margin:4px 0 10px}.servoRead strong{font-size:28px;color:var(--cyan)}.servoRead small{display:block;color:var(--muted)}.limits{display:grid;grid-template-columns:1fr 1fr auto;gap:7px;margin-top:10px}.limits label{font-size:10px;color:var(--muted)}.limits input{display:block;width:100%;margin-top:3px;border:1px solid #31506c;border-radius:10px;background:#091522;color:var(--text);padding:9px;font-size:14px}.warning{color:#ffd18a;background:#3b2a1544;border:1px solid #735126;border-radius:12px;padding:9px;margin-top:10px}.message{min-height:18px;text-align:center;color:var(--amber);font-size:12px;margin:4px 0 9px}.sticky{position:sticky;bottom:10px;z-index:5;box-shadow:0 8px 30px #000b}.sync{border-color:#5d4c78;background:linear-gradient(145deg,#29203e,#15152a)}
@media(max-width:430px){.status{grid-template-columns:repeat(3,1fr)}.status .stat:nth-last-child(-n+2){grid-column:span 1}.limits{grid-template-columns:1fr 1fr}.limits button{grid-column:1/-1}.three{grid-template-columns:1fr 1fr}.three button:last-child{grid-column:1/-1}}
</style>
</head>
<body><main class="app">
<header><div><h1>MRC-001 Full Test</h1><div class="sub">ESP32 · แยกควบคุมทุกระบบ</div></div><div id="link" class="online"><i class="dot"></i><span>กำลังเชื่อมต่อ</span></div></header>
<section class="card status">
  <div class="stat"><b id="driveState">หยุด</b><span>ขับเคลื่อน</span></div><div class="stat"><b id="suctionState">ปิด</b><span>ดูด</span></div><div class="stat"><b id="brushState">0%</b><span>แปรง</span></div><div class="stat"><b id="servoAState">PWM ปิด</b><span>Servo A</span></div><div class="stat"><b id="servoBState">PWM ปิด</b><span>Servo B</span></div>
</section>
<div id="message" class="message"></div>

<section class="card"><h2>ขับเคลื่อน <span class="tag">DRV8871 · GPIO 4–7</span></h2>
  <div class="joy-wrap"><div id="joy" class="joy"><span class="arrow up">▲</span><span class="arrow down">▼</span><span class="arrow lt">◀</span><span class="arrow rt">▶</span><div id="knob" class="knob"></div></div></div><div id="readout" class="readout">L 0% · R 0%</div>
  <div class="range"><span>เร็วสุด</span><input id="speed" type="range" min="10" max="100" value="25"><output id="speedValue">25%</output></div>
  <button id="driveStopBtn" class="wide">หยุดเฉพาะล้อ</button><div class="hint">กดจอยค้างเพื่อขับ ปล่อยนิ้วแล้วล้อหยุด · สัญญาณขาดเกิน 0.7 วินาทีจะหยุดเอง</div>
</section>

<section class="card"><h2>ระบบทำความสะอาด <span class="tag">แยกควบคุม</span></h2>
  <div class="two"><button id="suctionBtn">เปิดระบบดูด</button><button id="cleanBtn">เปิดดูด + แปรง</button></div>
  <div class="range"><span>กำลังแปรง</span><input id="brushRange" type="range" min="0" max="100" value="0"><output id="brushValue">0%</output></div>
  <div class="two"><button id="brushApplyBtn">ตั้งค่ากำลังแปรง</button><button id="brushOffBtn" class="off">ปิดแปรง</button></div>
  <div class="hint">Blower เป็น ON/OFF ที่ GPIO21 · แปรง PWM GPIO16; ต่ำกว่า 60% อาจไม่ออกตัว</div>
</section>

<section class="card sync"><h2>Servo A+B พร้อมกัน <span class="tag">โหมดใช้งานกับกลไก</span></h2>
  <div class="three"><button id="bothEnableBtn" class="on">เปิด PWM ทั้งคู่</button><button id="bothMiddleBtn">ไปกึ่งกลางทั้งคู่</button><button id="bothReleaseBtn" class="off">ปล่อย PWM ทั้งคู่</button></div>
  <div class="two" style="margin-top:10px"><button id="bothUpBtn" class="hold"><span>▲</span>กดค้างเพื่อยก</button><button id="bothDownBtn" class="hold"><span>▼</span>กดค้างเพื่อลด</button></div>
  <div class="hint">คำสั่งเดียวส่งให้ทั้งสองตัวพร้อมกัน แต่ใช้ขอบเขตที่บันทึกของแต่ละตัว</div>
</section>

<section id="servoA" class="card"><h2>Servo A <span class="tag">GPIO17 · ปรับแยก</span></h2>
  <div class="servoRead"><strong id="aPct">50%</strong><small id="aUs">2426 µs · PWM ปิด</small></div>
  <div class="three"><button id="aEnableBtn" class="on">เปิด PWM A</button><button id="aMiddleBtn">ไปตำแหน่งที่เลือก</button><button id="aReleaseBtn" class="off">ปล่อย PWM A</button></div>
  <div class="range"><span>เป้าหมาย</span><input id="aPosition" type="range" min="0" max="100" value="50"><output id="aPositionValue">50%</output></div>
  <div class="two"><button id="aUpBtn" class="hold"><span>▲</span>กดค้างเพื่อยก A</button><button id="aDownBtn" class="hold"><span>▼</span>กดค้างเพื่อลด A</button></div>
  <div class="limits"><label>ล่างสุด (µs)<input id="aBottom" type="number" min="500" max="3000" value="2648"></label><label>บนสุด (µs)<input id="aTop" type="number" min="500" max="3000" value="2204"></label><button id="aSaveBtn">บันทึกขอบเขต A</button></div>
</section>

<section id="servoB" class="card"><h2>Servo B <span class="tag">GPIO18 · ปรับแยก</span></h2>
  <div class="servoRead"><strong id="bPct">50%</strong><small id="bUs">2426 µs · PWM ปิด</small></div>
  <div class="three"><button id="bEnableBtn" class="on">เปิด PWM B</button><button id="bMiddleBtn">ไปตำแหน่งที่เลือก</button><button id="bReleaseBtn" class="off">ปล่อย PWM B</button></div>
  <div class="range"><span>เป้าหมาย</span><input id="bPosition" type="range" min="0" max="100" value="50"><output id="bPositionValue">50%</output></div>
  <div class="two"><button id="bUpBtn" class="hold"><span>▲</span>กดค้างเพื่อยก B</button><button id="bDownBtn" class="hold"><span>▼</span>กดค้างเพื่อลด B</button></div>
  <div class="limits"><label>ล่างสุด (µs)<input id="bBottom" type="number" min="500" max="3000" value="2648"></label><label>บนสุด (µs)<input id="bTop" type="number" min="500" max="3000" value="2204"></label><button id="bSaveBtn">บันทึกขอบเขต B</button></div>
  <div class="warning">ควบคุม A/B แยกเฉพาะตอนฮอร์นไม่ผูกกลไก หรือชุดยึดมีระยะเผื่อ หากสองตัวฝืนกันให้กด STOP ALL และตัดไฟทันที</div>
</section>

<button id="stopBtn" class="danger wide sticky">STOP ALL — หยุดล้อ/ดูด/แปรง/การเคลื่อน Servo</button>
<div class="hint">STOP ALL ให้ Servo ค้างแรงเพื่อกันเสาตก · ปุ่ม “ปล่อย PWM” เท่านั้นที่ตัดแรง Servo</div>
</main>
<script>
const $=id=>document.getElementById(id),link=$('link'),message=$('message');
let driveActive=false,lastL=0,lastR=0,lastDriveSend=0,suction=false,brush=0;
const jog={a:{held:null,timer:null,busy:false,pendingStop:false},b:{held:null,timer:null,busy:false,pendingStop:false},both:{held:null,timer:null,busy:false,pendingStop:false}};
function note(text=''){message.textContent=text}
const api=async(url,options={})=>{try{const r=await fetch(url,{cache:'no-store',...options});if(!r.ok){const body=await r.text();throw Error(body||`HTTP ${r.status}`)}link.classList.add('ok');link.querySelector('span').textContent='เชื่อมต่อแล้ว';return r}catch(e){link.classList.remove('ok');link.querySelector('span').textContent='ขาดการเชื่อมต่อ';note('คำสั่งไม่สำเร็จ: '+e.message);return null}};

const joy=$('joy'),knob=$('knob'),readout=$('readout');
function sendDrive(force=false){const now=Date.now();if(!force&&now-lastDriveSend<70)return;lastDriveSend=now;api(`/api/drive?l=${lastL}&r=${lastR}`)}
function moveDrive(e){if(!driveActive)return;const box=joy.getBoundingClientRect(),cx=box.left+box.width/2,cy=box.top+box.height/2,r=box.width*.36;let x=(e.clientX-cx)/r,y=(e.clientY-cy)/r;const magnitude=Math.hypot(x,y);if(magnitude>1){x/=magnitude;y/=magnitude}knob.style.transform=`translate(${x*r}px,${y*r}px)`;const max=+$('speed').value,forward=-y*max,turn=x*max;let l=forward+turn,rr=forward-turn,scale=Math.max(100,Math.abs(l),Math.abs(rr));l=l*100/scale;rr=rr*100/scale;lastL=Math.round(Math.abs(l)<4?0:l);lastR=Math.round(Math.abs(rr)<4?0:rr);readout.textContent=`L ${lastL}% · R ${lastR}%`;sendDrive()}
function releaseDrive(){if(!driveActive&&lastL===0&&lastR===0)return;driveActive=false;lastL=lastR=0;knob.style.transform='translate(0,0)';readout.textContent='L 0% · R 0%';sendDrive(true)}
joy.addEventListener('pointerdown',e=>{e.preventDefault();driveActive=true;joy.setPointerCapture(e.pointerId);moveDrive(e)});joy.addEventListener('pointermove',moveDrive);joy.addEventListener('pointerup',releaseDrive);joy.addEventListener('pointercancel',releaseDrive);joy.addEventListener('lostpointercapture',releaseDrive);
$('driveStopBtn').onclick=releaseDrive;$('speed').oninput=e=>$('speedValue').textContent=e.target.value+'%';setInterval(()=>{if(driveActive)sendDrive(true)},220);

$('suctionBtn').onclick=()=>api(`/api/suction?on=${suction?0:1}`);$('cleanBtn').onclick=()=>api(`/api/clean?on=${suction&&brush?0:1}`);$('brushRange').oninput=e=>$('brushValue').textContent=e.target.value+'%';$('brushApplyBtn').onclick=()=>api(`/api/brush?pct=${+$('brushRange').value}`);$('brushOffBtn').onclick=()=>api('/api/brush?pct=0');

async function sendJog(id,direction){const state=jog[id];if(state.busy)return;state.busy=true;await api(`/api/servo/jog?id=${id}&dir=${direction}`,{method:'POST'});state.busy=false;if(state.pendingStop){state.pendingStop=false;await sendJog(id,0)}}
function startJog(id,button,direction,event){const state=jog[id];if(state.held)return;event.preventDefault();state.held=button;button.classList.add('held');if(event.pointerId!==undefined)button.setPointerCapture?.(event.pointerId);sendJog(id,direction);state.timer=setInterval(()=>sendJog(id,direction),300)}
function stopJog(id){const state=jog[id];if(!state.held)return;clearInterval(state.timer);state.timer=null;state.held.classList.remove('held');state.held=null;if(state.busy)state.pendingStop=true;else sendJog(id,0)}
function bindHold(buttonId,id,direction){const button=$(buttonId);button.addEventListener('pointerdown',e=>startJog(id,button,direction,e));button.addEventListener('pointerup',()=>stopJog(id));button.addEventListener('pointercancel',()=>stopJog(id));button.addEventListener('lostpointercapture',()=>stopJog(id));button.addEventListener('keydown',e=>{if((e.key===' '||e.key==='Enter')&&!e.repeat)startJog(id,button,direction,e)});button.addEventListener('keyup',e=>{if(e.key===' '||e.key==='Enter')stopJog(id)})}
bindHold('aUpBtn','a',1);bindHold('aDownBtn','a',-1);bindHold('bUpBtn','b',1);bindHold('bDownBtn','b',-1);bindHold('bothUpBtn','both',1);bindHold('bothDownBtn','both',-1);

function enableServo(id,on){if(on&&!confirm(`Servo ${id.toUpperCase()} จะไปตำแหน่งกึ่งกลางทันที\nตรวจว่ากลไกพร้อมเคลื่อนแล้วหรือไม่?`))return;api(`/api/servo/enable?id=${id}&on=${on?1:0}`,{method:'POST'})}
function releaseServo(id){if(confirm('การปล่อย PWM อาจทำให้เสาตก\nยืนยันให้ตัดแรง Servo?'))api(`/api/servo/enable?id=${id}&on=0`,{method:'POST'})}
function moveServo(id){api(`/api/servo/position?id=${id}&pct=${+$(id+'Position').value}`,{method:'POST'})}
function saveLimits(id){const bottom=+$(id+'Bottom').value,top=+$(id+'Top').value;if(!confirm(`บันทึก Servo ${id.toUpperCase()}\nล่างสุด ${bottom} µs · บนสุด ${top} µs ?`))return;api(`/api/servo/limits?id=${id}&bottom=${bottom}&top=${top}`,{method:'POST'}).then(r=>{if(r)note(`บันทึกขอบเขต Servo ${id.toUpperCase()} แล้ว`)})}
for(const id of ['a','b']){$(id+'EnableBtn').onclick=()=>enableServo(id,true);$(id+'ReleaseBtn').onclick=()=>releaseServo(id);$(id+'MiddleBtn').onclick=()=>moveServo(id);$(id+'Position').oninput=e=>$(id+'PositionValue').textContent=e.target.value+'%';$(id+'SaveBtn').onclick=()=>saveLimits(id)}
$('bothEnableBtn').onclick=()=>enableServo('both',true);$('bothMiddleBtn').onclick=()=>api('/api/servo/position?id=both&pct=50',{method:'POST'});$('bothReleaseBtn').onclick=()=>releaseServo('both');

function stopEverything(){releaseDrive();for(const id of ['a','b','both'])stopJog(id);api('/api/stop',{method:'POST'});navigator.vibrate?.(100)}$('stopBtn').onclick=stopEverything;
function updateServo(id,s){const attached=s.attached;$(id+'Pct').textContent=s.currentPercent+'%';$(id+'Us').textContent=`${s.currentUs} µs · ${attached?(s.moving?(s.direction>0?'กำลังยก':'กำลังลด'):'ค้างแรง'):'PWM ปิด'}`;$(id+'EnableBtn').disabled=attached;for(const suffix of ['ReleaseBtn','MiddleBtn','UpBtn','DownBtn'])$(id+suffix).disabled=!attached;const editing=document.activeElement;if(editing!==$(id+'Bottom'))$(id+'Bottom').value=s.bottomUs;if(editing!==$(id+'Top'))$(id+'Top').value=s.topUs;$(id==='a'?'servoAState':'servoBState').textContent=attached?`${s.currentPercent}%`:'PWM ปิด'}
async function refresh(){const r=await api('/api/status');if(!r)return;const s=await r.json();suction=s.suction;brush=s.brush;$('driveState').textContent=s.drive?`${s.left}/${s.right}%`:'หยุด';$('suctionState').textContent=suction?'เปิด':'ปิด';$('brushState').textContent=brush+'%';$('suctionBtn').textContent=suction?'ปิดระบบดูด':'เปิดระบบดูด';$('suctionBtn').classList.toggle('on',suction);$('cleanBtn').classList.toggle('on',suction&&brush>0);$('brushRange').value=brush;$('brushValue').textContent=brush+'%';updateServo('a',s.servoA);updateServo('b',s.servoB);const bothOn=s.servoA.attached&&s.servoB.attached;$('bothEnableBtn').disabled=bothOn;for(const id of ['bothMiddleBtn','bothReleaseBtn','bothUpBtn','bothDownBtn'])$(id).disabled=!bothOn;$('aSaveBtn').disabled=!s.storageReady;$('bSaveBtn').disabled=!s.storageReady}
setInterval(refresh,500);refresh();window.addEventListener('blur',()=>{releaseDrive();for(const id of ['a','b','both'])stopJog(id)});document.addEventListener('visibilitychange',()=>{if(document.hidden){releaseDrive();for(const id of ['a','b','both'])stopJog(id)}});window.addEventListener('pagehide',()=>navigator.sendBeacon('/api/stop'));
</script>
</body></html>
)HTML";
