import { LIFT_DEFAULTS, TH0, phiOf, thetaMin, pose, buildMassModel, groupMasses, servoTorque, linkStress, wander, KGFCM, statics, cog, tiltBudget, thetaFromDeg, degFromTheta, usFromDeg, thAt0, jointSweep, relAngle, bodyName, gearGeom, gearCheck, gearTeethAngles } from './lift.mjs?v=20261003k';

const $ = (id) => document.getElementById(id);
const NS = 'http://www.w3.org/2000/svg';
const f = (v, d = 1) => Number(v).toFixed(d);
function el(tag, a = {}, parent, text) { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(a)) e.setAttribute(k, v); if (text != null) e.textContent = text; if (parent) parent.appendChild(e); return e; }
function tex(src) {
  if (!window.katex) return `<code class="tex-fallback">${src.replace(/</g, '&lt;')}</code>`;
  try { return window.katex.renderToString(src, { displayMode: true, throwOnError: false, strict: 'ignore' }); } catch { return `<code class="tex-fallback">${src}</code>`; }
}
const T = s => `\\text{${s}}`;

const IN = { L: 'lf-L', n: 'lf-n', A: 'lf-A', x0: 'lf-x0', w: 'lf-w', t: 'lf-t', dBoss: 'lf-boss', dHole: 'lf-hole', dScrew: 'lf-screw',
  track: 'lf-track', thMax: 'lf-thmax', mTop: 'lf-mtop', mServo: 'lf-mservo', rho: 'lf-rho', infill: 'lf-infill', stall6: 'lf-stall6', stall48: 'lf-stall48',
  sigmaAllow: 'lf-sig', eFlex: 'lf-E', backlash: 'lf-bl', mRobot: 'lf-mrobot', usZero: 'lf-us0', usPerDeg: 'lf-uspd',
  gearM: 'lf-gm', gearZ: 'lf-gz', gearB: 'lf-gb', gearPairs: 'lf-gpairs', alpha: 'lf-alpha', ax: 'lf-ax', ex: 'lf-ex' };
let items = null, P = null, th = TH0, playing = false, dir = -1, tilt = false, showF = true, curve = [], fMaxAll = 1, ST = null;
let LOAD = { ax: 0, ex: 0 }, JS = [], gearCurve = [], gearWhich = 'bot';

function readP() {
  const p = { ...LIFT_DEFAULTS };
  for (const [k, id] of Object.entries(IN)) p[k] = Number($(id).value);
  p.n = Math.max(1, Math.round(p.n)); p.eta = Number($('lf-eta').value);
  p.liftInv = $('lf-inv').value === '1'; const t0 = $('lf-th0').value; p.thAtZero = t0 === '' ? null : Number(t0);
  p.gearShare = Number($('lf-share').value); p.gearZ = Math.round(p.gearZ); p.gearPairs = Math.max(1, Math.round(p.gearPairs));
  for (const k of ['gearM', 'gearB']) if (!(p[k] > 0)) throw new Error(`${k} ต้องมากกว่า 0`);
  if (p.gearZ < 8) throw new Error('จำนวนฟันต้อง ≥ 8');
  for (const k of ['L', 'A', 'w', 't', 'dBoss', 'dHole', 'track', 'mTop', 'rho', 'infill', 'stall6', 'stall48', 'sigmaAllow', 'eFlex', 'mRobot']) if (!(p[k] > 0)) throw new Error(`${k} ต้องมากกว่า 0`);
  if (p.dScrew >= p.dHole) throw new Error('สกรูต้องเล็กกว่ารู');
  if ((p.L / 2) - p.x0 > p.A + 1e-6) throw new Error('แขนเฟือง A สั้นเกินกว่าจะพับสุดได้ (ต้อง A ≥ L/2 − x0)');
  const tMin = thetaMin(p); if (p.thMax <= tMin + 1) throw new Error(`θmax ต้องมากกว่า θmin ${f(tMin, 2)}°`);
  if (p.thMax >= 89) throw new Error('θmax ต้องน้อยกว่า 89°');
  return p;
}

// ── ภาพกลไก ──
function drawView() {
  const svg = $('lf-view'); svg.replaceChildren();
  const q = pose(th, P), W = 520, H = 620, pad = 30, tMin = thetaMin(P);
  const qMax = pose(P.thMax, P), yMaxAll = qMax.total + 10;
  const s = Math.min((W - 2 * pad - 150) / 140, (H - 2 * pad) / yMaxAll);
  const X = x => 200 + x * s, Y = y => H - pad - y * s;
  // พื้นหลัง: สเกลความสูง
  for (let y = 0; y <= yMaxAll; y += 50) { el('line', { x1: 60, x2: 360, y1: Y(y), y2: Y(y), class: 'chart-grid' }, svg); el('text', { x: 52, y: Y(y) + 4, 'text-anchor': 'end', class: 'chart-text' }, svg, `${y}`); }
  el('text', { x: 18, y: 18, class: 'chart-text' }, svg, 'mm');
  const wd = wander(th, P), lean = tilt ? Math.atan(5 * wd.inPlane / Math.max(q.H, 1)) : 0;
  const g = el('g', { transform: `rotate(${(lean * 180 / Math.PI).toFixed(3)} ${X(0)} ${Y(P.yBot)})` }, svg);
  // ฐาน
  el('rect', { x: X(-33), y: Y(P.yBot - 4), width: 66 * s, height: (P.yBot - 4) * s, rx: 4, class: 'lf-base' }, svg);
  const gear = (cx, cy, rot) => {
    el('circle', { cx: X(cx), cy: Y(cy), r: P.x0 * s, class: 'lf-gear' }, g);
    el('line', { x1: X(cx), y1: Y(cy), x2: X(cx + P.x0 * Math.cos(rot)), y2: Y(cy + P.x0 * Math.sin(rot)), class: 'lf-spoke' }, g);
  };
  const ph = q.ph * Math.PI / 180;
  gear(-P.x0, P.yBot, Math.PI - ph); gear(P.x0, P.yBot, ph);
  gear(-P.x0, q.yTop, Math.PI + ph); gear(P.x0, q.yTop, -ph);
  const link = (x1, y1, x2, y2, cls) => el('line', { x1: X(x1), y1: Y(y1), x2: X(x2), y2: Y(y2), class: cls, 'stroke-width': Math.max(3, P.w * s) }, g);
  // แขนเฟือง
  link(P.x0, P.yBot, q.xPin, q.yBp, 'lf-arm'); link(-P.x0, P.yBot, -q.xPin, q.yBp, 'lf-arm');
  link(P.x0, q.yTop, q.xPin, q.yTp, 'lf-arm'); link(-P.x0, q.yTop, -q.xPin, q.yTp, 'lf-arm');
  // ชั้น X
  const h = P.L * Math.sin(th * Math.PI / 180), mid = Math.floor(P.n / 2);
  for (let k = 0; k < P.n; k++) {
    const y0 = q.yBp + k * h, y1 = y0 + h;
    link(-q.xPin, y0, q.xPin, y1, 'lf-link back'); link(q.xPin, y0, -q.xPin, y1, 'lf-link');
    el('circle', { cx: X(0), cy: Y((y0 + y1) / 2), r: Math.max(3, P.dBoss / 2 * s), class: 'lf-boss' }, g);
    for (const [x, y] of [[-q.xPin, y0], [q.xPin, y0], [-q.xPin, y1], [q.xPin, y1]]) el('circle', { cx: X(x), cy: Y(y), r: 2.6, class: 'lf-pin' }, g);
    if (k === mid) {   // เซอร์โว MG996R ยึดก้านหนึ่ง หมุนตามก้านนั้น
      const cy = (y0 + y1) / 2, ang = -th;
      const sg = el('g', { transform: `rotate(${ang} ${X(0)} ${Y(cy)})` }, g);
      el('rect', { x: X(-10), y: Y(cy) - 20 * s, width: 40.7 * s, height: 20 * s, rx: 2, class: 'lf-servo' }, sg);
      el('text', { x: X(10), y: Y(cy) - 7 * s, class: 'lf-servo-t', 'text-anchor': 'middle' }, sg, 'MG996R');
    }
  }
  // แรงที่หมุด (ลงสีตามแรงเทียบแรงสูงสุดตลอดช่วง)
  if (showF && ST) for (const j of ST.joints) {
    const r = Math.min(1, j.F / fMaxAll), col = `hsl(${(1 - r) * 120},85%,55%)`;
    el('circle', { cx: X(j.px), cy: Y(j.py), r: 3.5 + 6 * r, fill: col, opacity: .85, stroke: '#071118', 'stroke-width': 1 }, g);
    if (j.F >= 0.6 * Math.max(...ST.joints.map(x => x.F))) el('text', { x: X(j.px) + (j.px < 0 ? -10 : 10), y: Y(j.py) + 4, 'text-anchor': j.px < 0 ? 'end' : 'start', class: 'lf-force-t' }, g, `${f(j.F, 1)} N`);
  }
  // ชุดบน
  el('rect', { x: X(-55), y: Y(q.yTop + 22), width: 110 * s, height: 10 * s, rx: 3, class: 'lf-plat' }, g);
  el('rect', { x: X(-24), y: Y(q.total), width: 48 * s, height: (q.total - q.yTop - 22) * s, rx: 6, class: 'lf-cam' }, g);
  el('text', { x: X(0), y: Y((q.total + q.yTop + 22) / 2) + 4, 'text-anchor': 'middle', class: 'lf-cam-t' }, g, `ชุดบน ${P.mTop} g`);
  // CoG
  const C = cog(th, items, P);
  const mark = (x, y, cls) => { const gg = el('g', { class: cls }, g); el('circle', { cx: X(x), cy: Y(y), r: 7 }, gg); el('line', { x1: X(x) - 10, x2: X(x) + 10, y1: Y(y), y2: Y(y) }, gg); el('line', { x1: X(x), x2: X(x), y1: Y(y) - 10, y2: Y(y) + 10 }, gg); };
  mark(C.top[0], C.top[1], 'lf-cog top'); mark(C.x, C.y, 'lf-cog');
  el('text', { x: X(C.x) - 14, y: Y(C.y) + 4, 'text-anchor': 'end', class: 'lf-cog-t' }, g, `CoG ${f(C.y, 0)}`);
  // มิติ
  const dx = X(70);
  el('line', { x1: dx, x2: dx, y1: Y(0), y2: Y(q.total), class: 'lf-dim' }, svg);
  el('text', { x: dx + 6, y: Y(q.total / 2), class: 'lf-dim-t' }, svg, `รวม ${f(q.total, 1)} mm`);
  el('line', { x1: dx + 70, x2: dx + 70, y1: Y(P.yBot), y2: Y(q.yTop), class: 'lf-dim h' }, svg);
  el('text', { x: dx + 76, y: Y((P.yBot + q.yTop) / 2), class: 'lf-dim-t h' }, svg, `H ${f(q.H, 1)}`);
  el('text', { x: X(q.xPin) + 8, y: Y(q.yBp + h * 0.5) + 4, class: 'chart-text' }, g, `θ ${f(th, 1)}°`);
  if (tilt) el('text', { x: 70, y: 30, class: 'lf-dim-t warn' }, svg, `เอียงขยาย ×5 · จริง ±${f(wd.inPlane, 1)} mm ที่ปลาย`);
}

// ── กราฟ ──
function drawChart() {
  const c = $('lf-chart'); c.replaceChildren();
  const W = 640, H = 380, Lm = 54, Rm = 56, Tm = 14, Bm = 40, tMin = thetaMin(P);
  const tauMax = Math.max(P.stall6 * 1.1, ...curve.map(k => k.tau / KGFCM)) , hMax = Math.max(...curve.map(k => k.total)) * 1.08;
  const X = t => Lm + (t - tMin) / (P.thMax - tMin) * (W - Lm - Rm), Y = v => H - Bm - v / tauMax * (H - Tm - Bm), YH = v => H - Bm - v / hMax * (H - Tm - Bm);
  for (let i = 0; i <= 5; i++) { const v = tauMax * i / 5; el('line', { x1: Lm, x2: W - Rm, y1: Y(v), y2: Y(v), class: 'chart-grid' }, c); el('text', { x: Lm - 6, y: Y(v) + 4, 'text-anchor': 'end', class: 'chart-text' }, c, f(v, 1)); el('text', { x: W - Rm + 6, y: Y(v) + 4, class: 'chart-text', fill: '#78e0aa' }, c, f(hMax * i / 5, 0)); }
  for (let t = Math.ceil(tMin / 10) * 10; t <= P.thMax; t += 10) el('text', { x: X(t), y: H - Bm + 16, 'text-anchor': 'middle', class: 'chart-text' }, c, `${t}°`);
  el('text', { x: (Lm + W - Rm) / 2, y: H - 6, 'text-anchor': 'middle', class: 'chart-text' }, c, 'มุมก้าน θ');
  el('text', { x: 12, y: 12, class: 'chart-text' }, c, 'kgf·cm'); el('text', { x: W - 48, y: 12, class: 'chart-text', fill: '#78e0aa' }, c, 'mm');
  for (const [v, col, lab] of [[P.stall6, '#ff6e6e', 'stall 6 V'], [P.stall48, '#ffb454', 'stall 4.8 V']]) {
    el('line', { x1: Lm, x2: W - Rm, y1: Y(v), y2: Y(v), stroke: col, 'stroke-dasharray': '6 5' }, c);
    el('text', { x: W - Rm - 4, y: Y(v) - 5, 'text-anchor': 'end', class: 'chart-text', fill: col }, c, lab);
  }
  el('polyline', { points: curve.map(k => `${X(k.th)},${YH(k.total)}`).join(' '), fill: 'none', stroke: '#78e0aa', 'stroke-width': 1.8 }, c);
  el('polyline', { points: curve.map(k => `${X(k.th)},${Y(k.tau / KGFCM)}`).join(' '), fill: 'none', stroke: '#30d5e8', 'stroke-width': 2.6 }, c);
  const tauNow = servoTorque(th, items, P) / KGFCM;
  el('line', { x1: X(th), x2: X(th), y1: Tm, y2: H - Bm, stroke: '#eaf6fa', opacity: .6 }, c);
  el('circle', { cx: X(th), cy: Y(tauNow), r: 5, class: 'chart-op' }, c);
}

// ── ตัวเลข สูตร ข้อสรุป ──
function readouts() {
  const q = pose(th, P), tMin = thetaMin(P), tau = servoTorque(th, items, P), wd = wander(th, P);
  const rows = [['φ แขนเฟือง', `${f(q.ph, 1)}°`], ['ψ เซอร์โวจากพับ', `${f(2 * (th - tMin), 1)}°`], ['H แกน–แกนเฟือง', `${f(q.H, 1)} mm`], ['สูงรวม', `${f(q.total, 1)} mm`],
    ['แรงบิดที่ต้องใช้', `${f(tau / KGFCM, 2)} kgf·cm`], ['SF เทียบ stall 6 V', f(P.stall6 / (tau / KGFCM), 2)], ['หมุดซ้าย–ขวา', `${f(q.pinSpan, 1)} mm`], ['เอียงในระนาบ (หมุด+เฟือง)', `±${f(tiltBudget(th, P).inPlane + tiltBudget(th, P).gear, 1)} mm`],
    ['CoG ชุดแขน (สูง)', `${f(cog(th, items, P).y, 1)} mm`], ['ΔCoG หุ่นจากท่าพับ', `+${f(cog(th, items, P).m * (cog(th, items, P).y - cog(thetaMin(P), items, P).y) / P.mRobot, 1)} mm`]];
  $('lf-readouts').innerHTML = rows.map(([k, v]) => `<div><span>${k}</span><b>${v}</b></div>`).join('');
  $('lf-th-out').value = `${f(th, 2)}°`;
  const d = degFromTheta(th, P), us = usFromDeg(d, P), inR = u => u >= P.usMin && u <= P.usMax, ok = inR(us);
  const dMax = degFromTheta(P.thMax, P), usMaxNeed = usFromDeg(dMax, P), okMax = inR(usMaxNeed);
  const dReach = (P.liftInv ? (P.usZero - P.usMin) : (P.usMax - P.usZero)) / P.usPerDeg;   // องศาสูงสุดที่เฟิร์มแวร์ยอมส่ง
  $('lf-deg').value = d; $('lf-deg-out').value = `${f(d, 1)}°`;
  $('lf-pulse').innerHTML = `ส่ง <b>$M ${Math.round(us)} µs</b> · ${ok ? 'อยู่ในช่วงเฟิร์มแวร์' : '<span class="bad">นอกช่วงเฟิร์มแวร์</span>'} ${P.usMin}–${P.usMax} µs<br>` +
    (okMax ? `ยืดสุด ${f(dMax, 1)}° = ${Math.round(usMaxNeed)} µs ✓` : `<span class="bad">ยืดสุดต้องการ ${f(dMax, 1)}° = ${Math.round(usMaxNeed)} µs — เฟิร์มแวร์ส่งได้ถึงแค่ ${f(dReach, 1)}° (θ ${f(thetaFromDeg(dReach, P), 1)}°) → ย้าย 0° หรือฮอร์น</span>`);
  $('lf-pulse').className = 'lf-pulse ' + (ok && okMax ? '' : 'bad');
  const r = (tau / KGFCM) / P.stall6;
  $('lf-gauge-bar').style.width = `${Math.min(100, r * 100)}%`; $('lf-gauge-bar').className = r > 0.8 ? 'bad' : r > 0.5 ? 'warn' : '';
  $('lf-gauge-txt').textContent = `${f(tau / KGFCM, 2)} / ${P.stall6} kgf·cm = ${f(r * 100, 0)} % ของ stall`;
  // Read-only presentation snapshot for the adjacent annotated diagram.
  window.dispatchEvent(new CustomEvent('mrc-lift-frame', { detail: { th, p: { ...P }, items, statics: ST, load: { ...LOAD } } }));
}
function steps() {
  const q = pose(th, P), tMin = thetaMin(P), d2r = Math.PI / 180, tau = servoTorque(th, items, P), tauTop = servoTorque(th, items, P) - servoTorque(th, items, P, 0);
  const st = linkStress(servoTorque(tMin, items, P), P), wd = wander(th, P);
  const c = ((P.L / 2) * Math.cos(th * d2r) - P.x0) / P.A, mech = groupMasses(items, P);
  const cogNow = cog(th, items, P), cogFold = cog(tMin, items, P), tb = tiltBudget(th, P);
  const jMax = ST ? ST.joints.reduce((a, b) => b.F > a.F ? b : a) : { F: 0, Fp: 0, shear: 0, bearing: 0, name: '-' };
  const lMax = ST ? ST.links.reduce((a, b) => b.M > a.M ? b : a) : { M: 0, sPlain: 1, name: '-' };
  const G0 = gearGeom(P), CK = gearCheck(ST?.FtBot ?? 0, P);
  const list = [
    ['มุมแขนเฟือง φ จากเงื่อนไขหมุดปลาย', 'CAD', [{ tex: String.raw`x_0 + A\cos\varphi = \tfrac{L}{2}\cos\theta \;\Rightarrow\; \varphi = \arccos\frac{${f(P.L / 2, 1)}\cos ${f(th, 2)}^\circ - ${P.x0}}{${P.A}} = \arccos(${f(c, 4)}) = ${f(q.ph, 2)}^\circ` }]],
    ['ความสูง', 'คำนวณ', [{ tex: String.raw`H = 2A\sin\varphi + nL\sin\theta = 2(${P.A})\sin ${f(q.ph, 2)}^\circ + ${P.n}(${P.L})\sin ${f(th, 2)}^\circ = ${f(2 * P.A * Math.sin(q.ph * d2r), 1)} + ${f(P.n * P.L * Math.sin(th * d2r), 1)} = ${f(q.H, 1)}\ \text{mm}` },
      { tex: String.raw`H_\text{รวม} = y_\text{เฟืองล่าง} + H + ${P.topAbove} = ${P.yBot} + ${f(q.H, 1)} + ${P.topAbove} = ${f(q.total, 1)}\ \text{mm}` }]],
    ['มุมพับต่ำสุด (ก้านขนานชน boss) และมุมเซอร์โว', 'CAD', [{ tex: String.raw`L\sin\theta\cos\theta \ge \tfrac{D_\text{boss}}{2} + \tfrac{w}{2} \;\Rightarrow\; \theta_\text{min} = \tfrac12\arcsin\frac{2(${f(P.dBoss / 2 + P.w / 2, 1)})}{${P.L}} = ${f(tMin, 2)}^\circ, \qquad \psi = 2(\theta - \theta_\text{min}) = ${f(2 * (th - tMin), 1)}^\circ` }]],
    ['องศาบนหน้าขับ → มุมก้าน → พัลส์', 'สเกลสมมติ', [{ tex: String.raw`d = ${P.liftInv ? '-' : ''}\frac{\mu s - \mu s_0}{${f(P.usPerDeg, 2)}},\qquad \theta = \theta_{0^\circ} + \frac{d}{2} = ${f(thAt0(P), 2)}^\circ + \frac{${f(degFromTheta(th, P), 1)}^\circ}{2} = ${f(th, 2)}^\circ` },
      { tex: String.raw`\mu s = ${P.usZero} ${P.liftInv ? '-' : '+'} ${f(degFromTheta(th, P), 1)}\times${f(P.usPerDeg, 2)} = ${Math.round(usFromDeg(degFromTheta(th, P), P))}\ \mu\text{s}\quad(${T('ช่วงเฟิร์มแวร์')}\ ${P.usMin}\text{–}${P.usMax})` }]],
    ['แรงบิดเซอร์โว — งานเสมือน', P.eta < 1 ? `η ${P.eta}` : 'ไม่คิดความฝืด', [{ tex: String.raw`U(\theta) = \sum_i m_i g\,y_i(\theta), \qquad \tau = \frac{1}{\eta}\frac{dU}{d\psi} = \frac{1}{2\eta}\frac{dU}{d\theta}` },
      { tex: String.raw`\tau(${f(th, 1)}^\circ) = ${f(tau, 0)}\ \text{N}\cdot\text{mm} = ${f(tau / KGFCM, 2)}\ \text{kgf}\cdot\text{cm} \quad (\text{ชุดบน } ${f(tauTop, 0)} + \text{กลไก } ${f(tau - tauTop, 0)})` },
      { note: `มวลกลไกที่เคลื่อนที่ ${f(mech.stack + mech.armBot + mech.armTop, 1)} g (CAD × ${P.rho} g/cm³ × infill ${P.infill} + MG996R ${P.mServo} g)`, tex: String.raw`SF_{6\text{V}} = \frac{${P.stall6}}{${f(tau / KGFCM, 2)}} = ${f(P.stall6 / (tau / KGFCM), 2)}, \qquad SF_{4.8\text{V}} = \frac{${P.stall48}}{${f(tau / KGFCM, 2)}} = ${f(P.stall48 / (tau / KGFCM), 2)}` }]],
    ['CoG ชุดแขนและผลต่อหุ่นทั้งคัน', 'คำนวณ', [{ tex: String.raw`\vec r_\text{CoG} = \frac{\sum m_i\vec r_i(\theta)}{\sum m_i} \;\Rightarrow\; y_\text{CoG} = ${f(cogNow.y, 1)}\ \text{mm}\ (\sum m = ${f(cogNow.m, 0)}\ \text{g}),\quad x = ${f(cogNow.x, 1)},\ z = ${f(cogNow.z, 1)}` },
      { note: `มวลหุ่นทั้งคัน ${P.mRobot} g [งบมวล v2 ไฟล์ 25 §25.8] · ฐานแขนไม่เคลื่อน`, tex: String.raw`\Delta z_\text{หุ่น} = \frac{\sum m\,(y_\theta - y_\text{พับ})}{M} = \frac{${f(cogNow.m, 0)}(${f(cogNow.y, 1)} - ${f(cogFold.y, 1)})}{${P.mRobot}} = ${f(cogNow.m * (cogNow.y - cogFold.y) / P.mRobot, 1)}\ \text{mm}` }]],
    ['แรงที่ข้อต่อ — สถิตยศาสตร์เต็มรูป', 'คำนวณ', [{ tex: String.raw`\sum F_x = 0,\ \sum F_y = 0,\ \sum M = 0 \ \text{ทุกวัตถุ} \;\Rightarrow\; [A]_{33\times33}\{F\} = \{W\}` },
      { tex: String.raw`F_\text{max} = ${f(jMax.F, 1)}\ \text{N}\ (${T(jMax.name)}),\quad \tau_s = \frac{F/2}{A_\text{M3}} = \frac{${f(jMax.Fp, 1)}}{4.47} = ${f(jMax.shear, 2)}\ \text{MPa},\quad \sigma_b = \frac{F/2}{d\,t} = \frac{${f(jMax.Fp, 1)}}{${P.dScrew}\times${P.t}} = ${f(jMax.bearing, 2)}\ \text{MPa}` },
      { tex: String.raw`M_\text{max} = ${f(lMax.M, 0)}\ \text{N}\cdot\text{mm}\ (${T('ก้าน ' + lMax.name)}),\quad \sigma = \frac{M/2}{t w^2/6} = \frac{${f(lMax.M / 2, 0)}}{${f(P.t * P.w * P.w / 6, 1)}} = ${f(lMax.sPlain, 2)}\ \text{MPa},\quad SF = \frac{${P.sigmaAllow}}{${f(lMax.sPlain, 2)}} = ${f(P.sigmaAllow / lMax.sPlain, 1)}` }]],
    ['เฟืองซิงก์ — รูปทรงจาก CAD และอัตราสัมผัส', 'CAD', [{ note: 'หน้าตัด STL: ฟันห่างกัน 22.5° · ศูนย์ห่าง 20 mm · ปลายฟัน 11.24 · โคน 8.52 mm', tex: String.raw`z = \frac{360^\circ}{22.5^\circ} = ${G0.z},\quad m = \frac{a}{z} = \frac{${f(G0.cd, 1)}}{${G0.z}} = ${G0.m},\quad r_a = r + m = ${f(G0.ra, 2)},\quad r_f = r - 1.25m = ${f(G0.rf, 2)}\ \text{mm}` },
      { tex: String.raw`\varepsilon = \frac{2\sqrt{r_a^2 - r_b^2} - a\sin\alpha}{\pi m\cos\alpha} = \frac{2\sqrt{${f(G0.ra, 2)}^2 - ${f(G0.rb, 2)}^2} - ${f(G0.cd, 1)}\sin ${P.alpha}^\circ}{\pi(${G0.m})\cos ${P.alpha}^\circ} = ${f(G0.eps, 2)}` },
      { tex: String.raw`\Delta\varphi = ${f(G0.phMax, 1)}^\circ - ${f(G0.phMin, 1)}^\circ = ${f(G0.dPh, 1)}^\circ = \frac{${f(G0.dPh, 1)}}{${f(G0.pa, 1)}} = ${f(G0.teethPassed, 2)}\ ${T('ซี่')},\qquad s = r\,\Delta\varphi = ${f(G0.arc, 1)}\ \text{mm}` }]],
    ['แรงที่ฟันเฟือง — ดัดโคนฟัน (Lewis)', `a ${f(P.ax, 1)} m/s²`, [{ note: 'แรงเฉื่อย −m·a ใส่ทุกวัตถุแล้วแก้สถิตยศาสตร์ชุดเดิม · แรงบิดเซอร์โวไม่เปลี่ยน (แรงด้านข้างไม่ทำงานตามทิศเคลื่อนของกลไก)', tex: String.raw`F_t^{\text{ล่าง}} = ${f(ST?.FtBot ?? 0, 2)}\ \text{N},\quad F = \frac{|F_t|\,k}{n_\text{คู่}} = \frac{${f(Math.abs(ST?.FtBot ?? 0), 2)}\times${P.gearShare}}{${P.gearPairs}} = ${f(CK.F, 2)}\ \text{N}` },
      { tex: String.raw`\sigma = \frac{F}{b\,m\,Y} = \frac{${f(CK.F, 2)}}{${P.gearB}\times${G0.m}\times${f(G0.Y, 3)}} = ${f(CK.sL, 3)}\ \text{MPa},\qquad SF = \frac{${P.sigmaAllow}}{${f(CK.sL, 3)}} = ${f(Math.min(9999, CK.sfL), 0)}` },
      { note: 'ค่ายอมให้ของแรงกดผิวฟัน PETG พิมพ์ 3D ไม่มีแหล่งยืนยัน — ใช้เทียบระหว่างกรณีเท่านั้น', tex: String.raw`\sigma_H = Z_E Z_H\sqrt{\frac{F}{b\,d}\cdot\frac{u+1}{u}} = ${f(CK.ZE, 1)}\times${f(CK.ZH, 2)}\sqrt{\frac{${f(CK.F, 2)}}{${P.gearB}\times${f(G0.d, 0)}}\times 2} = ${f(CK.sH, 2)}\ \text{MPa}` }]],
    ['การเอียงที่ยอดชุดบน', 'ประมาณการ', [{ tex: String.raw`\delta_\text{หมุด} = \frac{2c}{L\cos\theta}\cdot\frac{H(n+1)}{2} = \frac{2(${f(tb.clr, 2)})}{${f(tb.span, 1)}}\cdot\frac{${f(tb.H, 1)}(${P.n + 1})}{2} = \pm${f(tb.inPlane, 2)}\ \text{mm}\quad(\text{นอกระนาบ }\pm${f(tb.outPlane, 2)})` },
      { note: `backlash ${P.backlash} mm เป็นค่าสมมติ — ยังไม่ได้วัด`, tex: String.raw`\delta_\text{เฟือง} = \frac{2A\cos\varphi\,(b/r)}{L\cos\theta}\,H_\text{ยอด} = \pm${f(tb.gear, 2)}\ \text{mm},\qquad \delta_\text{ยืดหยุ่น} = \frac{m a}{0.15\cdot 3EI/H^3} = ${f(tb.elastic * 1000, 1)}\ \mu\text{m}\ \text{ต่อ } 1\ \text{m/s}^2` }]],
  ];
  $('lf-steps').innerHTML = list.map(([h, tag, lines]) => `<li><span class="t">${h}</span><span class="tag ${tag === 'CAD' ? 'cad' : ''}">[${tag}]</span>${lines.map(l => `${l.note ? `<p class="step-note">${l.note}</p>` : ''}<div class="math">${tex(l.tex)}</div>`).join('')}</li>`).join('');
}
function conclusions() {
  const tMin = thetaMin(P), tFold = servoTorque(tMin, items, P) / KGFCM, sf6 = P.stall6 / tFold, st = linkStress(tFold * KGFCM, P);
  const qMin = pose(tMin, P), qMax = pose(P.thMax, P), wMax = wander(P.thMax, P), w30 = wander(Math.min(30, P.thMax), P), psi = 2 * (P.thMax - tMin);
  const tMaxB = tiltBudget(P.thMax, P), cFold = cog(tMin, items, P), cMax = cog(P.thMax, items, P);
  let sFold = { jn: '-', F: 0, b: 0, sfB: 99, ln: '-', M: 0, s: 0, sfL: 99 };
  try { const s0 = statics(tMin, items, P, LOAD), jm = s0.joints.reduce((a, b) => b.F > a.F ? b : a), lm = s0.links.reduce((a, b) => b.M > a.M ? b : a);
    sFold = { jn: jm.name, F: jm.F, b: jm.bearing, sfB: P.sigmaAllow / jm.bearing, ln: lm.name, M: lm.M, s: lm.sPlain, sfL: P.sigmaAllow / lm.sPlain }; } catch {}
  const out = [
    ['ok', `ช่วงยก: สูงรวม ${f(qMin.total, 0)} → ${f(qMax.total, 0)} mm (H ${f(qMin.H, 0)} → ${f(qMax.H, 0)}) · ข้อกำหนดใหม่ตามชุดนี้ (C58) [คำนวณ]`],
    [sf6 < 1.3 ? 'bad' : sf6 < 2 ? 'warn' : 'ok', `แรงบิดสูงสุดที่ท่าพับ ${f(tFold, 2)} kgf·cm → SF ${f(sf6, 2)} เทียบ stall 6 V${P.eta < 1 ? ` (คิดความฝืด η ${P.eta})` : ' (ยังไม่คิดความฝืด — ลองเลือก η 0.65)'} · ยิ่งยืดยิ่งเบา [คำนวณ]`],
    [psi > 120 ? 'warn' : 'ok', `เซอร์โวต้องหมุน ${f(psi, 1)}° จากพับถึงยืดสุด ${psi > 120 ? '— เกิน 120° ของ datasheet (C8 ยังไม่ได้วัดช่วงจริง)' : '≤ 120° datasheet'} [คำนวณ]`],
    [(wMax.inPlane + tMaxB.gear) > 3 ? 'warn' : 'ok', `เอียงที่ยืดสุด: หมุดหลวม ±${f(wMax.inPlane, 1)} mm (หมุดซ้าย–ขวาเหลือ ${f(wMax.pinSpan, 0)} mm) + backlash เฟือง ±${f(tMaxB.gear, 1)} mm · ยืดหยุ่นของ PETG แค่ ${f(tMaxB.elastic * 1000, 0)} µm ต่อ 1 m/s² → <b>การเอียงมาจากระยะหลวม ไม่ใช่การดัด</b> · แก้ด้วยสกรูไหล่/บูช (ลองตั้งสกรู Ø 3.30) [ประมาณการ]`],
    [sFold.sfL < 2 ? 'bad' : sFold.sfL < 4 ? 'warn' : 'ok', `แรงสูงสุดที่ท่าพับ: หมุด ${sFold.jn} ${f(sFold.F, 1)} N (กดรู ${f(sFold.b, 2)} MPa · SF ${f(sFold.sfB, 1)}) · ก้าน ${sFold.ln} M ${f(sFold.M, 0)} N·mm σ ${f(sFold.s, 2)} MPa · SF ${f(sFold.sfL, 1)} (PETG σ_allow ${P.sigmaAllow} MPa) [คำนวณ]`],
    ['ok', `CoG ชุดแขน ${f(cFold.y, 0)} → ${f(cMax.y, 0)} mm จากก้นฐานแขน (Σ ${f(cMax.m, 0)} g) → ยกสุด CoG หุ่นทั้งคันสูงขึ้น ~${f(cMax.m * (cMax.y - cFold.y) / P.mRobot, 0)} mm (M ${P.mRobot} g งบมวล v2) · ค่าสัมบูรณ์ต้องรู้ตำแหน่งติดตั้งเสาบนหุ่น [คำนวณ]`],
    (() => { const G1 = gearGeom(P), wb = gearCurve.reduce((a, k) => Math.max(a, Math.abs(k.b), Math.abs(k.t)), 0), c1 = gearCheck(wb, P);
      return [G1.marginExt < 10 ? 'bad' : c1.sfL < 4 ? 'warn' : 'ok', `เฟืองซิงก์ m ${G1.m} · z ${G1.z} · b ${P.gearB} mm × ${P.gearPairs} คู่ [วัดจาก CAD] · ε ${f(G1.eps, 2)} · ใช้ฟันแค่ ${f(G1.teethPassed, 1)} ซี่ตลอดช่วงยก · แรงฟันสูงสุด ${f(wb, 1)} N ที่ a ${f(P.ax, 1)} m/s² → σ ดัดฟัน ${f(c1.sL, 2)} MPa (SF ${f(Math.min(999, c1.sfL), 0)}) → <b>ฟันเฟืองไม่ใช่จุดอ่อน</b> · ผลจริงของเฟืองคือ backlash → ปลายเอียง ±${f(tiltBudget(P.thMax, P).gear, 1)} mm ที่ยืดสุด · เหลือก่อนหลุดขบฝั่งยืด ${f(G1.marginExt, 0)}° φ [คำนวณ · α ${P.alpha}° สมมติ]`]; })(),
    (() => { try { const s0 = statics(P.thMax, items, P), s1 = statics(P.thMax, items, P, LOAD), mx = st => st.joints.reduce((a, b) => b.F > a.F ? b : a);
      const a0 = mx(s0), a1 = mx(s1); return [a1.F > 3 * a0.F ? 'warn' : 'ok', `ยืดสุดแรงที่หมุดเล็ก (สูงสุด ${f(a0.F, 1)} N ที่ ${a0.name}) แต่เมื่อหุ่นเร่ง/เบรก ${f(P.ax, 1)} m/s² แรงเฉื่อยด้านข้างทำให้สูงสุดเป็น ${f(a1.F, 1)} N ที่ ${a1.name} (×${f(a1.F / Math.max(a0.F, 1e-6), 1)}) — ยังต่ำกว่าท่าพับ ${f(fMaxAll, 1)} N · ระยะเสียดสีที่ผิวสกรูแค่ ~${f(Math.max(...JS.map(j => j.slide)), 1)} mm ต่อเที่ยว [คำนวณ]`]; } catch { return ['warn', 'คำนวณแรงด้านข้างไม่ได้']; } })(),
    ['ok', 'แขน PETG HDT ~70 °C (eSUN TDS) ทนร้อนกว่า PLA (53 °C) · creep ยังมีถ้าค้างท่าพับภายใต้แรงบิดนาน ๆ แต่เสี่ยงน้อยกว่าเดิม · ตัวถังยังเป็น PLA [สเปก + ประเมิน]'],
  ];
  $('lf-conclusions').innerHTML = out.map(([c, s]) => `<li class="${c}">${s}</li>`).join('');
}

function recompute() {
  try { P = readP(); $('lf-validation').textContent = ''; } catch (e) { $('lf-validation').textContent = `ตรวจค่าอินพุต: ${e.message}`; return; }
  if (!items) return;
  LOAD = { ax: P.ax, ex: P.ex };
  $('lf-load-pill').textContent = `สถิตยศาสตร์ 33 ตัวไม่รู้ · a ${f(P.ax, 1)} m/s² · e ${f(P.ex, 1)} mm`;
  const tMin = thetaMin(P), sl = $('lf-th');
  sl.min = tMin.toFixed(2); sl.max = P.thMax.toFixed(2);
  th = Math.min(P.thMax, Math.max(tMin, th)); sl.value = th;
  const ds = $('lf-deg'); ds.min = Math.ceil(degFromTheta(tMin, P) * 2) / 2; ds.max = Math.floor(degFromTheta(P.thMax, P) * 2) / 2;
  curve = []; for (let i = 0; i <= 60; i++) { const t = tMin + (P.thMax - tMin) * i / 60; curve.push({ th: t, ...pose(t, P), tau: servoTorque(t, items, P) }); }
  JS = jointSweep(items, P, LOAD, P.thMax);
  gearCurve = []; for (let i = 0; i <= 60; i++) { const t = tMin + (P.thMax - tMin) * i / 60; try { const s1 = statics(t, items, P, LOAD); gearCurve.push({ th: t, b: s1.FtBot, t: s1.FtTop }); } catch {} }
  try { const s0 = statics(tMin, items, P, LOAD); fMaxAll = Math.max(...s0.joints.map(j => j.F)); } catch { fMaxAll = 1; }
  const g = groupMasses(items, P);
  $('lf-mass-note').textContent = `มวลกลไกที่เคลื่อนที่ ≈ ${f(g.stack + g.armBot + g.armTop, 1)} g (CAD 279 ชิ้น) · ชุดบน = ชิ้นพิมพ์ + BRIO 63 + MG996R กล้อง 55 g (CAD ชิ้นพิมพ์ × infill ${f(g.top, 0)} g ไม่รวมกล้อง)`;
  frame();
}
function jointTable() {
  if (!ST) return;
  const sf = v => v > 0 ? P.sigmaAllow / v : Infinity, cls = x => x < 2 ? 'bad' : x < 4 ? 'warn' : 'ok';
  $('lf-joints').innerHTML = `<table class="pw-matrix lf-tbl"><thead><tr><th>ข้อต่อ</th><th>F รวม N</th><th>Fx</th><th>Fy</th><th>ต่อระนาบ N</th><th>เฉือน M3 MPa</th><th>กดรู MPa</th><th>SF รู</th></tr></thead><tbody>` +
    ST.joints.map(j => `<tr><td>${j.name}</td><td>${f(j.F, 2)}</td><td>${f(j.Fx, 2)}</td><td>${f(j.Fy, 2)}</td><td>${f(j.Fp, 2)}</td><td>${f(j.shear, 2)}</td><td>${f(j.bearing, 2)}</td><td class="${cls(sf(j.bearing))}">${f(Math.min(99, sf(j.bearing)), 1)}</td></tr>`).join('') + '</tbody></table>';
  $('lf-links').innerHTML = `<table class="pw-matrix lf-tbl"><thead><tr><th>ก้าน</th><th>M กลาง N·mm</th><th>σ เปล่า MPa</th><th>σ boss MPa</th><th>SF</th></tr></thead><tbody>` +
    ST.links.map(l => `<tr><td>ชั้น ${l.stage + 1} ${l.name}${l.stage === Math.floor(P.n / 2) ? ' (เซอร์โว)' : ''}</td><td>${f(l.M, 0)}</td><td>${f(l.sPlain, 2)}</td><td>${f(l.sBoss, 2)}</td><td class="${cls(sf(l.sPlain))}">${f(Math.min(99, sf(l.sPlain)), 1)}</td></tr>`).join('') +
    `<tr class="sum"><td>τ เซอร์โว (สถิตยศาสตร์)</td><td colspan="4">${f(ST.tau, 0)} N·mm · งานเสมือน ${f(servoTorque(th, items, { ...P, eta: 1 }), 0)} · แรงเฟือง ${f(ST.FtBot, 2)} / ${f(ST.FtTop, 2)} N</td></tr></tbody></table>`;
}
function frame() { if (!P || !items) return; try { ST = statics(th, items, P, LOAD); } catch (e) { ST = null; $('lf-validation').textContent = e.message; } drawView(); drawChart(); readouts(); jointTable(); jointCatalog(); gearView(); gearChart(); gearTables(); steps(); conclusions(); }

// ── รายละเอียดข้อต่อทุกจุด ──
function jointCatalog() {
  if (!JS.length) return;
  const now = ST ? Object.fromEntries(ST.joints.map(j => [j.name, j])) : {}, cls = x => x < 2 ? 'bad' : x < 4 ? 'warn' : 'ok';
  $('lf-jcat').innerHTML = `<table class="pw-matrix lf-tbl"><thead><tr><th>ข้อต่อ</th><th>ชนิด</th><th>เชื่อม (ล่าง → บน)</th><th>ฮาร์ดแวร์</th><th>มุมสัมพัทธ์ตอนนี้</th><th>หมุน/เที่ยว</th><th>เสียดสี/เที่ยว</th><th>F ตอนนี้ N</th><th>F สูงสุด N (θ)</th><th>SF รู</th></tr></thead><tbody>` +
    JS.map(j => { const sfb = P.sigmaAllow / ((j.Fmax / 2) / (P.dScrew * P.t));
      return `<tr><td><b>${j.name}</b></td><td>${j.kind}</td><td>${bodyName(j.below)} → ${bodyName(j.above)}</td><td>${j.hw}</td><td>${f(relAngle(j, th, P), 1)}°</td><td>${f(j.rot, 1)}°</td><td>${f(j.slide, 2)} mm</td><td>${f(now[j.name]?.F ?? 0, 2)}</td><td>${f(j.Fmax, 1)} (${f(j.thF, 1)}°)</td><td class="${cls(sfb)}">${f(Math.min(99, sfb), 1)}</td></tr>`; }).join('') +
    `</tbody></table>`;
}

// ── เฟืองซิงก์ขบกัน: ภาพขยาย ──
function gearOutline(cx, cy, angles, g, hubR) {
  const pa = 2 * Math.PI / g.z, a = angles.map(x => x * Math.PI / 180).sort((u, v) => u - v), pts = [], P2 = (r, t) => [cx + r * Math.cos(t), cy + r * Math.sin(t)];
  const a0 = a[0] - pa / 2, aN = a.at(-1) + pa / 2;
  pts.push(P2(hubR, a0), P2(g.rf, a0));
  for (const c of a) pts.push(P2(g.rf, c - .31 * pa), P2(g.r, c - .25 * pa), P2(g.ra, c - .12 * pa), P2(g.ra, c + .12 * pa), P2(g.r, c + .25 * pa), P2(g.rf, c + .31 * pa));
  pts.push(P2(g.rf, aN), P2(hubR, aN));
  const rest = a0 + 2 * Math.PI - aN; for (let i = 1; i < 24; i++) pts.push(P2(hubR, aN + rest * i / 24));
  return pts;
}
function gearView() {
  const svg = $('lf-gear-view'); if (!svg || !P) return; svg.replaceChildren();
  const g = gearGeom(P), q = pose(th, P), ph = q.ph, top = gearWhich === 'top', yc = top ? q.yTop : P.yBot;
  const s = Math.min(11, 230 / (P.x0 + g.ra)), X = x => 260 + x * s, Y = y => 200 - (y - yc) * s, pt = ([x, y]) => `${X(x).toFixed(1)},${Y(y).toFixed(1)}`;
  const [kR, kL] = top ? ['TR', 'TL'] : ['BR', 'BL'], dirR = top ? -ph : ph, dirL = top ? 180 + ph : 180 - ph;
  // แขนเฟือง (ไปทางหมุดปลาย X)
  for (const [cx, d] of [[P.x0, dirR], [-P.x0, dirL]]) { const t = d * Math.PI / 180; el('line', { x1: X(cx), y1: Y(yc), x2: X(cx + 40 * Math.cos(t)), y2: Y(yc + 40 * Math.sin(t)), class: 'lf-g-arm', 'stroke-width': P.w * s }, svg); }
  el('polygon', { points: gearOutline(P.x0, yc, gearTeethAngles(kR, ph, P), g, P.gearHubR).map(pt).join(' '), class: 'lf-g-body' }, svg);
  el('polygon', { points: gearOutline(-P.x0, yc, gearTeethAngles(kL, ph, P), g, P.gearHubR).map(pt).join(' '), class: 'lf-g-body l' }, svg);
  for (const cx of [P.x0, -P.x0]) {
    el('circle', { cx: X(cx), cy: Y(yc), r: g.r * s, class: 'lf-g-pitch' }, svg); el('circle', { cx: X(cx), cy: Y(yc), r: g.rb * s, class: 'lf-g-base' }, svg);
    el('circle', { cx: X(cx), cy: Y(yc), r: P.dScrew / 2 * s, class: 'lf-g-axle' }, svg);
  }
  // แรงสัมผัสตามแนวแรงกด
  const Ft = top ? (ST?.FtTop ?? 0) : (ST?.FtBot ?? 0), ta = Math.tan(P.alpha * Math.PI / 180), sg = Ft >= 0 ? 1 : -1;
  const ux = ta / Math.hypot(ta, 1), uy = sg / Math.hypot(ta, 1);
  el('line', { x1: X(-14 * ux), y1: Y(yc - 14 * uy), x2: X(14 * ux), y2: Y(yc + 14 * uy), class: 'lf-g-loa' }, svg);
  const fMax = Math.max(1e-6, ...gearCurve.map(k => Math.max(Math.abs(k.b), Math.abs(k.t)))), Fn = Math.abs(Ft) / Math.cos(P.alpha * Math.PI / 180), len = 95 * Math.abs(Ft) / fMax;
  if (len > 3) for (const sd of [1, -1]) {
    const x2 = X(0) + sd * ux * len, y2 = Y(yc) - sd * uy * len, hx = -sd * ux, hy = sd * uy;
    el('line', { x1: X(0), y1: Y(yc), x2, y2, class: 'lf-g-ft' }, svg);
    el('polygon', { points: `${x2},${y2} ${x2 + 9 * hx - 5 * hy},${y2 + 9 * hy + 5 * hx} ${x2 + 9 * hx + 5 * hy},${y2 + 9 * hy - 5 * hx}`, class: 'lf-g-ft-h' }, svg);
  }
  el('circle', { cx: X(0), cy: Y(yc), r: 3.5, class: 'lf-g-mesh' }, svg);
  // มิติศูนย์ห่าง + ข้อความ
  const yd = Y(yc) + (g.ra + 3) * s;
  el('line', { x1: X(-P.x0), x2: X(P.x0), y1: yd, y2: yd, class: 'lf-dim' }, svg);
  el('text', { x: X(0), y: yd + 16, 'text-anchor': 'middle', class: 'lf-g-t' }, svg, `ศูนย์ห่าง ${f(g.cd, 2)} mm (m·z = ${f(g.cdNom, 2)})`);
  el('text', { x: 14, y: 22, class: 'lf-g-t big' }, svg, `${top ? 'คู่บน (แท่น)' : 'คู่ล่าง (ฐาน)'} · m ${g.m} · z ${g.z} · b ${P.gearB} mm × ${P.gearPairs} คู่`);
  el('text', { x: 14, y: 42, class: 'lf-g-t' }, svg, `θ ${f(th, 1)}° · φ ${f(ph, 1)}° · หมุนจากพับ ${f(ph - g.phMin, 1)}° = ${f((ph - g.phMin) / g.pa, 2)} ซี่`);
  el('text', { x: 14, y: 62, class: 'lf-g-t' }, svg, `Ft ${f(Ft, 2)} N · Fn ${f(Fn, 2)} N (รวม ${P.gearPairs} คู่) · วงกลางขาว = แกน M3 · สเกลจริง`);
  el('text', { x: X(P.x0), y: Y(yc) + 4 - 24, 'text-anchor': 'middle', class: 'lf-g-t' }, svg, 'ขวา');
  el('text', { x: X(-P.x0), y: Y(yc) + 4 - 24, 'text-anchor': 'middle', class: 'lf-g-t' }, svg, 'ซ้าย');
}
function gearChart() {
  const c = $('lf-gear-chart'); if (!c || !gearCurve.length) return; c.replaceChildren();
  const W = 520, H = 200, Lm = 46, Rm = 12, Tm = 12, Bm = 30, tMin = thetaMin(P);
  const vMax = Math.max(0.5, ...gearCurve.map(k => Math.max(Math.abs(k.b), Math.abs(k.t)))) * 1.1;
  const X = t => Lm + (t - tMin) / (P.thMax - tMin) * (W - Lm - Rm), Y = v => H - Bm - v / vMax * (H - Tm - Bm);
  for (let i = 0; i <= 4; i++) { const v = vMax * i / 4; el('line', { x1: Lm, x2: W - Rm, y1: Y(v), y2: Y(v), class: 'chart-grid' }, c); el('text', { x: Lm - 6, y: Y(v) + 4, 'text-anchor': 'end', class: 'chart-text' }, c, f(v, 1)); }
  for (let t = Math.ceil(tMin / 10) * 10; t <= P.thMax; t += 10) el('text', { x: X(t), y: H - Bm + 15, 'text-anchor': 'middle', class: 'chart-text' }, c, `${t}°`);
  el('text', { x: Lm + 6, y: Tm + 10, class: 'chart-text' }, c, '|Ft| N');
  el('polyline', { points: gearCurve.map(k => `${X(k.th)},${Y(Math.abs(k.b))}`).join(' '), fill: 'none', stroke: '#ffb454', 'stroke-width': 2.4 }, c);
  el('polyline', { points: gearCurve.map(k => `${X(k.th)},${Y(Math.abs(k.t))}`).join(' '), fill: 'none', stroke: '#30d5e8', 'stroke-width': 2 }, c);
  el('text', { x: W - Rm - 4, y: Tm + 10, 'text-anchor': 'end', class: 'chart-text', fill: '#ffb454' }, c, 'คู่ล่าง');
  el('text', { x: W - Rm - 4, y: Tm + 26, 'text-anchor': 'end', class: 'chart-text', fill: '#30d5e8' }, c, 'คู่บน');
  el('line', { x1: X(th), x2: X(th), y1: Tm, y2: H - Bm, stroke: '#eaf6fa', opacity: .6 }, c);
  el('text', { x: (Lm + W - Rm) / 2, y: H - 4, 'text-anchor': 'middle', class: 'chart-text' }, c, `มุมก้าน θ · a ${f(P.ax, 1)} m/s² · e ${f(P.ex, 1)} mm`);
}
function gearTables() {
  if (!P) return;
  const g = gearGeom(P), kv = rows => `<div class="lf-kv">${rows.map(r => r.h ? `<h4>${r.h}</h4>` : `<span>${r[0]}</span><b class="${r[3] ?? ''}">${r[1]}</b><i>${r[2]}</i>`).join('')}</div>`;
  const cdOk = Math.abs(g.cd - g.cdNom) < 0.05;
  $('lf-gear-spec').innerHTML = kv([{ h: 'รูปทรงเฟือง' },
    ['โมดูล m', `${g.m} mm`, 'CAD'], ['จำนวนฟัน z (เทียบเต็มวง)', `${g.z} · ฟันจริง ${P.gearTeeth} ซี่`, 'CAD'],
    ['วงพิตช์ d = m·z', `${f(g.d, 2)} mm`, 'คำนวณ'], ['รัศมีปลายฟัน r + m', `${f(g.ra, 2)} (CAD ${P.gearRaCad})`, 'คำนวณ/CAD'],
    ['รัศมีโคน r − 1.25m', `${f(g.rf, 2)} (CAD ${P.gearRfCad})`, 'คำนวณ/CAD'], ['รัศมีวงฐาน r·cos α', `${f(g.rb, 2)} mm`, 'คำนวณ'],
    ['ระยะพิตช์ π·m', `${f(g.pitch, 2)} mm (${f(g.pa, 1)}°)`, 'คำนวณ'], ['หน้ากว้าง b × คู่ต่อปลาย', `${P.gearB} mm × ${P.gearPairs}`, 'CAD'],
    ['ศูนย์ห่าง vs m·z', `${f(g.cd, 2)} vs ${f(g.cdNom, 2)}`, cdOk ? 'ตรงกัน ✓' : `α ทำงาน ${f(g.aw, 1)}°`, cdOk ? 'ok' : 'warn'],
    ['มุมกด α', `${P.alpha}°`, 'สมมติ'], ['อัตราสัมผัส ε', f(g.eps, 2), 'คำนวณ', g.eps < 1.2 ? 'bad' : g.eps < 1.4 ? 'warn' : 'ok'],
    ['z ขั้นต่ำไม่ undercut 2/sin²α', f(g.zMin, 1), g.z < g.zMin ? 'z น้อยกว่า → โคนฟันบางลงเล็กน้อย' : '✓', g.z < g.zMin ? 'warn' : 'ok'],
    ['อัตราทด · ทิศ', '1 : 1 · หมุนสวนกัน', 'บังคับสมมาตร'],
    { h: 'การใช้งานตลอดช่วงยก' },
    ['φ พับ → ยืด', `${f(g.phMin, 1)}° → ${f(g.phMax, 1)}°`, 'คำนวณ'], ['หมุน Δφ', `${f(g.dPh, 1)}° = ${f(g.teethPassed, 2)} ซี่`, 'คำนวณ'],
    ['ระยะบนวงพิตช์ r·Δφ', `${f(g.arc, 1)} mm`, 'คำนวณ'], ['ซี่ที่ขบ (ยืด → พับ)', `${f(g.kExt, 1)} → ${f(g.kFold, 1)} จาก 0–${P.gearTeeth - 1}`, 'เฟส CAD'],
    ['เหลือก่อนหลุดขบ ฝั่งยืด / พับ', `${f(g.marginExt, 0)}° / ${f(g.marginFold, 0)}°`, 'φ', g.marginExt < 10 ? 'bad' : g.marginExt < 20 ? 'warn' : 'ok']]);
  const sel = gearWhich === 'top' ? 't' : 'b', Ft = ST ? (sel === 't' ? ST.FtTop : ST.FtBot) : 0, ck = gearCheck(Ft, P);
  const worst = gearCurve.reduce((a, k) => Math.abs(k[sel]) > Math.abs(a[sel]) ? k : a, gearCurve[0] ?? { th, b: 0, t: 0 }), cw = gearCheck(worst[sel], P);
  const sfc = x => x < 2 ? 'bad' : x < 4 ? 'warn' : 'ok';
  $('lf-gear-load').innerHTML = kv([{ h: `แรงที่ฟัน ${gearWhich === 'top' ? 'คู่บน' : 'คู่ล่าง'} — ตอนนี้ (θ ${f(th, 1)}°)` },
    ['Ft รวม (ล่าง / บน)', `${f(ST?.FtBot ?? 0, 2)} / ${f(ST?.FtTop ?? 0, 2)} N`, 'สถิตยศาสตร์'],
    ['ต่อคู่ F = |Ft|·k/คู่', `${f(ck.F, 2)} N`, P.gearShare > 1 ? 'คู่เดียวรับหมด' : 'แบ่งเท่ากัน'],
    ['แรงแยก Fr = F·tan α', `${f(ck.Fr, 2)} N`, 'เข้าแกนเฟือง'], ['แรงบิดที่แกนเฟือง Ft·r', `${f(ck.T, 0)} N·mm`, 'รวมทุกคู่'],
    ['ดัดโคนฟัน Lewis σ = F/(b·m·Y)', `${f(ck.sL, 3)} MPa`, `Y ${f(g.Y, 3)}`], ['SF ดัดฟัน (σ ยอมให้ ' + P.sigmaAllow + ')', f(Math.min(999, ck.sfL), 0), 'PETG', sfc(ck.sfL)],
    ['หน้าสัมผัส Hertz σH', `${f(ck.sH, 2)} MPa`, 'ไม่มีค่ายอมให้ที่ยืนยัน'],
    { h: `กรณีแย่สุดตลอดช่วง (θ ${f(worst.th, 1)}°)` },
    ['|Ft| สูงสุด · ต่อคู่', `${f(Math.abs(worst[sel]), 2)} · ${f(cw.F, 2)} N`, 'คำนวณ'], ['σ Lewis · SF', `${f(cw.sL, 3)} MPa · ${f(Math.min(999, cw.sfL), 0)}`, 'คำนวณ', sfc(cw.sfL)],
    ['backlash ' + P.backlash + ' mm → ปลายเอียง', `±${f(tiltBudget(th, P).gear, 1)} mm`, 'สมมติ — ยังไม่วัด', tiltBudget(th, P).gear > 3 ? 'warn' : 'ok']]);
}

let last = performance.now();
function tick(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now;
  if (playing && P && !$('tab-lift').hidden) {
    const tMin = thetaMin(P); th += dir * dt * 12;
    if (th <= tMin) { th = tMin; dir = 1; } if (th >= P.thMax) { th = P.thMax; dir = -1; }
    $('lf-th').value = th; try { ST = statics(th, items, P, LOAD); } catch { ST = null; } drawView(); drawChart(); readouts(); jointTable();
  }
  requestAnimationFrame(tick);
}
$('lf-th').addEventListener('input', () => { th = Number($('lf-th').value); frame(); });
$('lf-deg').addEventListener('input', () => { th = Math.min(P.thMax, Math.max(thetaMin(P), thetaFromDeg(Number($('lf-deg').value), P))); frame(); });
$('lf-play').addEventListener('click', () => { playing = !playing; $('lf-play').textContent = playing ? '⏸ หยุด' : '▶ ยก–พับ'; $('lf-play').setAttribute('aria-pressed', String(playing)); if (!playing) frame(); });
$('lf-tilt').addEventListener('click', () => { tilt = !tilt; $('lf-tilt').setAttribute('aria-pressed', String(tilt)); drawView(); });
$('lf-forces').addEventListener('click', () => { showF = !showF; $('lf-forces').setAttribute('aria-pressed', String(showF)); drawView(); });
for (const id of [...Object.values(IN), 'lf-eta', 'lf-inv', 'lf-th0', 'lf-share']) $(id).addEventListener('input', recompute);
for (const [id, w] of [['lf-gear-bot', 'bot'], ['lf-gear-top', 'top']]) $(id).addEventListener('click', () => { gearWhich = w; $('lf-gear-bot').setAttribute('aria-pressed', String(w === 'bot')); $('lf-gear-top').setAttribute('aria-pressed', String(w === 'top')); gearView(); gearTables(); });
$('lf-reset').addEventListener('click', () => {
  const d = { ...LIFT_DEFAULTS, thMax: +TH0.toFixed(2) };
  for (const [k, id] of Object.entries(IN)) $(id).value = d[k];
  $('lf-eta').value = '1'; $('lf-share').value = '1'; th = TH0; recompute();
});
window.addEventListener('mrc-tab', e => { if (e.detail === 'lift') recompute(); });
window.addEventListener('load', () => { if (P) steps(); });
fetch('./assets/arm-parts.json').then(r => r.ok ? r.json() : Promise.reject(r.status)).then(j => { items = buildMassModel(j); recompute(); })
  .catch(e => { $('lf-validation').textContent = `โหลดข้อมูลชิ้น CAD ไม่ได้ (${e}) — เปิดผ่าน http server`; });
requestAnimationFrame(tick);
