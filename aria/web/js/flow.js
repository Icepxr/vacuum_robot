// flow.js — ภาพโลโก้แก้วม่วงของผู้ใช้บนหน้าเข้าสู่ระบบ ให้มีชีวิต (25 ธ.ค. 2026)
// แสงไหลไปตามขอบแก้ว สว่างขึ้นใต้เมาส์ · ชี้ปุ่ม = ทั้งภาพสว่างขึ้น · เข้าได้แล้ว = พุ่งเข้าหาดาวกลางโลโก้ ส่วนมืดละลายก่อน เหลือเส้นแสงแล้วจาง
// จอแนวตั้งใช้ flow-tall.webp (ภาพเดียวกัน ต่อแถบแสงบนล่างให้ยาว) · ไม่มี WebGL = ภาพนิ่ง
import { perf } from './perf.js?v=1';
const ART = { wide: { src: 'img/flow.webp?v=1', a: 2560 / 1440, x: 0.5, y: 0.4 }, tall: { src: 'img/flow-tall.webp?v=1', a: 1080 / 2272, x: 0.5, y: 0.375 } };
const STAR = { wide: [0.5, 0.223], tall: [0.4971, 0.302] };
const VERT = 'attribute vec2 a;varying vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}';
const FRAG = `precision highp float; varying vec2 v; uniform sampler2D art; uniform vec4 fit; uniform vec2 star,ptr; uniform float t,p,intro,wake,near,asp,tall;
void main(){
  vec2 s=(star-fit.xy)/fit.zw, q=s+(v-s)/(1.+p*p*1.7);
  vec2 uv=fit.xy+q*fit.zw;
  uv+=vec2(sin(uv.y*7.+t*.42)+.6*sin(uv.y*13.-t*.31),sin(uv.x*6.-t*.36)+.5*sin(uv.x*11.+t*.27))*.0016;
  vec3 c=texture2D(art,uv).rgb; float l=max(c.r,max(c.g,c.b));
  float b=dot(uv,vec2(5.2,2.1))-t*.55+.7*sin(uv.y*4.+t*.2), band=pow(.5+.5*sin(b),3.)+.6*pow(.5+.5*sin(b*.53+2.),4.);
  vec2 d=(v-s)*vec2(asp,1.), m=(v-ptr)*vec2(asp,1.);
  float lit=.62+.55*band+near*1.1*exp(-dot(m,m)*9.)+wake*.55;
  c=c*lit+c*l*l*(.35*band+.5*wake);
  float r=smoothstep(0.,.55,intro*2.2-length(d)); c*=r*(1.+1.6*(1.-r)*l);
  c*=mix(1.,.3,smoothstep(mix(.6,.5,tall),mix(1.,.82,tall),v.y)*(1.-p));
  c+=c*p*1.4; float a=1.-smoothstep(0.,.3,p*1.32-l*.62*(1.-p*.4)-.02*step(p,.001));
  c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.;
  gl_FragColor=vec4(clamp(c,0.,1.)*a,a);
}`;
export function createFlow(host, quick) {                                  // quick = กลับมาจาก Google แล้ว ไม่ต้องรอแสงแผ่จากดาว
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, cv = document.createElement('canvas'), img = new Image();
  cv.className = 'fl'; img.className = 'fl'; img.alt = ''; host.replaceChildren(img, cv);
  const g = cv.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false }); let kind = null, U = null, raf = 0, last = 0, t = 0, dead = false, intro = calm ? 1.3 : quick ? 0.5 : 0, wake = 0, wakeTo = 0, near = 0, nearTo = 0, p = 0, out = 0, ready = null;
  const ptr = [0.5, 0.4], ptrTo = [0.5, 0.4];
  const pickArt = () => { const k = innerWidth / innerHeight < 1.12 ? 'tall' : 'wide'; if (k === kind) return; kind = k; ready = null; const a = ART[k]; img.style.objectPosition = `${a.x * 100}% ${a.y * 100}%`; img.src = a.src; img.decode().then(() => { if (kind !== k || !U) return; ready = k; g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, img); cv.classList.add('on'); img.style.visibility = 'hidden'; kick(); }).catch(() => {}); };
  if (g) {
    const P = g.createProgram(); for (const [k, s] of [[g.VERTEX_SHADER, VERT], [g.FRAGMENT_SHADER, FRAG]]) { const o = g.createShader(k); g.shaderSource(o, s); g.compileShader(o); g.attachShader(P, o); } g.linkProgram(P);
    if (g.getProgramParameter(P, g.LINK_STATUS)) {
      g.useProgram(P); g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); const a = g.getAttribLocation(P, 'a'); g.enableVertexAttribArray(a); g.vertexAttribPointer(a, 2, g.FLOAT, false, 0, 0);
      U = Object.fromEntries(['fit', 'star', 'ptr', 't', 'p', 'intro', 'wake', 'near', 'asp', 'tall'].map(n => [n, g.getUniformLocation(P, n)]));
      g.bindTexture(g.TEXTURE_2D, g.createTexture()); for (const [k, x] of [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, x);
    } else console.warn('flow', g.getProgramInfoLog(P));
  }
  // GPU ถูกดึงคืน (เครื่องหลับ/แรมเต็ม) = กลับไปใช้ภาพนิ่ง ไม่ทิ้งจอดำ
  cv.addEventListener('webglcontextlost', () => { ready = null; U = null; cv.classList.remove('on'); img.style.visibility = ''; });
  const kick = () => { if (!raf && !dead && ready && !document.hidden) { last = 0; raf = requestAnimationFrame(frame); } };
  function frame(now) {
    raf = 0; if (dead || !ready) return; const dt = Math.min(0.05, last ? (now - last) / 1000 : 0.016), e = k => 1 - Math.exp(-dt * k); last = now;
    if (!calm) { t += dt; intro = Math.min(1.3, intro + dt * 0.62); } wake += (wakeTo - wake) * e(4); near += (nearTo - near) * e(3); for (const i of [0, 1]) ptr[i] += (ptrTo[i] - ptr[i]) * e(5);
    if (out) p = Math.min(1, (now - out) / 1300);
    const s = Math.min(1.5, devicePixelRatio || 1) * perf.scale, W = Math.round(cv.clientWidth * s), H = Math.round(cv.clientHeight * s); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; g.viewport(0, 0, W, H); }
    const a = ART[ready], c = W / H, w = c > a.a ? 1 : c / a.a, h = c > a.a ? a.a / c : 1, cl = (x, m) => Math.max(0, Math.min(1 - m, x));
    g.uniform4f(U.fit, cl(a.x - w / 2, w), cl(a.y - h * (ready === 'tall' ? 0.36 : a.y), h), w, h); g.uniform2fv(U.star, STAR[ready]); g.uniform2fv(U.ptr, ptr);
    g.uniform1f(U.t, t); g.uniform1f(U.p, p * p * (3 - 2 * p)); g.uniform1f(U.intro, intro); g.uniform1f(U.wake, wake); g.uniform1f(U.near, near); g.uniform1f(U.asp, c); g.uniform1f(U.tall, ready === 'tall' ? 1 : 0); g.drawArrays(g.TRIANGLES, 0, 3);
    if (!calm && (!perf.still || intro < 1.3) || out && p < 1 || Math.abs(wakeTo - wake) > 0.01) raf = requestAnimationFrame(frame);
  }
  const move = ev => { if (ev.pointerType === 'touch') return; ptrTo[0] = ev.clientX / innerWidth; ptrTo[1] = ev.clientY / innerHeight; nearTo = 1; kick(); }, resize = () => { pickArt(); kick(); };
  addEventListener('pointermove', move, { passive: true }); addEventListener('resize', resize); document.addEventListener('visibilitychange', kick); pickArt();
  return {
    wake(on) { wakeTo = on ? 1 : 0; kick(); },
    leave() { if (!ready) { img.style.transition = 'opacity .6s'; img.style.opacity = 0; } else { out = performance.now(); kick(); } },
    stop() { dead = true; cancelAnimationFrame(raf); removeEventListener('pointermove', move); removeEventListener('resize', resize); document.removeEventListener('visibilitychange', kick); g?.getExtension('WEBGL_lose_context')?.loseContext(); host.replaceChildren(); },
  };
}
