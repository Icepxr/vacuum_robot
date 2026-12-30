// ภาพกล้องจำลอง: สนามทดสอบ วาดด้วย WebGL2 (ใช้โดย sim-pi.js) · หน่วยเมตร x = ขวา z = เข้าหากำแพงมิเตอร์ไฟ
// จากสเปกภารกิจ (Autonomous_Utility_Robot_Mission_Specs): โซนขยะ 100×250 · รูปตัว L รวม 3.5 ตร.ม. · น้ำ ⌀10 สูง 5 ซม. ที่ 1 ขวาห่างบน 100 / 2 ซ้ายติดบน / 3 ซ้ายห่างบน 100
//   ไฟ 10×10×2.5 ซม. ขอบล่างสูง 60 ซม. กึ่งกลางที่ 25/50/75 ซม. ของกำแพง 100 ซม. · ขยะ 5 มม. 30 ชิ้น ("ขอบบน" ของแบบ = ด้าน x −1.25)
// ประมาณจากรูปถ่าย: แผงกั้น 45×35 ซม. ระยะแผงถึงเทป ช่องขาว ตำแหน่งในช่อง มุมหันของมิเตอร์น้ำ ห้องรอบสนาม · ดู 08_การคำนวณ/46 · เลขมิเตอร์และจุดเริ่มเป็นค่าสมมติ
const stage=(()=>{
const F=.8,CY=.46,WALL=2.28;
const start={x:.62,z:.42,yaw:-.12},rooms=['101','102','103'],label='ภาพกล้องจำลอง สนามทดสอบ';
const water=(room,x,z,a,value)=>({type:'water',room,value,c:[x,.05,z],r:[Math.cos(a),0,Math.sin(a)],u:[-Math.sin(a),0,Math.cos(a)],n:[0,1,0],h:.05});
const meters=[water('101',-.15,1.38,0,1188),water('102',-1.16,.15,3.1,2045),water('103',-.165,.175,2.12,869),
 ...[.5,.75,1].map((x,i)=>({type:'electric',room:rooms[i],value:[4207,3469,7135][i],c:[x,.65,WALL-.025],r:[1,0,0],u:[0,1,0],n:[0,0,-1],h:.05}))];
// แผงกั้น [x0,z0,x1,z1,จำนวนแผง]
const fences=[[1.355,0,1.355,WALL,5],[-1.355,0,-1.355,1.37,3],[-1.355,0,1.355,0,6],[-1.355,1.37,-.45,1.37,2],[-.45,1.37,-.45,WALL,2]];
let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
const trash=[...Array(30)].map(()=>[rnd()*2.4-1.2,.33+rnd()*.9,1+Math.floor(rnd()*3)]);   // ขยะ 5 มม. 30 ชิ้น สุ่มในโซน · ช่องที่ 3 = สี · 0 = เก็บแล้ว
function atlas(){
 const c=document.createElement('canvas');c.width=2048;c.height=1024;
 const g=c.getContext('2d');g.textAlign='center';g.textBaseline='middle';
 meters.forEach((m,i)=>{
  g.save();g.translate(i%4*512,(i>>2)*512);g.fillStyle='#0b1ca6';g.fillRect(0,0,512,512);
  g.fillStyle='#f0563a';g.font='500 74px Kanit,sans-serif';g.fillText('REAI',256,138);
  [...String(m.value).padStart(4,'0')].forEach((d,k)=>{g.fillStyle='#05093c';g.fillRect(58+k*100,202,96,108);g.fillStyle='#fbfbfb';g.fillRect(61+k*100,205,90,102);g.fillStyle='#15151a';g.font='500 88px Kanit,sans-serif';g.fillText(d,106+k*100,262)});
  g.restore();
 });
 return c;
}
const f=v=>{const s=String(+v.toFixed(4));return /[.e]/.test(s)?s:s+'.'},v3=a=>`vec3(${a.map(f)})`;
const FS=`#version 300 es
precision highp float;
uniform vec2 R;uniform vec3 ro,rob;uniform vec2 ang;uniform vec2 sh;uniform float S,cy,foc,zoom,night,time;uniform sampler2D A;uniform sampler2D T;
out vec4 o;
const vec3 LO=vec3(-2.3,0.,-3.),HI=vec3(4.4,2.7,${f(WALL)});
const vec3 BLUE=vec3(.045,.105,.62);
float px;
vec3 cell(int i,vec2 u,float t){u=clamp(u,.004,.996);return textureLod(A,(vec2(float(i%4),float(i/4))+vec2(u.x,1.-u.y))/vec2(4.,2.),clamp(log2(px*t*4600.),0.,6.)).rgb;}
float aa(float e,float w,float t){float q=px*t+.0006;return 1.-smoothstep(w-q,w+q,e);}
float seg(vec2 p,vec2 a,vec2 b){vec2 d=b-a;return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.));}
float bar(vec2 p,vec2 a,vec2 b,float w,float t){vec2 q=abs(p-(a+b)*.5)-abs(b-a)*.5;return aa(max(q.x,q.y),w,t);}
float fdist(vec2 p){float d=9.;${fences.map(s=>`d=min(d,seg(p,vec2(${f(s[0])},${f(s[1])}),vec2(${f(s[2])},${f(s[3])})));`).join('')}return d;}
vec3 lit(vec3 c,vec3 p,vec3 n){
 vec3 amb=mix(vec3(1.04,1.03,1.05),vec3(.80,.74,.94),night);
 float ao=.8+.2*smoothstep(0.,.5,HI.z-p.z+step(.5,abs(n.z)));
 if(n.y>.5&&p.y<.01){ao*=1.-.3*exp(-fdist(p.xz)*22.);${meters.slice(0,3).map(m=>`ao*=1.-.45*exp(-max(0.,length(p.xz-vec2(${f(m.c[0])},${f(m.c[2])}))-.05)*55.);`).join('')}}
 ao*=1.+.07*n.z*sign(n.z)-.05*abs(n.x);
 vec3 fw=vec3(sin(rob.z),0.,cos(rob.z)),r=vec3(fw.z,0.,-fw.x),d=p-vec3(rob.x,.09,rob.y);
 float a=dot(d,fw),s=0.;
 for(int k=0;k<2;k++){float l=dot(d,r)-(k==0?-.08:.08);float v=d.y-.05*a;float m=max(a,.02);s+=exp(-(l*l*5.+v*v*7.)/(m*m))*smoothstep(.0,.25,a)/(1.+a*a*.3);}
 s*=.35+.65*max(0.,dot(n,-normalize(d+1e-4)));
 return c*(amb*ao+s*mix(.04,.14,night)*vec3(1.,.96,1.05));
}
void fence(vec3 ro,vec3 rd,bool X,float at,float a0,float a1,float cnt,inout float t,inout vec3 n,inout vec3 c,inout vec3 gl){
 float tt=X?(at-ro.x)/rd.x:(at-ro.z)/rd.z;if(tt<.001||tt>t)return;
 vec3 p=ro+rd*tt;float a=X?p.z:p.x;if(p.y>.366||a<a0-.024||a>a1+.024)return;
 float L=(a1-a0)/cnt,j=abs(fract((a-a0)/L+.5)-.5)*L;
 bool cap=min(length(vec2(j/.024,(p.y-.354)/.011)),length(vec2(j/.022,(p.y-.008)/.012)))<1.;
 if(!cap&&(p.y>.35||a<a0||a>a1))return;
 t=tt;gl=vec3(0.);n=X?vec3(-sign(rd.x),0.,0.):vec3(0.,0.,-sign(rd.z));
 if(cap){c=vec3(.045);return;}
 c=vec3(.33,.33,.345)*(.9+.25*p.y/.35);
 c=mix(c,vec3(.14),aa(min(min(p.y,.35-p.y),abs(j-.018)),.004,tt));
 c=mix(c,vec3(.72),aa(j,.004,tt)*.8);
}
void puck(vec3 ro,vec3 rd,int i,vec2 m,vec2 r,inout float t,inout vec3 n,inout vec3 c,inout vec3 gl){
 vec2 q=ro.xz-m,e=rd.xz;float tc=(.05-ro.y)/rd.y;vec3 p=ro+rd*tc;vec2 d=p.xz-m;
 if(tc>0.&&tc<t&&length(d)<.05){t=tc;gl=vec3(0.);n=vec3(0.,1.,0.);c=cell(i,vec2(dot(d,r),dot(d,vec2(-r.y,r.x)))/.1+.5,t);return;}
 float a=dot(e,e),b=dot(q,e),k=b*b-a*(dot(q,q)-.0025);if(k<=0.)return;
 tc=(-b-sqrt(k))/a;p=ro+rd*tc;if(tc>0.&&tc<t&&p.y>0.&&p.y<.05){t=tc;gl=vec3(0.);n=vec3((p.x-m.x)/.05,0.,(p.z-m.y)/.05);c=BLUE*(.8+.3*n.x);}
}
void box(vec3 ro,vec3 rd,int i,vec2 m,inout float t,inout vec3 n,inout vec3 c,inout vec3 gl){
 vec3 a=vec3(m-.05,HI.z-.025),b=vec3(m+.05,HI.z+.01),t0=(a-ro)/rd,t1=(b-ro)/rd,mn=min(t0,t1),mx=max(t0,t1);
 float ta=max(mn.x,max(mn.y,mn.z)),tb=min(mx.x,min(mx.y,mx.z));if(ta<=0.||ta>=tb||ta>=t)return;
 t=ta;vec3 p=ro+rd*t;gl=vec3(0.);
 if(ta==mn.z){n=vec3(0.,0.,-1.);c=cell(i,(p.xy-m)/.1+.5,t);}else{n=ta==mn.y?vec3(0.,-sign(rd.y),0.):vec3(-sign(rd.x),0.,0.);c=BLUE;}
}
vec3 scene(vec3 ro,vec3 rd,bool fine,out float t,out vec3 n){
 vec3 X=max((LO-ro)/rd,(HI-ro)/rd);t=min(X.x,min(X.y,X.z));
 vec3 p=ro+rd*t,c,gl=vec3(0.);vec3 wall=vec3(.79,.835,.825),base=vec3(.47,.51,.53);
 if(t==X.y&&rd.y<0.){
  n=vec3(0.,1.,0.);c=vec3(.80,.785,.755);float q=t/max(.12,-rd.y);
  vec2 g=abs(fract((p.xz-vec2(.216,.492))/.6+.5)-.5)*.6;c*=1.-.3*aa(min(g.x,g.y),.0015,q);
  vec2 v=p.xz;vec3 wt=vec3(.95,.945,.92);
  float w=max(max(bar(v,vec2(-.25,1.28),vec2(-.25,1.53),.012,q),bar(v,vec2(-.05,1.28),vec2(-.05,1.53),.012,q)),bar(v,vec2(-.25,1.53),vec2(-.05,1.53),.012,q));
  w=max(w,max(bar(v,vec2(-.25,.03),vec2(-.25,.28),.012,q),bar(v,vec2(-.05,.03),vec2(-.05,.28),.012,q)));
  w=max(w,max(bar(v,vec2(-1.25,.03),vec2(-1.25,.28),.012,q),bar(v,vec2(-1.05,.03),vec2(-1.05,.28),.012,q)));
  c=mix(c,wt,w);
  float b=max(bar(v,vec2(-1.05,.28),vec2(-.25,.28),.0125,q),bar(v,vec2(-.05,.28),vec2(1.25,.28),.0125,q));
  b=max(b,max(bar(v,vec2(1.25,.28),vec2(1.25,HI.z),.0125,q),bar(v,vec2(-1.25,.28),vec2(-1.25,1.28),.0125,q)));
  b=max(b,max(bar(v,vec2(-1.25,1.28),vec2(-.25,1.28),.0125,q),bar(v,vec2(-.05,1.28),vec2(.25,1.28),.0125,q)));
  b=max(b,bar(v,vec2(.25,1.28),vec2(.25,HI.z),.0125,q));
  c=mix(c,vec3(.05),b);
  if(fine&&abs(v.x)<1.25&&v.y>.28&&v.y<1.28){vec2 g0=(v-vec2(-1.25,.28))/.05;vec4 k=texelFetch(T,ivec2(g0),0)*255.;
   if(k.z>.5){vec2 e=abs(fract(g0)*.05-k.xy/255.*.05);c=mix(c,k.z<1.5?vec3(.42,.3,.17):k.z<2.5?vec3(.2,.2,.23):vec3(.62,.2,.2),aa(max(e.x,e.y),.0025,t));}}
 }else if(t==X.y){n=vec3(0.,-1.,0.);c=vec3(.9);gl+=aa(abs(fract(p.x/1.8)-.5)*1.8,.1,t)*aa(abs(fract(p.z/2.2)-.5)*2.2,.6,t)*mix(.45,.2,night);}
 else if(t==X.z&&rd.z>0.){
  n=vec3(0.,0.,-1.);c=mix(wall,base,aa(p.y,.13,t));
  float bl=step(.95,p.y)*step(p.y,2.62)*step(-2.05,p.x)*step(p.x,1.95);
  if(bl>.5){float u=fract(p.x/.085);float sl=mix(smoothstep(0.,.18,u)*(1.-.35*u),.75,clamp(px*t*14.,0.,1.));
   c=vec3(.80,.79,.82)*(.62+.4*sl);c=mix(c,vec3(.6),aa(abs(p.y-.965),.012,t));
   gl+=mix(vec3(.26,.27,.25),vec3(.2,.17,.3),night)*sl*smoothstep(.95,1.5,p.y);}
 }else if(t==X.x){
  n=vec3(-sign(rd.x),0.,0.);c=mix(wall,base,aa(p.y,.13,t));
  if(rd.x<0.){float d=aa(abs(p.z-1.2),.5,t)*aa(p.y,2.05,t);c=mix(c,vec3(.53,.54,.49),d);c=mix(c,vec3(.8),aa(length(p.yz-vec2(.98,1.62)),.03,t));}
 }else{n=vec3(0.,0.,1.);c=mix(wall,base,aa(p.y,.13,t));}
 {vec3 a=vec3(2.07,0.,1.97),b=vec3(2.5,2.7,HI.z),t0=(a-ro)/rd,t1=(b-ro)/rd,mn=min(t0,t1),mx=max(t0,t1);float ta=max(mn.x,max(mn.y,mn.z)),tb=min(mx.x,min(mx.y,mx.z));
  if(ta>0.&&ta<tb&&ta<t){t=ta;p=ro+rd*t;gl=vec3(0.);n=ta==mn.x?vec3(-sign(rd.x),0.,0.):vec3(0.,0.,-sign(rd.z));c=mix(wall*.96,base,aa(p.y,.13,t));}}
 ${fences.map(s=>s[0]===s[2]?`fence(ro,rd,true,${f(s[0])},${f(s[1])},${f(s[3])},${f(s[4])},t,n,c,gl);`:`fence(ro,rd,false,${f(s[1])},${f(s[0])},${f(s[2])},${f(s[4])},t,n,c,gl);`).join('\n ')}
 ${meters.map((m,i)=>m.type==='water'?`puck(ro,rd,${i},vec2(${f(m.c[0])},${f(m.c[2])}),vec2(${f(m.r[0])},${f(m.r[2])}),t,n,c,gl);`:`box(ro,rd,${i},vec2(${f(m.c[0])},${f(m.c[1])}),t,n,c,gl);`).join('\n ')}
 return lit(c,ro+rd*t,n)+gl;
}
void main(){
 vec2 u=(gl_FragCoord.xy-vec2(.5*R.x,R.y*(1.-cy)))/S/zoom+sh;px=1./(S*foc*zoom);
 vec3 d=normalize(vec3(u,foc));
 float a=cos(ang.y),b=sin(ang.y);d=vec3(d.x,d.y*a+d.z*b,d.z*a-d.y*b);
 a=cos(ang.x);b=sin(ang.x);d=vec3(d.x*a+d.z*b,d.y,d.z*a-d.x*b);
 d+=vec3(1e-5);
 float t;vec3 n;vec3 c=scene(ro,d,true,t,n);
 if(n.y>.5){
  vec3 p=ro+d*t;
  if(p.y<.01){float t2;vec3 n2;vec3 r=scene(p+vec3(0.,.001,0.),reflect(d,n),false,t2,n2);c=mix(c,r,.09+.5*pow(1.-abs(d.y),4.));}
 }
 vec2 v=gl_FragCoord.xy/R-.5;c*=1.-dot(v,v)*mix(.12,.16,night);
 c+=(fract(sin(dot(gl_FragCoord.xy+fract(time*7.)*91.,vec2(12.9898,78.233)))*43758.5453)-.5)*mix(.012,.016,night);
 o=vec4(c,1.);
}`;
let gl,U={};
function init(cv){
 gl=cv.getContext('webgl2',{antialias:false,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
 if(!gl)return false;
 const p=gl.createProgram();
 for(const [k,src] of [[gl.VERTEX_SHADER,'#version 300 es\nvoid main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}'],[gl.FRAGMENT_SHADER,FS]]){
  const s=gl.createShader(k);gl.shaderSource(s,src);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)){console.error(gl.getShaderInfoLog(s));return false}
  gl.attachShader(p,s);
 }
 gl.linkProgram(p);gl.useProgram(p);
 for(const n of ['R','ro','rob','ang','sh','S','cy','foc','zoom','night','time','T'])U[n]=gl.getUniformLocation(p,n);
 gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,atlas());gl.generateMipmap(gl.TEXTURE_2D);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
 gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
 gl.uniform1i(U.T,1);sweep();
 return true;
}
function sweep(){   // ส่งตำแหน่งขยะที่เหลือเข้า shader
 const d=new Uint8Array(50*20*4);
 for(const [x,z,k] of trash){const a=(x+1.25)/.05,b=(z-.28)/.05,i=((b|0)*50+(a|0))*4;if(k){d[i]=(.1+.8*(a%1))*255;d[i+1]=(.1+.8*(b%1))*255;d[i+2]=k}}
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,50,20,0,gl.RGBA,gl.UNSIGNED_BYTE,d);
}
// c = {x,y,z,yaw,pitch,zoom,pan,tilt,rx,rz,dark,time} · pan/tilt −1..1 = เลื่อนกรอบครอปตอนซูม
const shift=(c,W,H)=>{const k=.5*(1-1/c.zoom);return [c.pan*k*W/H,c.tilt*k]};
function draw(cv,c){
 const W=cv.width,H=cv.height,s=shift(c,W,H);
 gl.viewport(0,0,W,H);
 gl.uniform2f(U.R,W,H);gl.uniform1f(U.S,H);gl.uniform1f(U.cy,CY);gl.uniform1f(U.foc,F);gl.uniform1f(U.zoom,c.zoom);gl.uniform2f(U.sh,s[0],s[1]);
 gl.uniform3f(U.ro,c.x,c.y,c.z);gl.uniform3f(U.rob,c.rx,c.rz,c.yaw);gl.uniform2f(U.ang,c.yaw,c.pitch);
 gl.uniform1f(U.night,c.dark);gl.uniform1f(U.time,c.time);
 gl.drawArrays(gl.TRIANGLES,0,3);
}
// จุดในโลก → พิกเซลบน canvas · ต้องใช้สูตรเดียวกับ shader
function project(cv,c,X,Y,Z){
 const W=cv.width,H=cv.height,s=shift(c,W,H),a=X-c.x,b=Y-c.y,d=Z-c.z;
 const rx=a*Math.cos(c.yaw)-d*Math.sin(c.yaw),fz=a*Math.sin(c.yaw)+d*Math.cos(c.yaw);
 const up=b*Math.cos(c.pitch)-fz*Math.sin(c.pitch),f=fz*Math.cos(c.pitch)+b*Math.sin(c.pitch);
 return f<.03?null:[W/2+(rx/f*F-s[0])*c.zoom*H,H*CY-(up/f*F-s[1])*c.zoom*H];
}
// มิเตอร์ที่อยู่ใกล้กลางภาพที่สุด · clear = ใหญ่และหันตรงพอจะอ่านเลขได้
function aim(cv,c){
 const W=cv.width,H=cv.height;let best=null;
 for(const m of meters){
  const e=[c.x-m.c[0],c.y-m.c[1],c.z-m.c[2]],dist=Math.hypot(...e),face=(e[0]*m.n[0]+e[1]*m.n[1]+e[2]*m.n[2])/dist;
  if(face<.05)continue;
  const pts=[[1,1],[1,-1],[-1,1],[-1,-1]].map(([i,j])=>project(cv,c,...m.c.map((v,k)=>v+(i*m.r[k]+j*m.u[k])*m.h)));
  if(pts.includes(null))continue;
  const X=pts.map(p=>p[0]),Y=pts.map(p=>p[1]),l=Math.min(...X),r=Math.max(...X),t=Math.min(...Y),b=Math.max(...Y),cx=(l+r)/2,cy=(t+b)/2;
  if(cx<0||cx>W||cy<0||cy>H)continue;
  const off=Math.hypot(cx/W-.5,cy/H-.5);
  if(!best||off<best.off)best={m,l,r,t,b,off,clear:face>.38&&Math.min(r-l,b-t)>H*.06};
 }
 return best;
}
// กันหุ่น (วงกลมรัศมี .15 ม. สมมติ) ทะลุแผงกั้น กำแพง และมิเตอร์น้ำ
const solids=[...fences,[-1.4,WALL,1.4,WALL]].map(s=>[...s.slice(0,4),.15]).concat(meters.slice(0,3).map(m=>[m.c[0],m.c[2],m.c[0],m.c[2],.2]));
function move(x,z){
 for(let k=0;k<3;k++)for(const [a,b,c,d,r] of solids){
  const L=(c-a)**2+(d-b)**2,q=L?Math.max(0,Math.min(1,((x-a)*(c-a)+(z-b)*(d-b))/L)):0,ux=x-a-q*(c-a),uz=z-b-q*(d-b),l=Math.hypot(ux,uz);
  if(l<r&&l>1e-6){x+=ux/l*(r-l);z+=uz/l*(r-l)}
 }
 return [x,z];
}
function clean(x,z){let hit=false;for(const t of trash)if(t[2]&&Math.hypot(t[0]-x,t[1]-z)<.1){t[2]=0;hit=true}if(hit)sweep()}   // ดูดฝุ่นเปิดและวิ่งทับ = หาย
return {init,draw,aim,move,clean,start,rooms,meters,trash,label};
})();
