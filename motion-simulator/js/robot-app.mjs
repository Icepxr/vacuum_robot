import { LIFT_DEFAULTS, TH0, thetaMin, pose, buildMassModel, thetaFromDeg, degFromTheta } from './lift.mjs?v=20261003k';
import { ROBOT_DEFAULTS, EXTRA_ITEMS, G, robotCog, stability, supportPoints, contactLoads, tipCheck, transformArm } from './robot.mjs?v=20261005avc';

const $ = (id) => document.getElementById(id);
const NS = 'http://www.w3.org/2000/svg';
const f = (v, d = 1) => Number(v).toFixed(d);
function el(tag, a = {}, parent, text) { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(a)) e.setAttribute(k, v); if (text != null) e.textContent = text; if (parent) parent.appendChild(e); return e; }
function tex(src) { if (!window.katex) return `<code class="tex-fallback">${src.replace(/</g, '&lt;')}</code>`; try { return window.katex.renderToString(src, { displayMode: true, throwOnError: false, strict: 'ignore' }); } catch { return `<code class="tex-fallback">${src}</code>`; } }
const T = s => `\\text{${s}}`;

let cad = null, armItems = null, secs = null, P = null, extra = {}, th = TH0, playing = false, dir = -1;
const LP = { ...LIFT_DEFAULTS };

function buildExtra() {
  $('rb-extra').innerHTML = `<div class="pw-row head"><span>งบมวล v2 (แก้ได้)</span><span>g</span><span></span></div>` +
    EXTRA_ITEMS.map(([k, name, m, pos, src]) => `<div class="pw-row"><span>${name}<small>${src}</small></span><input type="number" min="0" step="5" value="${m}" data-rbm="${k}"><span></span></div>`).join('') +
    `<div class="pw-row"><span>ตำแหน่งแบต x · y · z<small>ยังไม่รู้ — แก้ได้</small></span><input type="number" step="5" value="145" data-rbp="0"><input type="number" step="5" value="73" data-rbp="1"></div>
     <div class="pw-row"><span></span><input type="number" step="5" value="60" data-rbp="2"><span>mm</span></div>`;
  $('rb-extra').addEventListener('input', recompute);
}
function readP() {
  const p = { ...ROBOT_DEFAULTS, casterMode: $('rb-cmode').value,
    caster: [+$('rb-cx').value, +$('rb-cy').value], mu: +$('rb-mu').value, guardSF: +$('rb-sf').value };
  if (!(p.mu > 0) || !(p.guardSF >= 1)) throw new Error('ตรวจ μ และ SF');
  extra = {};
  document.querySelectorAll('[data-rbm]').forEach(i => { extra[i.dataset.rbm] = { m: Math.max(0, +i.value) }; });
  const bp = [...document.querySelectorAll('[data-rbp]')].map(i => +i.value); extra.bat = { ...(extra.bat || {}), r: bp };
  return p;
}
function dirVec() { return $('rb-dir').value.split(',').map(Number); }

// ── ภาพสามมุม ──
function drawView(C, st, chk) {
  const svg = $('rb-view'); svg.replaceChildren();
  const q = pose(th, LP), d = dirVec(), slope = +$('rb-slope').value;
  // ช่องวาด
  const pane = (x0, w, xr, yr) => { const s = Math.min(w / (xr[1] - xr[0]), 520 / (yr[1] - yr[0])); const ox = x0 + (w - s * (xr[1] - xr[0])) / 2;
    return { X: x => ox + (x - xr[0]) * s, Y: y => 540 - (y - yr[0]) * s, s }; };
  const SV = pane(10, 430, [-70, 290], [0, 520]), FV = pane(450, 270, [-150, 170], [0, 520]), TV = pane(730, 360, [-70, 290], [-145, 170]);
  const title = (x, t) => el('text', { x, y: 18, class: 'chart-text' }, svg, t);
  title(20, 'ข้าง (x–z)'); title(460, 'หน้า (y–z)'); title(740, 'บน (x–y)');
  const poly = (V, pts, cls, g) => el('polyline', { points: pts.map(([a, b]) => `${V.X(a).toFixed(1)},${V.Y(b).toFixed(1)}`).join(' '), class: cls, fill: 'none' }, g);
  // ด้านข้าง (หมุนตามพื้นเอียงถ้าทิศ ±x)
  const pivotS = d[0] > 0 ? [P.caster[0], P.zGround] : [P.wheelL[0] - 45, P.zGround];
  const angS = d[0] !== 0 ? slope * Math.sign(d[0]) : 0;
  const gS = el('g', { transform: `rotate(${angS} ${SV.X(pivotS[0])} ${SV.Y(pivotS[1])})` }, svg);
  for (const pl of Object.values(secs.side).flat()) poly(SV, pl, 'rb-body', gS);
  // แขน: จุดหมุดในพิกัดแขน → หุ่น
  const armXZ = (x, y) => { const r = transformArm([x, y, -19.35]); return [r[0], r[2]]; };
  const h = LP.L * Math.sin(th * Math.PI / 180), lines = [];
  lines.push([[LP.x0, LP.yBot], [q.xPin, q.yBp]], [[-LP.x0, LP.yBot], [-q.xPin, q.yBp]], [[LP.x0, q.yTop], [q.xPin, q.yTp]], [[-LP.x0, q.yTop], [-q.xPin, q.yTp]]);
  for (let k = 0; k < LP.n; k++) { const y0 = q.yBp + k * h; lines.push([[-q.xPin, y0], [q.xPin, y0 + h]], [[q.xPin, y0], [-q.xPin, y0 + h]]); }
  for (const [a, b] of lines) poly(SV, [armXZ(...a), armXZ(...b)], 'rb-arm', gS);
  const camC = [[-55, q.yTop + 22], [55, q.yTop + 22], [55, q.total], [-55, q.total], [-55, q.yTop + 22]].map(([x, y]) => armXZ(x, y));
  poly(SV, camC, 'rb-cam', gS);
  // พื้น + CoG
  el('line', { x1: SV.X(-70), x2: SV.X(290), y1: SV.Y(P.zGround), y2: SV.Y(P.zGround), class: 'floor-line' }, svg);
  const cog = (V, x, y, g) => { const gg = el('g', { class: 'lf-cog' }, g); el('circle', { cx: V.X(x), cy: V.Y(y), r: 7 }, gg); el('line', { x1: V.X(x) - 10, x2: V.X(x) + 10, y1: V.Y(y), y2: V.Y(y) }, gg); el('line', { x1: V.X(x), x2: V.X(x), y1: V.Y(y) - 10, y2: V.Y(y) + 10 }, gg); };
  cog(SV, C.r[0], C.r[2], gS);
  el('text', { x: SV.X(C.r[0]) + 10, y: SV.Y(C.r[2]) - 8, class: 'lf-cog-t' }, gS, `h ${f(st.h, 0)}`);
  // ด้านหน้า
  const pivotF = d[1] > 0 ? [P.wheelR[1] + 19, P.zGround] : [P.wheelL[1] - 19, P.zGround];
  const angF = d[1] !== 0 ? -slope * Math.sign(d[1]) : 0;
  const gF = el('g', { transform: `rotate(${angF} ${FV.X(pivotF[0])} ${FV.Y(pivotF[1])})` }, svg);
  for (const pl of Object.values(secs.front).flat()) poly(FV, pl, 'rb-body', gF);
  const armYZ = (x, y, z) => { const r = transformArm([x, y, z]); return [r[1], r[2]]; };
  for (const z of [23.15, -61.85]) poly(FV, [armYZ(0, LP.yBot, z), armYZ(0, q.yTop, z)], 'rb-arm', gF);
  poly(FV, [[-80, q.yTop + 22], [57, q.yTop + 22], [57, q.total], [-80, q.total], [-80, q.yTop + 22]].map(([z, y]) => armYZ(0, y, z)), 'rb-cam', gF);
  el('line', { x1: FV.X(-150), x2: FV.X(170), y1: FV.Y(P.zGround), y2: FV.Y(P.zGround), class: 'floor-line' }, svg);
  cog(FV, C.r[1], C.r[2], gF);
  // ด้านบน
  for (const pl of Object.values(secs.top).flat()) poly(TV, pl, 'rb-body light', svg);
  poly(TV, [...st.poly, st.poly[0]], 'rb-support', svg);
  for (const pt of supportPoints(P)) el('circle', { cx: TV.X(pt[0]), cy: TV.Y(pt[1]), r: 5, class: 'rb-contact' }, svg);
  for (const e of st.edges) {
    const mx = (e.a[0] + e.b[0]) / 2, my = (e.a[1] + e.b[1]) / 2;
    el('text', { x: TV.X(mx + e.n[0] * 14), y: TV.Y(my + e.n[1] * 14) + 4, 'text-anchor': 'middle', class: e === st.crit ? 'rb-edge-t crit' : 'rb-edge-t' }, svg, `${f(e.aTip, 1)}`);
  }
  cog(TV, C.r[0], C.r[1], svg);
  const sx = C.r[0] + chk.proj[0], sy = C.r[1] + chk.proj[1];
  if (chk.shift > 0.5) { el('line', { x1: TV.X(C.r[0]), y1: TV.Y(C.r[1]), x2: TV.X(sx), y2: TV.Y(sy), class: 'rb-shift' }, svg); el('circle', { cx: TV.X(sx), cy: TV.Y(sy), r: 5, class: chk.tips ? 'rb-shifted bad' : 'rb-shifted' }, svg); }
  el('text', { x: 745, y: 548, class: 'chart-text' }, svg, 'ตัวเลขที่ขอบ = ความเร่งที่ทำให้พลิกข้ามขอบนั้น (m/s²)');
}

// ── กราฟ ──
function drawChart() {
  const c = $('rb-chart'); c.replaceChildren();
  const W = 640, H = 360, Lm = 46, Rm = 50, Tm = 14, Bm = 40, dMax = degFromTheta(TH0, LP), N = 40, rows = [];
  for (let i = 0; i <= N; i++) { const d = dMax * i / N, t = thetaFromDeg(d, LP), C = robotCog(t, cad, armItems, LP, P, extra), st = stability(C.r, P);
    const Ld = contactLoads(C.M, C.r, supportPoints(P)); rows.push({ d, h: st.h, a: st.crit.aTip, tr: P.mu * (Ld[0] + Ld[1]) / (C.M / 1000) }); }
  const aMax = Math.max(1, ...rows.map(r => Math.max(r.a, r.tr))) * 1.1, hMax = Math.max(...rows.map(r => r.h)) * 1.2;
  const X = d => Lm + d / dMax * (W - Lm - Rm), Y = v => H - Bm - Math.max(0, v) / aMax * (H - Tm - Bm), YH = v => H - Bm - v / hMax * (H - Tm - Bm);
  for (let i = 0; i <= 5; i++) { el('line', { x1: Lm, x2: W - Rm, y1: Y(aMax * i / 5), y2: Y(aMax * i / 5), class: 'chart-grid' }, c); el('text', { x: Lm - 6, y: Y(aMax * i / 5) + 4, 'text-anchor': 'end', class: 'chart-text' }, c, f(aMax * i / 5, 1)); el('text', { x: W - Rm + 6, y: Y(aMax * i / 5) + 4, class: 'chart-text', fill: '#78e0aa' }, c, f(hMax * i / 5, 0)); }
  for (let d = 0; d <= dMax; d += 20) el('text', { x: X(d), y: H - Bm + 16, 'text-anchor': 'middle', class: 'chart-text' }, c, `${d}°`);
  el('text', { x: (Lm + W - Rm) / 2, y: H - 6, 'text-anchor': 'middle', class: 'chart-text' }, c, 'องศาเซอร์โวเสา (หน้าขับ)');
  const line = (fn, col, w, dash) => el('polyline', { points: rows.map(r => `${X(r.d)},${fn(r)}`).join(' '), fill: 'none', stroke: col, 'stroke-width': w, ...(dash ? { 'stroke-dasharray': dash } : {}) }, c);
  line(r => YH(r.h), '#78e0aa', 1.8); line(r => Y(r.tr), '#9aa9b1', 1.6, '5 5'); line(r => Y(r.a / P.guardSF), '#ffb454', 1.8, '6 4'); line(r => Y(r.a), '#30d5e8', 2.6);
  const dn = degFromTheta(th, LP); el('line', { x1: X(dn), x2: X(dn), y1: Tm, y2: H - Bm, stroke: '#eaf6fa', opacity: .6 }, c);
  el('text', { x: 10, y: 12, class: 'chart-text' }, c, 'm/s²'); el('text', { x: W - 44, y: 12, class: 'chart-text', fill: '#78e0aa' }, c, 'h mm');
}

function render() {
  if (!cad || !armItems || !secs) return;
  try { P = readP(); $('rb-validation').textContent = ''; } catch (e) { $('rb-validation').textContent = `ตรวจค่าอินพุต: ${e.message}`; return; }
  const C = robotCog(th, cad, armItems, LP, P, extra), st = stability(C.r, P), d = dirVec(), slope = +$('rb-slope').value, acc = +$('rb-acc').value;
  const chk = tipCheck(st, d, slope, acc), pts = supportPoints(P), Ld = contactLoads(C.M, C.r, pts), W = C.M * G / 1000;
  const aTr = P.mu * (Ld[0] + Ld[1]) / (C.M / 1000), guard = st.crit.aTip / P.guardSF, deg = degFromTheta(th, LP);
  $('rb-deg').value = deg; $('rb-deg-out').value = `${f(deg, 1)}° (θ ${f(th, 1)}°)`;
  $('rb-slope-out').value = `${f(slope, 1)}°`; $('rb-acc-out').value = `${f(acc, 1)} m/s²`;
  const stt = !st.inside ? ['bad', 'CoG อยู่นอกฐาน — ล้มเอง'] : chk.tips ? ['bad', `พลิก! เกินขอบ ${f(-chk.margin, 1)} mm`] : [chk.margin < 15 ? 'warn' : 'ok', `ไม่พลิก · เหลือระยะ ${f(chk.margin === Infinity ? st.crit.d : chk.margin, 1)} mm`];
  $('rb-status').className = 'rb-status ' + stt[0]; $('rb-status').textContent = stt[1];
  const card = (k, v, u) => `<article class="metric"><span>${k}</span><strong>${v}</strong><small>${u}</small></article>`;
  $('rb-metrics').innerHTML = card('มวลรวม', f(C.M, 0), 'g') + card('CoG x · y', `${f(C.r[0], 1)} · ${f(C.r[1], 1)}`, 'mm') + card('CoG สูงจากพื้น h', f(st.h, 1), 'mm') +
    card('a พลิกต่ำสุด', f(st.crit.aTip, 2), 'm/s²') + card('มุมพลิกต่ำสุด', f(st.crit.tipDeg, 1), '°') + card(`guard (÷${P.guardSF})`, f(guard, 2), 'm/s²') +
    card(`a ยึดเกาะ μ ${P.mu}`, f(aTr, 2), 'm/s²') + card('ล้อขับรับน้ำหนัก', f((Ld[0] + Ld[1]) / W * 100, 0), '%');
  drawView(C, st, chk); drawChart();
  const names = ['ล้อซ้าย', 'ล้อขวา', 'caster', 'caster 2'], mx = Math.max(...Ld.map(Math.abs), 1e-6);
  $('rb-loads').innerHTML = Ld.map((n, i) => `<div class="row"><span>${names[i]}</span><span class="bar"><i style="width:${(Math.max(0, n) / mx * 100).toFixed(1)}%"></i></span><b>${f(n, 2)} N</b></div>`).join('') +
    `<p class="geometry-note">${pts.length === 4 ? '4 จุด = indeterminate → minimum-norm (พื้น/โครงแข็ง) [ประมาณการ]' : '3 จุด = แก้ตรงจาก ΣFz ΣMx ΣMy'} · รวม ${f(Ld.reduce((a, b) => a + b, 0), 2)} N = Mg ${f(W, 2)} N</p>`;
  $('rb-edges').innerHTML = `<table class="pw-matrix lf-tbl"><thead><tr><th>ขอบ (จาก → ถึง)</th><th>d mm</th><th>มุมพลิก</th><th>a พลิก m/s²</th></tr></thead><tbody>` +
    st.edges.map(e => `<tr><td>(${f(e.a[0], 0)}, ${f(e.a[1], 0)}) → (${f(e.b[0], 0)}, ${f(e.b[1], 0)})${e === st.crit ? ' ⚠' : ''}</td><td>${f(e.d, 1)}</td><td class="${e.tipDeg < 10 ? 'bad' : e.tipDeg < 25 ? 'warn' : 'ok'}">${f(e.tipDeg, 1)}°</td><td class="${e.aTip < 2 ? 'bad' : e.aTip < 4 ? 'warn' : 'ok'}">${f(e.aTip, 2)}</td></tr>`).join('') + '</tbody></table>';
  const all = [...C.list, { name: 'แขน (รวมทุกชิ้น)', m: C.mArm, r: C.arm.reduce((a, b) => a.map((v, i) => v + b.m * b.r[i]), [0, 0, 0]).map(v => v / C.mArm), src: 'ไฟล์ 24' }];
  $('rb-table').innerHTML = `<table class="pw-matrix"><thead><tr><th>ชิ้น</th><th>g</th><th>x</th><th>y</th><th>z</th><th>m·z (kg·mm)</th></tr></thead><tbody>` +
    all.sort((a, b) => b.m - a.m).map(it => `<tr><td title="${it.src}">${it.name}</td><td>${f(it.m, 0)}</td><td>${f(it.r[0], 0)}</td><td>${f(it.r[1], 0)}</td><td>${f(it.r[2], 0)}</td><td>${f(it.m * it.r[2] / 1000, 1)}</td></tr>`).join('') +
    `<tr class="sum"><td>รวม</td><td>${f(C.M, 0)}</td><td>${f(C.r[0], 1)}</td><td>${f(C.r[1], 1)}</td><td>${f(C.r[2], 1)}</td><td>${f(C.M * C.r[2] / 1000, 1)}</td></tr></tbody></table>`;
  steps(C, st, chk, Ld, aTr); conclusions(C, st, Ld, aTr);
}
function steps(C, st, chk, Ld, aTr) {
  const e = st.crit, slope = +$('rb-slope').value, acc = +$('rb-acc').value, W = C.M * G / 1000, d = dirVec();
  const list = [
    ['CoG ทั้งคัน', 'งบมวล v2: slicer + สเปก', [{ tex: String.raw`\vec r_\text{CoG} = \frac{\sum m_i\vec r_i}{\sum m_i} = \frac{(${f(C.M * C.r[0] / 1000, 1)},\ ${f(C.M * C.r[1] / 1000, 1)},\ ${f(C.M * C.r[2] / 1000, 1)})\ \text{kg}\cdot\text{mm}}{${f(C.M / 1000, 3)}\ \text{kg}} = (${f(C.r[0], 1)},\ ${f(C.r[1], 1)},\ ${f(C.r[2], 1)})\ \text{mm}` },
      { tex: String.raw`h = z_\text{CoG} - z_\text{พื้น} = ${f(C.r[2], 1)} - ${P.zGround} = ${f(st.h, 1)}\ \text{mm}\qquad(\text{แขน } ${f(C.mArm, 0)}\ \text{g ที่มุมเสา } ${f(degFromTheta(th, LP), 1)}^\circ)` }]],
    ['ขอบพลิกที่วิกฤต', 'คำนวณ', [{ tex: String.raw`d = -(\vec r_{xy} - \vec a)\cdot\hat n = ${f(e.d, 1)}\ \text{mm},\qquad \theta_\text{พลิก} = \arctan\frac{d}{h} = \arctan\frac{${f(e.d, 1)}}{${f(st.h, 1)}} = ${f(e.tipDeg, 1)}^\circ` },
      { tex: String.raw`a_\text{พลิก} = g\,\frac{d}{h} = 9.81\times\frac{${f(e.d, 1)}}{${f(st.h, 1)}} = ${f(e.aTip, 2)}\ \text{m/s}^2,\qquad a_\text{guard} = \frac{a_\text{พลิก}}{${P.guardSF}} = ${f(e.aTip / P.guardSF, 2)}\ \text{m/s}^2` }]],
    ['แรงกดที่จุดรองรับ', supportPoints(P).length === 4 ? 'minimum-norm' : 'คำนวณ', [{ tex: String.raw`\sum N_k = Mg = ${f(W, 2)}\ \text{N},\quad \sum N_k x_k = Mg\,x_\text{CoG},\quad \sum N_k y_k = Mg\,y_\text{CoG} \;\Rightarrow\; N = [${Ld.map(v => f(v, 2)).join(',\\ ')}]\ \text{N}` },
      { tex: String.raw`a_\text{ยึดเกาะ} = \frac{\mu (N_L + N_R)}{M} = \frac{${P.mu}\times${f(Ld[0] + Ld[1], 2)}}{${f(C.M / 1000, 3)}} = ${f(aTr, 2)}\ \text{m/s}^2` }]],
    ['พื้นเอียง + ความเร่ง (สถานะปัจจุบัน)', 'คำนวณ', [{ tex: String.raw`\delta = h\left(\tan\theta_s + \frac{a}{g}\right) = ${f(st.h, 1)}\left(\tan ${f(slope, 1)}^\circ + \frac{${f(acc, 1)}}{9.81}\right) = ${f(chk.shift, 1)}\ \text{mm}\ \text{ไปทาง } (${d.join(',')}) \;\Rightarrow\; ${T(chk.tips ? 'พลิก' : 'ไม่พลิก')}` }]],
  ];
  $('rb-steps').innerHTML = list.map(([h, tag, lines]) => `<li><span class="t">${h}</span><span class="tag">[${tag}]</span>${lines.map(l => `<div class="math">${tex(l.tex)}</div>`).join('')}</li>`).join('');
}
function conclusions(C, st, Ld, aTr) {
  const fold = robotCog(thetaMin(LP), cad, armItems, LP, P, extra), ext = robotCog(TH0, cad, armItems, LP, P, extra);
  const sF = stability(fold.r, P), sE = stability(ext.r, P), W = C.M * G / 1000;
  const out = [];
  if (P.casterMode === 'one') out.push(['bad', `caster 1 ตัวที่ (${P.caster.join(', ')}): CoG ห่างขอบวิกฤต ${f(sE.crit.d, 1)} mm → ${sE.crit.d < 5 ? '<b>หุ่นล้มเอง/โยกได้</b>' : 'margin ต่ำ'} · ต้องยืนยันจุดรองรับจริง (C59)`]);
  else out.push(['warn', 'ใช้ caster 2 ตัวสมมาตร [สมมติ] — Assam3 ไม่มี caster ในไฟล์ · ถ้าของจริงต่างจากนี้ผลเปลี่ยนมาก (C59)']);
  out.push([sE.crit.aTip < 3 ? 'bad' : sE.crit.aTip < 5 ? 'warn' : 'ok', `ยกเสาสุด h ${f(sF.h, 0)} → ${f(sE.h, 0)} mm · a พลิกต่ำสุด ${f(sF.crit.aTip, 2)} → ${f(sE.crit.aTip, 2)} m/s² · guard ${f(sE.crit.aTip / P.guardSF, 2)} m/s² ที่ยืดสุด [คำนวณ]`]);
  out.push([aTr < sE.crit.aTip ? 'ok' : 'bad', `ยึดเกาะ μ ${P.mu} จำกัดที่ ${f(aTr, 2)} m/s² ${aTr < sE.crit.aTip ? '< a พลิก → เบรก/เร่งบนพื้นเรียบ ล้อลื่นก่อนพลิก' : '≥ a พลิก → เบรกแรงอาจพลิกได้'} · เสี่ยงจริงคือ<b>ชนของ</b>ขณะเสายืด [คำนวณ]`]);
  out.push([(Ld[0] + Ld[1]) / W < 0.5 ? 'warn' : 'ok', `ล้อขับรับน้ำหนัก ${f((Ld[0] + Ld[1]) / W * 100, 0)} % (CoG x ${f(C.r[0], 0)} ห่างเพลาล้อ x 37 อยู่ ${f(C.r[0] - 37.1, 0)} mm) → แรงขับจำกัดด้วยการยึดเกาะ · ย้ายแบตไปทาง −x ช่วยได้ [คำนวณ]`]);
  out.push(['ok', `พื้นเอียงด้านข้างสูงสุดก่อนพลิก (ยืดสุด): ${f(Math.min(...sE.edges.filter(e => Math.abs(e.n[1]) > 0.7).map(e => e.tipDeg)), 1)}° · ตามยาว ${f(Math.min(...sE.edges.filter(e => Math.abs(e.n[0]) > 0.7).map(e => e.tipDeg)), 1)}° [คำนวณ]`]);
  { // ทางลาดพรม (Crr 0.2): แรงขับที่ต้องใช้ vs ยึดเกาะได้ · CoG เลื่อนเทียบเท่า h·tanθ (ไฟล์ 25 §25.8)
    const pts = supportPoints(P), st0 = stability(ext.r, P), res = [];
    for (const deg of [10, 20]) { const t = deg * Math.PI / 180, need = ext.M * G / 1000 * (Math.sin(t) + 0.2 * Math.cos(t));
      const tr = sg => { const N = contactLoads(ext.M * Math.cos(t), [ext.r[0] - sg * st0.h * Math.tan(t), ext.r[1]], pts); return P.mu * (N[0] + N[1]); };
      res.push(`${deg}°: ต้องการ ${f(need, 1)} N · ยึดได้ ${f(tr(1), 1)} N ขึ้นไปทาง +x / ${f(tr(-1), 1)} N ไปทาง −x`); }
    out.push(['warn', `ทางลาดพรม Crr 0.2 (เสายืด · μ ${P.mu}): ${res.join(' · ')} → ขึ้นลาดได้เฉพาะเมื่อ caster นำ (+x) และไม่เกิน ~10° · ไฟล์ 01 ตั้งเป้า 20° ไม่ผ่านด้วยการยึดเกาะ [คำนวณ]`]); }
  $('rb-conclusions').innerHTML = out.map(([c, s]) => `<li class="${c}">${s}</li>`).join('');
}
function recompute() { render(); }

let last = performance.now();
function tick(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now;
  if (playing && P && !$('tab-robot').hidden) { const t0 = thetaMin(LP); th += dir * dt * 12; if (th <= t0) { th = t0; dir = 1; } if (th >= TH0) { th = TH0; dir = -1; } render(); }
  requestAnimationFrame(tick);
}
$('rb-deg').addEventListener('input', () => { th = Math.min(TH0, Math.max(thetaMin(LP), thetaFromDeg(+$('rb-deg').value, LP))); render(); });
for (const id of ['rb-slope', 'rb-acc', 'rb-dir', 'rb-cmode', 'rb-cx', 'rb-cy', 'rb-mu', 'rb-sf']) $(id).addEventListener('input', render);
$('rb-play').addEventListener('click', () => { playing = !playing; $('rb-play').textContent = playing ? '⏸ หยุด' : '▶ ยก–พับ'; });
$('rb-reset').addEventListener('click', () => {
  $('rb-cmode').value = 'two'; $('rb-cx').value = 167.5; $('rb-cy').value = 102.5; $('rb-mu').value = 0.7; $('rb-sf').value = 2.5;
  $('rb-slope').value = 0; $('rb-acc').value = 0; buildExtra(); th = TH0; render();
});
window.addEventListener('mrc-tab', e => { if (e.detail === 'robot') render(); });
window.addEventListener('load', () => render());
buildExtra();
Promise.all(['./assets/robot-parts.json', './assets/arm-parts.json', './assets/robot-sections.json'].map(u => fetch(u).then(r => r.ok ? r.json() : Promise.reject(`${u} ${r.status}`))))
  .then(([a, b, c]) => { cad = a; armItems = buildMassModel(b); secs = c; render(); })
  .catch(e => { $('rb-validation').textContent = `โหลดข้อมูล CAD ไม่ได้ (${e}) — เปิดผ่าน http server`; });
requestAnimationFrame(tick);
