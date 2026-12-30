// แถบเลื่อนเข้าเกียร์ D: ปุ่มตามนิ้วแบบหน่วงนิด ปล่อยแล้วไหลต่อด้วยสปริงจากความเร็วนิ้ว · ไม่ถึงระยะก็ไหลกลับ P
const glide={x:0,v:0,goal:0,w:0,end:null,raf:0,last:0};
const soft=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
function glidePaint(btn,dist){
 const r=glide.x/dist,s=btn.style;
 s.setProperty('--travel',glide.x.toFixed(2)+'px');s.setProperty('--angle',(r*360).toFixed(1)+'deg');
 s.setProperty('--remain',(1-soft(.04,.4,r)).toFixed(3));s.setProperty('--target',(1-soft(.62,.86,r)).toFixed(3));
}
function glideRun(btn,dist){
 cancelAnimationFrame(glide.raf);glide.last=performance.now();
 const step=t=>{
  const g=glide,dt=Math.min(.034,Math.max(.001,(t-g.last)/1000));g.last=t;
  if(!btn.isConnected){g.x=g.v=0;g.end=slide=null;return}
  if(slide){const n=g.x+(g.goal-g.x)*(1-Math.exp(-dt/.032));g.v+=((n-g.x)/dt-g.v)*.35;g.x=n}
  else{                                                        // สปริงหน่วงวิกฤต ไม่เด้งเลยปลาย
   const d=g.x-g.goal,k=g.v+g.w*d,e=Math.exp(-g.w*dt);
   g.x=g.goal+(d+k*dt)*e;g.v=(g.v-g.w*k*dt)*e;
   if(g.x<0||g.x>dist){g.x=Math.min(dist,Math.max(0,g.x));g.v=0}
   if(Math.abs(g.x-g.goal)<.4&&Math.abs(g.v)<12){
    g.x=g.goal;g.v=0;glidePaint(btn,dist);
    if(g.end){g.end=null;shift(true)}
    btn.removeAttribute('style');void btn.offsetWidth;btn.classList.remove('pressed');return;
   }
  }
  glidePaint(btn,dist);g.raf=requestAnimationFrame(step);
 };
 glide.raf=requestAnimationFrame(step);
}
document.addEventListener('pointerdown',e=>{
 const btn=e.target.closest('.shifter:enabled');
 if(!btn||e.button!==0||slide||glide.end||$('.deck').classList.contains('driving'))return;
 btn.setPointerCapture(e.pointerId);
 const dist=btn.offsetWidth-btn.querySelector('.knob').offsetWidth-14;
 if(!btn.classList.contains('pressed'))glide.x=glide.v=0;
 slide={btn,dist,id:e.pointerId,x:e.clientX-glide.x,from:e.clientX,moved:false};
 glide.goal=glide.x;btn.classList.add('pressed','held');glideRun(btn,dist);
});
document.addEventListener('pointermove',e=>{
 if(!slide||e.pointerId!==slide.id)return;
 glide.goal=Math.min(slide.dist,Math.max(0,e.clientX-slide.x));
 if(Math.abs(e.clientX-slide.from)>5)slide.moved=true;
});
for(const ev of ['pointerup','pointercancel','lostpointercapture'])document.addEventListener(ev,e=>{
 if(!slide||slide.id!==e.pointerId)return;
 const {btn,dist,moved}=slide,at=glide.goal/dist;slide=null;btn.classList.remove('held');
 if(moved)blockClick=performance.now()+350;
 const go=ev==='pointerup'&&(at>=.79||at>.5&&at+glide.v/dist*.12>=.9);
 glide.end=go||null;glide.goal=go?dist:0;glide.w=go?20:13;
 if(matchMedia('(prefers-reduced-motion:reduce)').matches){glide.x=glide.goal;glide.v=0}
});
