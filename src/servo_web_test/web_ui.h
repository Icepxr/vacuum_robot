#pragma once

#include <Arduino.h>

static const char SERVO_WEB_UI_HTML[] PROGMEM = R"HTML(
<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<meta name="theme-color" content="#07111f">
<title>MRC-001 Lift</title>
<style>
:root{color-scheme:dark;--bg:#07111f;--card:#101e31;--line:#29415f;--cyan:#35d6ff;--green:#43e49a;--red:#ff596d;--amber:#ffc264;--text:#f5f9ff;--muted:#94a9c3}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;min-height:100svh;background:radial-gradient(circle at 50% -20%,#1a3e66 0,var(--bg) 54%);color:var(--text);font-family:system-ui,"Noto Sans Thai",sans-serif}
.app{width:min(100%,520px);margin:auto;padding:18px 16px 30px}
header{display:flex;align-items:center;justify-content:space-between;margin-bottom:14px}h1{font-size:22px;margin:0}.sub{font-size:12px;color:var(--muted);margin-top:2px}
.online{display:flex;gap:7px;align-items:center;font-size:12px;color:var(--muted)}.dot{width:10px;height:10px;border-radius:50%;background:#607086}.online.ok .dot{background:var(--green);box-shadow:0 0 14px var(--green)}
.card{background:linear-gradient(145deg,#142640,#0d1828);border:1px solid var(--line);border-radius:22px;padding:17px;box-shadow:0 14px 35px #0005;margin-bottom:14px}
.status{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.stat{text-align:center;background:#091422;border:1px solid #20354f;border-radius:14px;padding:10px 4px}.stat b{display:block;font-size:14px}.stat span{font-size:11px;color:var(--muted)}
.position{text-align:center;padding:8px 0 18px}.position strong{display:block;font-size:48px;line-height:1.1;color:var(--cyan)}.position span{font-size:13px;color:var(--muted);font-variant-numeric:tabular-nums}
.travel{height:10px;border-radius:8px;background:#081321;border:1px solid #213a57;overflow:hidden;margin-top:13px}.travel i{display:block;width:50%;height:100%;background:linear-gradient(90deg,#1689b5,var(--cyan));transition:width .2s}
.moves{display:grid;grid-template-columns:1fr 1fr;gap:12px}button{border:1px solid #315272;background:#162b46;color:var(--text);border-radius:18px;padding:15px 8px;font:700 16px inherit;min-height:58px;touch-action:manipulation}button:active{transform:scale(.97)}button:disabled{opacity:.42;pointer-events:none}
.move{min-height:132px;font-size:20px;touch-action:none;user-select:none}.move .icon{display:block;font-size:38px;line-height:1;margin-bottom:9px}.move.held{transform:scale(.97);filter:brightness(1.25);box-shadow:0 0 22px #35d6ff55}.up{background:linear-gradient(180deg,#175443,#10372f);border-color:#42d79c}.down{background:linear-gradient(180deg,#153a5b,#102b46);border-color:#3ba9df}
.full{width:100%;margin-top:11px}.enable{background:#164435;border-color:#42d79c;color:#a2ffdc}.stop{background:#71303f;border-color:#ff7486}.release{background:#49351b;border-color:#c18a42;color:#ffdaa1}.hint{text-align:center;color:var(--muted);font-size:11px;line-height:1.5;margin-top:13px}.limits{text-align:center;color:var(--muted);font-size:12px;margin-top:10px;font-variant-numeric:tabular-nums}
</style>
</head>
<body>
<main class="app">
  <header><div><h1>MRC-001 Lift</h1><div class="sub">ESP32 · Y-axis</div></div><div id="link" class="online"><i class="dot"></i><span>กำลังเชื่อมต่อ</span></div></header>
  <section class="card status">
    <div class="stat"><b id="servoState">ปิด PWM</b><span>เซอร์โว</span></div>
    <div class="stat"><b id="motionState">หยุด</b><span>สถานะ</span></div>
    <div class="stat"><b id="positionState">50%</b><span>ตำแหน่ง</span></div>
  </section>
  <section class="card">
    <div class="position"><strong id="positionLabel">กึ่งกลาง</strong><span id="pulseValue">ประมาณ 2426 µs</span><div class="travel"><i id="travelBar"></i></div></div>
    <button id="enableBtn" class="enable full">เปิด PWM เซอร์โว</button>
    <div class="moves">
      <button id="upBtn" class="move up" disabled><span class="icon">▲</span>กดค้างเพื่อยก</button>
      <button id="downBtn" class="move down" disabled><span class="icon">▼</span>กดค้างเพื่อลด</button>
    </div>
    <button id="stopBtn" class="stop full" disabled>หยุดและค้างตำแหน่ง</button>
    <button id="releaseBtn" class="release full" disabled>ปิด PWM / ปล่อยแรง</button>
    <div class="limits">บนสุด 2204 µs · ล่างสุด 2648 µs</div>
    <div class="hint">กดค้างเพื่อขยับ · ปล่อยเพื่อหยุดค้างตรงตำแหน่งนั้น · ระบบจะไม่ขยับเกินขอบเขตที่กำหนด</div>
  </section>
</main>
<script>
const $=id=>document.getElementById(id),link=$('link');
let attached=false,heldButton=null,jogTimer=null,jogBusy=false,pendingStop=false;
const api=(url,options={})=>fetch(url,{cache:'no-store',...options}).then(async r=>{if(!r.ok){const msg=await r.text();alert('คำสั่งไม่สำเร็จ: '+msg);throw Object.assign(Error(msg),{http:true})}link.classList.add('ok');link.querySelector('span').textContent='เชื่อมต่อแล้ว';return r}).catch(e=>{if(!e.http){link.classList.remove('ok');link.querySelector('span').textContent='ขาดการเชื่อมต่อ'}console.error(e);return null});
function setControls(on){attached=on;$('enableBtn').disabled=on;$('enableBtn').textContent=on?'PWM เปิดอยู่':'เปิด PWM เซอร์โว';['upBtn','downBtn','stopBtn','releaseBtn'].forEach(id=>$(id).disabled=!on)}
$('enableBtn').onclick=async()=>{if(!confirm('เมื่อเปิด PWM เซอร์โวจะไปตำแหน่งกึ่งกลางก่อน\nตรวจว่ากลไกพร้อมเคลื่อนที่แล้วหรือไม่?'))return;const r=await api('/api/enable?on=1',{method:'POST'});if(r)refresh()};
async function sendJog(direction){
  if(jogBusy||(!attached&&direction!==0))return;
  jogBusy=true;
  await api(`/api/jog?dir=${direction}`,{method:'POST'});
  jogBusy=false;
  if(pendingStop){pendingStop=false;await sendJog(0)}
}
function startJog(button,direction,event){
  if(!attached||heldButton)return;
  event.preventDefault();
  heldButton=button;button.classList.add('held');
  if(event.pointerId!==undefined)button.setPointerCapture?.(event.pointerId);
  sendJog(direction);
  jogTimer=setInterval(()=>sendJog(direction),300);
}
function stopJog(){
  if(!heldButton)return;
  clearInterval(jogTimer);jogTimer=null;
  heldButton.classList.remove('held');heldButton=null;
  if(jogBusy)pendingStop=true;else sendJog(0).then(refresh);
}
function bindJog(id,direction){
  const button=$(id);
  button.addEventListener('pointerdown',event=>startJog(button,direction,event));
  button.addEventListener('pointerup',stopJog);
  button.addEventListener('pointercancel',stopJog);
  button.addEventListener('lostpointercapture',stopJog);
  button.addEventListener('keydown',event=>{if((event.key===' '||event.key==='Enter')&&!event.repeat)startJog(button,direction,event)});
  button.addEventListener('keyup',event=>{if(event.key===' '||event.key==='Enter')stopJog()});
}
bindJog('upBtn',1);bindJog('downBtn',-1);
$('stopBtn').onclick=()=>{stopJog();api('/api/stop',{method:'POST'}).then(refresh)};
$('releaseBtn').onclick=()=>{if(confirm('ปิด PWM อาจทำให้เสายกตกลงมา\nต้องการปล่อยแรงจริงหรือไม่?')){stopJog();api('/api/enable?on=0',{method:'POST'}).then(refresh)}};
async function refresh(){const r=await api('/api/status');if(!r)return;const s=await r.json();setControls(s.attached);$('servoState').textContent=s.attached?'เปิด PWM':'ปิด PWM';$('motionState').textContent=s.moving?(s.direction>0?'กำลังยก':'กำลังลด'):'หยุด';$('positionState').textContent=s.currentPercent+'%';$('pulseValue').textContent=`ประมาณ ${s.currentUs} µs`;$('travelBar').style.width=s.currentPercent+'%';$('positionLabel').textContent=s.currentPercent>=98?'บนสุด':s.currentPercent<=2?'ล่างสุด':'ระหว่างทาง'}
setInterval(refresh,400);refresh();
window.addEventListener('blur',stopJog);
document.addEventListener('visibilitychange',()=>{if(document.hidden)stopJog()});
window.addEventListener('pagehide',()=>{if(attached)navigator.sendBeacon('/api/stop')});
</script>
</body>
</html>
)HTML";
