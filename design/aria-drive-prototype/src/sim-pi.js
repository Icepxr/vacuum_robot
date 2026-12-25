// Pi + ESP32 จำลอง สำหรับเปิดหน้า /drive เดิมแบบออฟไลน์ (โหลดก่อน drive.js) · ไม่ใช้กับหุ่นจริง
// พูดโปรโตคอลเดียวกับ mrc_web.py: hello / sys / tele / nack / capture / reading / cam_ctl
// สมมติเพื่อการแสดงผล: ความเร็วหมุน (หน่วงให้ดูภาพทัน) ค่าอากาศ เลขมิเตอร์ เวลาตอบ
(()=>{
const mode=(()=>{try{return window.frameElement.dataset.sim||'ok'}catch(_){return 'ok'}})();   // ok | warn (ESP32 เงียบ) | off (ต่อ Pi ไม่ได้)
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),now=()=>performance.now();
const TURN=.24,US=2000/180;
const bot={...stage.start,v:0,w:0,tv:0,tw:0,cmdAt:-1e9,lost:false,time:0,suction:0,brush:0,spinTo:0,fold:2000,trips:0};
const lift={us:2000,to:2000,rate:37*US},tilt={us:1500,to:1500,rate:187*US};       // เสา 45° (กลับทิศ) · กล้อง 90°
const liftDeg=()=>(2500-lift.us)/US,tiltDeg=()=>(tilt.us-500)/US;
const ctl={zoom:1,zoom_max:5,pan:0,tilt:0,af:true,focus:.5,hw:{af:true,focus:true},sw_zoom:false,res:'1080p'};
const limits={v_max:810,w_max:6231},rooms=stage.rooms;
const registry=()=>({registry_version:1,registry_pulled_at:new Date().toISOString(),rooms,rooms_without_meter:[],meters:stage.meters.length,message:'รายชื่อเป็นรุ่นล่าสุดแล้ว (จำลอง)'});
let pending=[],shots=0,sock=null,dark=null,lifted=0,relLift=false,relTilt=false;

/* ── กล้อง: แทน <img id=cam> ด้วย canvas ที่ทำตัวเหมือน img ── */
const img=document.getElementById('cam'),cv=document.createElement('canvas');
cv.id='cam';cv.className='cam';cv.width=1920;cv.height=1080;cv.setAttribute('role','img');cv.setAttribute('aria-label',stage.label);
img.replaceWith(cv);
let shown=false,srcT=0;
Object.defineProperties(cv,{naturalWidth:{get:()=>shown?cv.width:0},naturalHeight:{get:()=>shown?cv.height:0},complete:{get:()=>shown},
 src:{get:()=>'',set(){clearTimeout(srcT);shown=false;srcT=setTimeout(()=>{shown=mode!=='off'&&ready();cv.dispatchEvent(new Event(shown?'load':'error'))},260)}}});
let glOk=null;const ready=()=>glOk??(glOk=stage.init(cv));
const eye=()=>({x:bot.x+Math.sin(bot.yaw)*.08,y:.142+.352*clamp((liftDeg()-45)/90,0,1.4),z:bot.z+Math.cos(bot.yaw)*.08,yaw:bot.yaw,pitch:(tiltDeg()-90)*Math.PI/180,
 zoom:view.zoom,pan:view.pan,tilt:view.tilt,rx:bot.x,rz:bot.z,dark,time:bot.time});
const view={zoom:1,pan:0,tilt:0};
function step(dt){
 if(now()-bot.cmdAt>300&&(bot.tv||bot.tw)){bot.tv=bot.tw=0;bot.lost=true;bot.trips++}   // deadman เหมือนของจริง
 const hold=now()<bot.spinTo,e=1-Math.exp(-dt/.12);
 bot.v+=((hold?0:bot.tv)-bot.v)*e;bot.w+=((hold?0:bot.tw)-bot.w)*e;
 if(Math.abs(bot.v)<1&&!bot.tv)bot.v=0;
 bot.yaw-=bot.w/1000*TURN*dt;
 [bot.x,bot.z]=stage.move(bot.x+Math.sin(bot.yaw)*bot.v/1000*dt,bot.z+Math.cos(bot.yaw)*bot.v/1000*dt);
 if(bot.suction)stage.clean(bot.x,bot.z);
 bot.time+=dt;
 for(const a of [lift,tilt])a.us+=clamp(a.to-a.us,-a.rate*dt,a.rate*dt);
 for(const k of ['zoom','pan','tilt'])view[k]+=(ctl[k]-view[k])*(1-Math.exp(-dt/.1));
 const night=document.documentElement.dataset.theme==='night'?1:0;
 dark=dark===null?night:dark+(night-dark)*(1-Math.exp(-dt/.25));
}
let last=0,slow=0;
function frame(t){
 const raw=last?(t-last)/1000:.016;last=t;step(Math.min(.05,raw));
 if(shown){
  stage.draw(cv,eye());
  slow=raw>.024&&raw<.2?slow+1:Math.max(0,slow-1);
  if(slow>25&&cv.width>960){cv.width=Math.round(cv.width*.8/16)*16;cv.height=cv.width*9/16;slow=0}   // เครื่องวาดไม่ทัน = ลดความละเอียด
 }
 requestAnimationFrame(frame);
}
requestAnimationFrame(frame);

/* ── ถ่ายมิเตอร์ ── */
function capture(emit){
 if(!shown)return emit({t:'capture',ok:false,reason:'ไม่มีภาพจากกล้อง'});
 stage.draw(cv,eye());
 const k=stage.aim(cv,eye()),ok=!!k?.clear,c=document.createElement('canvas');c.width=640;c.height=320;
 const w=k?Math.max(k.r-k.l,(k.b-k.t)*2)*1.1:cv.width*.4,cx=k?(k.l+k.r)/2:cv.width/2,cy=k?(k.t+k.b)/2:cv.height/2;
 c.getContext('2d').drawImage(cv,cx-w/2,cy-w/4,w,w/2,0,0,640,320);
 const id='sim-'+(++shots),water=k?.m.type==='water';
 const item={local_id:id,captured_at:new Date().toISOString(),value:ok?k.m.value:null,confidence:ok?.94:0,crop_url:c.toDataURL('image/jpeg',.88)+'#',ocr_engine:'tr',
  model_hint:k?{kind:water?'water':'elec',kind_conf:.97,why:ok?null:'no_digits'}:{why:'no_meter'}};
 emit({t:'capture',ok:true,image:id+'.jpg'});
 setTimeout(()=>{pending.unshift(item);emit({t:'reading',pending:true,...item})},480);
}

/* ── WebSocket ── */
class SimSocket{
 constructor(){
  this.readyState=0;sock=this;this.timers=[];
  if(mode==='off'){this.timers.push(setTimeout(()=>this.close(),700));return}
  this.timers.push(setTimeout(()=>{
   this.readyState=1;this.onopen?.();this.emit({t:'hello',events:[]});this.sys(false);
   this.timers.push(setTimeout(()=>{this.alive=mode==='ok';this.sys();this.timers.push(setInterval(()=>this.sys(),1000),setInterval(()=>this.tele(),100))},900));
  },650));
 }
 emit(o){if(this.readyState===1)this.onmessage?.({data:JSON.stringify(o)})}
 close(){this.timers.forEach(clearTimeout);this.readyState=3;this.onclose?.()}
 sys(){
  this.emit({t:'sys',cam_ok:glOk!==false,cpu_temp_c:52,disk_free_mb:41200,link:{alive:!!this.alive,age_s:this.alive?.04:null},cleaning:{suction:bot.suction,brush:bot.brush},
   drive:{v:bot.v,w:bot.w,tripped:bot.trips},cam_ctl:ctl,limits,air:{available:true,validity:0,rating:'good',eco2_ppm:642,tvoc_ppb:118,aqi:2,temp_c:27.4,rh_pct:61}});
 }
 tele(){
  if(!this.alive)return;
  const moving=Math.abs(bot.v)>5||Math.abs(bot.w)>30;
  this.emit({t:'tele',state_name:moving||now()-bot.cmdAt<300?'MANUAL':'IDLE',v:Math.round(now()<bot.spinTo?0:bot.tv),w:Math.round(bot.w),v_meas:Math.round(bot.v),v_src:'enc+imu',duty_l:Math.round((bot.v-bot.w*.13)/.81),duty_r:Math.round((bot.v+bot.w*.13)/.81),
   us_l:relLift?0:Math.round(lift.us),us_r:relTilt?0:Math.round(tilt.us),vbat_mV:0,mast:liftDeg()>47?2:0,spinup_hold:now()<bot.spinTo,comm_lost:bot.lost,suction_on:!!bot.suction,brush_on:!!bot.brush});
  bot.lost=false;
 }
 send(s){
  const m=JSON.parse(s),nack=reason=>this.emit({t:'nack',reason});
  switch(m.t){
   case 'drive':bot.tv=clamp(m.v,-limits.v_max,limits.v_max);bot.tw=clamp(m.w,-limits.w_max,limits.w_max);bot.cmdAt=now();break;
   case 'release':case 'stop':bot.tv=bot.tw=0;break;
   case 'estop':bot.tv=bot.tw=bot.v=bot.w=0;bot.suction=bot.brush=0;lift.to=bot.fold;break;
   case 'mast_fold':bot.fold=m.us;break;
   case 'x':relTilt=!m.us;if(m.us)tilt.to=clamp(m.us,500,2500);break;
   case 'm':relLift=!m.us;if(m.us)lift.to=clamp(m.us,300,2500);break;
   case 'clean':{
    const up=liftDeg()>47,on=(m.suction&&!bot.suction)||(m.brush&&!bot.brush&&!up);
    if(m.brush&&up)nack('MAST_UP');
    bot.suction=m.suction;bot.brush=up?0:m.brush;if(on)bot.spinTo=now()+1000;break}
   case 'limits':limits.v_max=clamp(m.v_max,50,810);limits.w_max=clamp(m.w_max,500,6231);this.emit({t:'limits',...limits});break;
   case 'cam':Object.assign(ctl,(({t,...r})=>r)(m));ctl.zoom=clamp(ctl.zoom,1,5);this.emit({t:'cam_ctl',...ctl});break;
   case 'capture':setTimeout(()=>capture(o=>this.emit(o)),60);
  }
 }
}
window.WebSocket=SimSocket;

/* ── /api ── */
let roi={x:0,y:0,w:1,h:1};
window.fetch=async(url,opt={})=>{
 await new Promise(r=>setTimeout(r,mode==='off'?400:120));
 if(mode==='off')throw new TypeError('sim offline');
 const u=String(url),body=opt.body?JSON.parse(opt.body):{},json=o=>({ok:true,status:200,json:async()=>structuredClone(o)});
 if(u==='/api/pending')return json({items:pending,...registry()});
 if(u.startsWith('/api/pending/')){const id=u.slice(13);pending=pending.filter(p=>p.local_id!==id);setTimeout(()=>sock?.emit({t:'decided',local_id:id}),20);return json({ok:true})}
 if(u.startsWith('/api/registry'))return json(registry());
 if(u==='/api/roi'){if(body.crop)roi=body.crop;return json({ok:true,crop:roi})}
 if(u==='/api/cam')return json(ctl);
 return {ok:false,status:404,json:async()=>({})};
};
window.simBot=bot;   // ไว้ตรวจตอนทดสอบ
})();
