// ring.js — วงแสงบนพื้นรอบหุ่น (25 ธ.ค. 2026 · รอบ 2: "ไม่แข็งทื่อ") แทนวงกลมที่เรนเดอร์ติดมากับภาพ
// ริบบิ้นแสงสองเส้นไหวสวนกัน ขอบคมข้างเดียว เรืองนุ่มอีกข้าง แสงสว่างวิ่งไปตามเส้น · พร้อมขับมีระลอกแผ่ออก · ออฟไลน์หรี่และหยุดวาด
// คำนวณเป็นมิลลิเมตรบนพื้นด้วยกล้องตัวเดียวกับที่เรนเดอร์หุ่น แล้วเอาเงาหุ่น (m-*.webp) บังส่วนที่อยู่หลังตัว
import { perf } from './perf.js?v=1';
const VERT = '#version 300 es\nin vec2 a;out vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}';
const FRAG = `#version 300 es
precision highp float; in vec2 v; out vec4 o;
uniform float t,on,live; uniform vec3 tone; uniform sampler2D mask; uniform vec4 crop; uniform vec3 cam; uniform float k;
const float TAU=6.2831853;
float hump(float a,float w){ a=abs(mod(a+TAU*.5,TAU)-TAU*.5); return exp(-a*a/(w*w)); }
void main(){
  float h=cam.y-cam.z, L=length(vec2(cam.x,h)); vec3 f=vec3(-cam.x,0.,-h)/L, u=vec3(-h/L,0.,cam.x/L);
  vec3 d=f+vec3(0.,1.,0.)*((v.x-.5)/k)+u*((.5-v.y)*.5625/k);
  if(d.z>-.02){ o=vec4(0.); return; }
  vec3 p=vec3(cam.x,0.,cam.y+2.7); p+=d*(-p.z/d.z); float r=length(p.xy), th=atan(p.y,p.x);
  if(r<150.||r>640.){ o=vec4(0.); return; }
  float px=max(fwidth(r),.6), a1=8.*sin(2.*th+t*.31)+5.*sin(3.*th-t*.43)+3.*sin(5.*th+t*.6), a2=10.*sin(2.*th-t*.27+2.1)+6.*sin(3.*th+t*.37+.8)+3.*sin(4.*th-t*.52);
  float e1=r-(292.+a1*(.35+.65*live)), e2=r-(312.+a2*(.35+.65*live));
  // ความสว่างไม่เท่ากันรอบวง: ช่วงสว่างสองช่วงวิ่งช้าๆ
  float b1=.2+.9*hump(th-t*.34,.95)+.65*hump(th-t*.34-3.3,.6)+.3*hump(th+t*.2-1.6,.5), b2=.14+.8*hump(th+t*.26-2.2,.8)+.6*hump(th+t*.26+1.2,.55);
  float w1=max(1.5,px*.8), w2=max(1.,px*.7);
  float line1=exp(-e1*e1/(w1*w1))*b1, line2=exp(-e2*e2/(w2*w2))*b2*.8;
  float in1=e1<0.?exp(e1/34.):exp(-e1/5.), in2=e2>0.?exp(-e2/42.):exp(e2/6.);
  float soft=in1*b1*.34+in2*b2*.24+(exp(-abs(e1)/9.)*b1+exp(-abs(e2)/8.)*b2)*.42;
  float rip=0.; if(live>.01) for(int i=0;i<3;i++){ float q=fract(t*.12+float(i)/3.), c=r-(318.+q*250.+7.*sin(3.*th+t*.5+float(i)*2.)); rip+=(exp(-c*c/(18.+300.*q))*.3+(c<0.?exp(c/40.):0.)*.09)*(1.-q)*(1.-q)*smoothstep(0.,.12,q); }
  rip*=live*(.45+.55*hump(th-.2,1.5));
  vec3 white=mix(vec3(1.),tone,.18), cool=mix(tone,vec3(.36,.34,1.),.3);
  vec3 c=white*(line1+line2)*1.15+tone*soft*.95+cool*rip; c*=on*(1.-smoothstep(430.,620.,r));
  vec2 m=(v-crop.xy)/crop.zw; if(m.x>0.&&m.x<1.&&m.y>0.&&m.y<1.) c*=1.-texture(mask,m).a;
  c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.*step(.002,c.b);
  o=vec4(c,0.);
}`;
const LOOK = { ready: { tone: [0.62, 0.36, 1], on: 1, live: 1 }, warn: { tone: [1, 0.6, 0.16], on: 0.85, live: 0.35 }, off: { tone: [0.46, 0.36, 0.86], on: 0.34, live: 0 } };
const calm = matchMedia('(prefers-reduced-motion: reduce)');

export function createRing(cam, crop) {
  const cv = document.createElement('canvas'); cv.className = 'ring-cv'; cv.setAttribute('aria-hidden', 'true');
  const g = cv.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
  if (!g) return { el: cv, look() {}, mask() {}, kick() {} };
  let P, U, tex, cur = { tone: [...LOOK.off.tone], on: 0, live: 0 }, want = LOOK.off, raf = 0, last = 0, time = 4, lastMask = null;
  function init() {
    P = g.createProgram();
    for (const [k, s] of [[g.VERTEX_SHADER, VERT], [g.FRAGMENT_SHADER, FRAG]]) { const o = g.createShader(k); g.shaderSource(o, s); g.compileShader(o); g.attachShader(P, o); }
    g.linkProgram(P); if (!g.getProgramParameter(P, g.LINK_STATUS)) { console.warn('ring', g.getProgramInfoLog(P)); P = null; return; }
    g.useProgram(P); g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW);
    const a = g.getAttribLocation(P, 'a'); g.enableVertexAttribArray(a); g.vertexAttribPointer(a, 2, g.FLOAT, false, 0, 0);
    U = Object.fromEntries(['t', 'on', 'live', 'tone', 'crop', 'cam', 'k'].map(n => [n, g.getUniformLocation(P, n)]));
    g.uniform4f(U.crop, crop.x, crop.y, crop.w, crop.h); g.uniform3f(U.cam, cam.d, cam.z, cam.ty); g.uniform1f(U.k, cam.k);
    tex = g.createTexture(); g.bindTexture(g.TEXTURE_2D, tex); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, 1, 1, 0, g.RGBA, g.UNSIGNED_BYTE, new Uint8Array(4));
    for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v);
  }
  init();
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); P = null; }); cv.addEventListener('webglcontextrestored', () => { init(); lastMask = null; kick(); });
  function kick() { if (!raf && P && cv.isConnected && !document.hidden) { last = 0; raf = requestAnimationFrame(frame); } }
  function frame(now) {
    raf = 0; if (!P || !cv.isConnected) return;
    if (last && now - last < 22) { raf = requestAnimationFrame(frame); return; }                 // ~40 fps พอสำหรับแสงที่ไหวช้า
    const dt = Math.min(0.06, last ? (now - last) / 1000 : 0.02), k = calm.matches ? 1 : 1 - Math.exp(-dt * 2.4); last = now; let far = 0;
    for (const n of ['on', 'live']) { far += Math.abs(want[n] - cur[n]); cur[n] += (want[n] - cur[n]) * k; } cur.tone = cur.tone.map((x, i) => x + (want.tone[i] - x) * k);
    if (!calm.matches) time += dt * (0.25 + cur.live * 0.95);
    const s = Math.min(1.25, devicePixelRatio || 1) * perf.scale, W = Math.round(cv.clientWidth * s), H = Math.round(cv.clientHeight * s); if (!W) return;
    if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; g.viewport(0, 0, W, H); }
    g.uniform1f(U.t, time); g.uniform1f(U.on, cur.on); g.uniform1f(U.live, cur.live); g.uniform3fv(U.tone, cur.tone); g.drawArrays(g.TRIANGLES, 0, 3);
    if (far > 0.01 || !calm.matches && !perf.still && want.live > 0) raf = requestAnimationFrame(frame);
  }
  document.addEventListener('visibilitychange', kick); new ResizeObserver(kick).observe(cv); perf.on(kick);
  return {
    el: cv, kick, look(n) { want = LOOK[n] || LOOK.off; kick(); },
    mask(im) { if (!P || im === lastMask) return; lastMask = im; g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); g.bindTexture(g.TEXTURE_2D, tex); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, im); kick(); },
  };
}
