// Adjacent teaching view. Consume the original simulation's frame; never write its state.
import { pose, cog, servoTorque, KGFCM, thetaMin, degFromTheta, tiltBudget, gearGeom, gearCheck, linkStress } from './lift.mjs?v=20261003k';

const $ = id => document.getElementById(id);
const NS = 'http://www.w3.org/2000/svg', RAD = Math.PI / 180;
const fmt = (v, d = 2) => Number.isFinite(v) ? Number(v).toFixed(d) : '—';
const colors = { geometry: '#2679a3', torque: '#b27615', joints: '#a44c45', gears: '#8060a4', cg: '#16755a' };
let frame = null, topic = 'geometry', jointName = 'C1', gearSide = 'bottom', jointSignature = '';

function svgNode(tag, attrs, parent, text) {
  const node = document.createElementNS(NS, tag);
  for (const [key, value] of Object.entries(attrs || {})) if (value != null) node.setAttribute(key, value);
  if (text != null) node.textContent = text;
  parent.append(node);
  return node;
}
function equation(src) {
  if (window.katex) return window.katex.renderToString(src, { displayMode: true, throwOnError: false, strict: 'ignore' });
  return `<code>${src.replaceAll('&', '&amp;').replaceAll('<', '&lt;')}</code>`;
}

function render() {
  if (!frame) return;
  const { th, p, items, statics: st, load } = frame;
  const q = pose(th, p), C = cog(th, items, p), tb = tiltBudget(th, p);
  const tau = servoTorque(th, items, p), ideal = tau * p.eta;
  const tauTop = tau - servoTorque(th, items, p, 0);
  const dpsi = degFromTheta(th, p), th0 = p.thAtZero ?? thetaMin(p);
  const ph = q.ph * RAD, heightStage = p.L * Math.sin(th * RAD);
  const mid = Math.floor(p.n / 2), yServo = q.yBp + (mid + .5) * heightStage;
  const phiPrime = (p.L / 2) * Math.sin(th * RAD) / (p.A * Math.sin(ph));
  const heightPrime = 2 * p.A * Math.cos(ph) * phiPrime + p.n * p.L * Math.cos(th * RAD);
  const selected = st?.joints.find(j => j.name === jointName) ?? st?.joints[0];
  // The legacy solver appends gear radial load by RSS at base/platform pivots.
  // Expose that estimate honestly; it is not the planar bearing reaction vector.
  const selectedFr = selected?.name.startsWith('หมุดฐาน') ? st.FrBot : selected?.name.startsWith('แท่น') ? st.FrTop : 0;
  const gearPivot = selected?.name.startsWith('หมุดฐาน') || selected?.name.startsWith('แท่น');
  const worstLink = st?.links.reduce((a, b) => a.M > b.M ? a : b);
  const gg = gearGeom(p), Ft = gearSide === 'top' ? st?.FtTop : st?.FtBot;
  const gc = gearCheck(Ft ?? 0, p), gearY = gearSide === 'top' ? q.yTop : p.yBot;
  const mechMass = C.m - p.mTop - items.filter(i => i.grp === 'base').reduce((m, i) => m + i.vol * .001 * p.rho * p.infill, 0);
  $('lift-annotation-angle').textContent = `ตามภาพเดิม · θ ${fmt(th)}°`;
  $('lift-point-picker').hidden = topic !== 'joints';
  $('lift-gear-picker').hidden = topic !== 'gears';
  const names = st?.joints.map(j => j.name) ?? [];
  if (names.join('|') !== jointSignature) {
    jointSignature = names.join('|');
    $('lift-point-select').replaceChildren(...names.map(name => { const o = document.createElement('option'); o.value = o.textContent = name; return o; }));
  }
  if (selected) { jointName = selected.name; $('lift-point-select').value = jointName; }

  const svg = $('lift-annotation-view');
  svg.replaceChildren();
  svgNode('title', { id: 'lift-diagram-title' }, svg, 'ตำแหน่งตัวแปรและสมการบนเสา scissor');
  svgNode('desc', { id: 'lift-diagram-desc' }, svg, `มุมก้าน ${fmt(th)} องศา; ป้ายและเส้นชี้ติดตามตำแหน่งก้าน หมุด เฟือง และ CG ตามหัวข้อที่เลือก`);
  const defs = svgNode('defs', {}, svg);
  const marker = svgNode('marker', { id: 'lift-anno-arrow', viewBox: '0 0 10 10', refX: 8, refY: 5, markerWidth: 5, markerHeight: 5, orient: 'auto-start-reverse' }, defs);
  svgNode('path', { d: 'M 0 0 L 10 5 L 0 10 Z', fill: 'context-stroke' }, marker);
  const yMax = pose(p.thMax, p).total;
  const scale = Math.min(1.13, 475 / Math.max(yMax, 1), 112 / Math.max(p.L / 2, p.A + p.x0, 55));
  const X = x => 360 + x * scale, Y = y => 586 - y * scale;
  const pt = point => [X(point[0]), Y(point[1])];
  const line = (a, b, attrs = {}, parent = svg) => svgNode('line', { x1: a[0], y1: a[1], x2: b[0], y2: b[1], ...attrs }, parent);
  const arrow = (a, b, color, both = false) => line(a, b, { stroke: color, 'stroke-width': 2, 'marker-end': 'url(#lift-anno-arrow)', ...(both ? { 'marker-start': 'url(#lift-anno-arrow)' } : {}) });
  const link = (a, b, accent = false) => line(pt(a), pt(b), { class: accent ? 'la-highlight' : 'la-link', 'stroke-width': Math.max(4, p.w * scale) });
  const base = svgNode('g', { class: 'la-mechanism' }, svg);
  line([245, Y(0)], [475, Y(0)], { class: 'la-ground' }, base);
  svgNode('text', { x: 360, y: Y(0) + 25, class: 'la-small', 'text-anchor': 'middle' }, base, 'y = 0 · ใต้ชุดเสา ไม่ใช่พื้นห้อง');
  svgNode('rect', { x: X(-33), y: Y(p.yBot), width: 66 * scale, height: p.yBot * scale, rx: 4, class: 'la-base' }, base);
  for (const y of [p.yBot, q.yTop]) for (const side of [-1, 1]) {
    svgNode('circle', { cx: X(side * p.x0), cy: Y(y), r: p.x0 * scale, class: 'la-gear' }, base);
    link([side * p.x0, y], [side * q.xPin, y === p.yBot ? q.yBp : q.yTp], topic === 'geometry');
  }
  for (let k = 0; k < p.n; k++) {
    const y0 = q.yBp + k * heightStage, y1 = y0 + heightStage;
    for (const [name, a, b] of [[`a${k}`, [-q.xPin, y0], [q.xPin, y1]], [`b${k}`, [q.xPin, y0], [-q.xPin, y1]]]) {
      link(a, b, topic === 'joints' && worstLink?.name === name);
    }
  }
  svgNode('rect', { x: X(-55), y: Y(q.yTop + 22), width: 110 * scale, height: 10 * scale, rx: 3, class: 'la-platform' }, base);
  svgNode('rect', { x: X(-23), y: Y(q.total), width: 46 * scale, height: (q.total - q.yTop - 22) * scale, rx: 5, class: 'la-camera' }, base);
  svgNode('circle', { cx: X(0), cy: Y(q.total - 30), r: 8 * scale, class: 'la-lens' }, base);
  svgNode('rect', { x: X(-9), y: Y(yServo) - 12, width: 36, height: 24, rx: 4, class: 'la-servo' }, base);
  svgNode('text', { x: X(0) + 8, y: Y(yServo) + 4, class: 'la-servo-label', 'text-anchor': 'middle' }, base, 'ยก');

  // Fixed text slots keep equations legible while their leader endpoints follow the mechanism.
  const cards = [];
  const card = (title, formula, value, anchor, note = '') => cards.push({ title, formula, value, anchor, note });
  let math = [], note = '';
  const jointPoint = selected ? [selected.px, selected.py] : [0, yServo];
  const cgMark = (point, color, text) => {
    const [x, y] = pt(point);
    svgNode('circle', { cx: x, cy: y, r: 8, fill: '#fff', stroke: color, 'stroke-width': 2 }, svg);
    line([x - 12, y], [x + 12, y], { stroke: color, 'stroke-width': 2 });
    line([x, y - 12], [x, y + 12], { stroke: color, 'stroke-width': 2 });
    svgNode('text', { x: x + 15, y: y - 9, class: 'la-small', fill: color }, svg, text);
  };

  if (topic === 'geometry') {
    const a = pt([-q.xPin, q.yBp]), b = pt([q.xPin, q.yBp + heightStage]);
    const dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy);
    const off = [-dy / len * 13, dx / len * 13];
    arrow([a[0] + off[0], a[1] + off[1]], [b[0] + off[0], b[1] + off[1]], colors.geometry, true);
    line(a, [a[0] + 38, a[1]], { class: 'la-dashed' });
    const arcR = 27;
    svgNode('path', { d: `M ${a[0] + arcR} ${a[1]} A ${arcR} ${arcR} 0 0 0 ${a[0] + arcR * Math.cos(th * RAD)} ${a[1] - arcR * Math.sin(th * RAD)}`, class: 'la-angle' }, svg);
    arrow([470, Y(p.yBot)], [470, Y(q.yTop)], colors.geometry, true);
    for (const y of [p.yBot, q.yTop]) line([X(p.x0), Y(y)], [478, Y(y)], { class: 'la-dashed' });
    arrow([X(0), Y(p.yBot) + 30], [X(p.x0), Y(p.yBot) + 30], colors.geometry, true);
    card('θ · มุมก้านกับแนวนอน', 'ก้าน X แต่ละชั้น', `${fmt(th)}° · n = ${p.n} ชั้น`, [-q.xPin, q.yBp]);
    card('L · ระยะหมุดถึงหมุด', 'h₁ = L sin θ', `${fmt(p.L, 1)} mm`, [0, q.yBp + heightStage / 2]);
    card('A และ φ · แขนเฟือง', 'x₀ + A cos φ = (L/2) cos θ', `${fmt(p.A)} mm · ${fmt(q.ph)}°`, [(p.x0 + q.xPin) / 2, (p.yBot + q.yBp) / 2]);
    card('H · แกนเฟืองถึงแกนเฟือง', 'H = 2A sin φ + nL sin θ', `${fmt(q.H)} mm`, [p.x0, q.yTop]);
    card('h_mast · สูงเต็มชุดเสา', 'h_mast = yBot + H + topAbove', `${fmt(q.total)} mm`, [0, q.total], 'ไม่ใช่ความสูงเลนส์จากพื้น');
    card('x₀ · ครึ่งระยะศูนย์เฟือง', 'ระยะศูนย์ทั้งคู่ = 2x₀', `${fmt(p.x0)} mm · span ${fmt(q.pinSpan)}`, [0, p.yBot], 'span = L cos θ (mm)');
    math = [String.raw`\phi=\cos^{-1}\!\left(\frac{(L/2)\cos\theta-x_0}{A}\right)=${fmt(q.ph)}^\circ`, String.raw`H=2(${p.A})\sin(${fmt(q.ph)}^\circ)+${p.n}(${p.L})\sin(${fmt(th)}^\circ)=${fmt(q.H)}\ \mathrm{mm}`];
    note = 'H วัดระหว่างแกนเฟือง; ความสูงเต็มรวมฐานและส่วนบนด้วย จุดปลายเส้นชี้ขยับตาม geometry ไม่ใช่ระยะที่วัดจากหุ่นจริง';
  } else if (topic === 'torque') {
    const topWeight = p.mTop * .001 * 9.81;
    arrow(pt([load.ex, q.yTop + 30]), [X(load.ex), Y(q.yTop + 30) + 48], colors.torque);
    if (Math.abs(load.ax) > .001) arrow(pt([0, C.y]), [X(0) - Math.sign(load.ax) * 50, Y(C.y)], colors.torque);
    const [sx, sy] = pt([0, yServo]);
    svgNode('path', { d: `M ${sx - 23} ${sy + 9} A 25 25 0 1 1 ${sx + 20} ${sy + 15}`, fill: 'none', stroke: colors.torque, 'stroke-width': 2, 'marker-end': 'url(#lift-anno-arrow)' }, svg);
    card('ψ · มุมเซอร์โวจากจุดศูนย์', 'Δψ = 2(θ − θ₀)', `${fmt(dpsi)}°`, [0, yServo], `θ₀ = ${fmt(th0)}° · สเกลยังไม่วัด`);
    card('τ · แรงบิดเซอร์โวยก', 'τ = (dU/dθ) / (2η)', `${fmt(tau / KGFCM)} kgf·cm`, [0, yServo]);
    card('m_mech · กลไกที่เคลื่อน', 'รวมเซอร์โวยก · มีส่วนใน U', `${fmt(mechMass, 1)} g`, [0, q.yBp + heightStage / 2]);
    card('W_top · น้ำหนักชุดบน', 'W_top = m_top g', `${fmt(topWeight)} N · ${fmt(p.mTop, 1)} g`, [load.ex, q.yTop + 30]);
    card('ชุดบน + กลไก → แรงบิด', 'U = Σ mᵢ g yᵢ(θ)', `${fmt(tauTop / KGFCM)} + ${fmt((tau - tauTop) / KGFCM)} kgf·cm`, [0, yServo], `η = ${fmt(p.eta)} · อนุพันธ์ใช้ rad`);
    card('อัตราส่วนกับ stall @6 V', 'M_stall = τ_stall / τ', `${fmt(p.stall6 / (tau / KGFCM))} เท่า`, [0, yServo], 'ไม่ใช่ SF ใช้งานต่อเนื่อง');
    math = [String.raw`\tau_{ideal}=\frac12\frac{dU}{d\theta}=${fmt(ideal)}\ \mathrm{N\,mm}`, String.raw`\tau=\frac{${fmt(ideal)}}{${p.eta}\times98.0665}=${fmt(tau / KGFCM)}\ \mathrm{kgf\,cm}`, String.raw`H'=${fmt(heightPrime)}\ \mathrm{mm/rad}`, String.raw`\tau_{top}=\frac{(${fmt(p.mTop * .001, 4)})(9.81)(${fmt(heightPrime)})}{2(${p.eta})(98.0665)}\approx${fmt(tauTop / KGFCM)}\ \mathrm{kgf\,cm}`];
    note = `แรงบิดงานเสมือนคิดจากน้ำหนักทุกชิ้นที่เคลื่อน; ลูกศรด้านข้างแทนแรงเฉื่อยจากฐาน a = ${fmt(load.ax)} m/s² (ทิศสวนความเร่ง) ความยาวลูกศรไม่ได้เป็นสเกลแรง ยังไม่รวมแรงบิดจากการเร่งยกจริง`;
  } else if (topic === 'joints') {
    if (!selected || !worstLink) { note = 'ไม่สามารถแก้สมดุลแรงที่พารามิเตอร์นี้ได้'; }
    else {
      const [jx, jy] = pt(jointPoint), denom = Math.max(1, Math.abs(selected.Fx), Math.abs(selected.Fy));
      if (Math.abs(selected.Fx) > .001) arrow([jx, jy], [jx + selected.Fx / denom * 52, jy], colors.joints);
      if (Math.abs(selected.Fy) > .001) arrow([jx, jy], [jx, jy - selected.Fy / denom * 52], colors.joints);
      const linkPoint = [0, q.yBp + (worstLink.stage + .5) * heightStage];
      card(`${selected.name} · ${gearPivot ? 'F_est เดิม' : 'แรงรวม'}`, gearPivot ? 'F_est = √(Fx² + Fy² + Fr²)' : 'F = √(Fx² + Fy²)', `${fmt(selected.F)} N`, jointPoint, gearPivot ? 'วิธีรวม Fr เดิม · ยังไม่ยืนยัน' : 'รวมสองระนาบตามแบบจำลอง');
      card('Fx และ Fy · แรงองค์ประกอบ', 'ΣFx = 0 · ΣFy = 0 · ΣM = 0', `${fmt(selected.Fx)} / ${fmt(selected.Fy)} N`, jointPoint);
      card('τ_s · เฉือนแกนสกรู', 'τ_s = (F/2) / A_core', `${fmt(selected.shear)} MPa`, jointPoint, `A_core = ${fmt(p.screwCoreA)} mm²`);
      card('σ_b · แรงกดรูพลาสติก', 'σ_b = (F/2) / (d · t)', `${fmt(selected.bearing)} MPa`, jointPoint, `d = ${p.dScrew} · t = ${p.t} mm`);
      card(`${worstLink.name} · ก้าน M สูงสุด`, 'σ = (M/2) / Z · Z = tw²/6', `${fmt(worstLink.sPlain)} MPa`, linkPoint, `M = ${fmt(worstLink.M, 1)} N·mm`);
      card('สูตรลัดเป็นอีกสมมติฐาน', 'M_proxy = τ/2', `${fmt(linkStress(tau, p).sPlain)} MPa`, [0, yServo], 'ไม่ใช่ค่าเดียวกับ statics');
      math = [
        gearPivot ? String.raw`F_{est}=\sqrt{(${fmt(selected.Fx)})^2+(${fmt(selected.Fy)})^2+(${fmt(selectedFr)})^2}\approx${fmt(selected.F)}\ \mathrm{N}` : String.raw`F=\sqrt{(${fmt(selected.Fx)})^2+(${fmt(selected.Fy)})^2}\approx${fmt(selected.F)}\ \mathrm{N}`,
        String.raw`\tau_s=\frac{${fmt(selected.Fp)}}{${fmt(p.screwCoreA)}}=${fmt(selected.shear)}\ \mathrm{MPa},\quad\sigma_b=\frac{${fmt(selected.Fp)}}{${p.dScrew}(${p.t})}=${fmt(selected.bearing)}\ \mathrm{MPa}`, String.raw`Z=\frac{tw^2}{6}=${fmt(p.t * p.w ** 2 / 6)}\ \mathrm{mm^3},\quad\sigma_{bend}=\frac{M/2}{Z}=${fmt(worstLink.sPlain)}\ \mathrm{MPa}`];
      note = 'ลูกศร Fx/Fy เป็นแรงบนชิ้นฝั่งที่ solver นิยาม; ชิ้นอีกฝั่งรับแรงตรงข้าม การหาร 2 สมมติสองระนาบแบ่งแรงเท่ากัน สีเน้นก้านที่ M สูงสุดที่มุมนี้ ยังไม่ยืนยันวัสดุ รูฉีก และโหลดด้านเดียว';
      if (gearPivot) note += ' · จุดนี้โมเดลเดิมรวม Fr แบบ RSS ภายหลัง แต่ Fr อยู่ในระนาบเดียวกับ Fx/Fy ต้องรวมเวกเตอร์และแก้สมดุลใหม่ก่อนยืนยันแรงที่แกนจริง; ค่าเฉือน/กดรูข้างบนยังอ้าง F_est เดิม (C64)';
      if (selected.name === `C${mid}`) note += ' · จุดคร่อมเซอร์โวมีทั้งเพลาเซอร์โวและสกรู M3; พื้นที่แกน M3 ที่ใช้ยังไม่แทนเพลาเซอร์โวจริง';
    }
  } else if (topic === 'gears') {
    const point = [0, gearY];
    // A labeled zoom of the selected pitch circles; connector identifies its real location.
    line(pt(point), [360, 390], { class: 'la-dashed' });
    svgNode('rect', { x: 243, y: 200, width: 234, height: 190, rx: 12, class: 'la-zoom-bg' }, svg);
    svgNode('text', { x: 360, y: 223, class: 'la-small', 'text-anchor': 'middle' }, svg, `ขยายวงพิตช์ · ${gearSide === 'top' ? 'คู่บน' : 'คู่ล่าง'}`);
    for (const side of [-1, 1]) {
      svgNode('circle', { cx: 360 + side * 52, cy: 294, r: 52, class: 'la-pitch' }, svg);
      svgNode('circle', { cx: 360 + side * 52, cy: 294, r: 4, fill: colors.gears }, svg);
    }
    if (gc.F > .001) arrow([360, 294], [360, 245], colors.gears);
    if (gc.Fr > .001) arrow([360, 294], [397, 294], colors.joints);
    svgNode('circle', { cx: 360, cy: 294, r: 5, fill: colors.gears }, svg);
    svgNode('text', { x: 367, y: 254, class: 'la-small' }, svg, '|Ft|');
    svgNode('text', { x: 384, y: 316, class: 'la-small' }, svg, '|Fr|');
    card('Ft · แรงสัมผัสรวม', 'Ft_total จากสมดุลแรง', `${fmt(Ft ?? NaN)} N`, point, `ฐาน a = ${fmt(load.ax)} m/s²`);
    card('Ft_pair · แรงต่อคู่', '|Ft_total| · k_share / n_pair', `${fmt(gc.F)} N`, point, `${p.gearPairs} คู่ · k_share = ${p.gearShare}`);
    card('Fr / Fn · แรงต่อคู่', 'Fr = Ft tan α · Fn = Ft/cos α', `${fmt(gc.Fr)} / ${fmt(gc.Fn)} N`, point, `α = ${p.alpha}° สมมติ`);
    card('r · รัศมีวงพิตช์', 'd = m z · r = d/2', `${fmt(gg.r)} mm`, [p.x0, gearY], `m = ${p.gearM} · z = ${p.gearZ}`);
    card('σ_L · ดัดโคนฟัน (Lewis)', 'σ_L = Ft_pair / (b m Y)', `${fmt(gc.sL, 3)} MPa`, point, `b = ${p.gearB} mm`);
    card('φ · แขนเฟืองตามท่าเสา', 'φ จากสมการปิดรูป geometry', `${fmt(q.ph)}°`, [(p.x0 + q.xPin) / 2, gearSide === 'top' ? (q.yTop + q.yTp) / 2 : (p.yBot + q.yBp) / 2]);
    math = [String.raw`F_{t,pair}=\frac{|${fmt(Ft ?? 0)}|(${p.gearShare})}{${p.gearPairs}}=${fmt(gc.F)}\ \mathrm{N}`, String.raw`\sigma_L=\frac{F_{t,pair}}{bmY}=${fmt(gc.sL, 3)}\ \mathrm{MPa},\quad\sigma_H\approx${fmt(gc.sH)}\ \mathrm{MPa}`];
    note = 'ภาพขยายแสดงขนาดแรง |Ft|/|Fr| สำหรับหนึ่งฝั่งของคู่เฟือง; อีกฝั่งรับแรงตรงข้าม ลูกศรไม่ใช่สเกลแรง Ft จาก solver เดิมยังไม่รวม Fr ในสมดุลแรง (C64); Lewis ใช้ตารางฟันมาตรฐาน 20° และยังไม่มีค่าทนแรงสัมผัส PETG จริงสำหรับยืนยัน σH';
  } else {
    cgMark([C.x, C.y], colors.cg, 'CG_arm');
    cgMark([C.top[0], C.top[1]], colors.torque, 'CG_top');
    const c = (p.dHole - p.dScrew) / 2;
    arrow(pt([-tb.inPlane, q.total]), pt([tb.inPlane, q.total]), colors.cg, true);
    card('CG_arm · จุดศูนย์มวลเสา', 'yG = Σ mᵢ yᵢ / Σ mᵢ', `${fmt(C.y)} mm`, [C.x, C.y], `Σm = ${fmt(C.m, 1)} g`);
    card('c · ระยะคลอนรัศมีรู', 'c = (d_hole − d_screw)/2', `${fmt(c)} mm`, [0, yServo], 'ขนาด nominal · ยังไม่วัด');
    card('span · หมุดซ้ายถึงขวา', 'span = L cos θ', `${fmt(q.pinSpan)} mm`, [q.xPin, q.yBp], 'ยืดขึ้น → span ลด → คลอนขยาย');
    card('CG_top · จุดศูนย์มวลชุดบน', 'ตำแหน่งจาก centroid CAD', `${fmt(C.top[1])} mm`, [C.top[0], C.top[1]], 'พิกัด y อ้างใต้ชุดเสา');
    card('δ_pin · เล่นในระนาบ', 'δ ≈ (2c/span) H(n+1)/2', `ประมาณ ±${fmt(tb.inPlane)} mm`, [0, q.total], 'แบบประมาณระยะเล่น ไม่ใช่ผลวัด');
    card('δ_gear · ผลของเฟืองคลอน', 'Δφ ≈ backlash/x₀ (แบบเดิม)', `ประมาณ ±${fmt(tb.gear)} mm`, [0, q.total], `backlash = ${p.backlash} mm สมมติ`);
    math = [String.raw`y_G=\frac{\sum_i m_i y_i}{\sum_i m_i}=${fmt(C.y)}\ \mathrm{mm}`, String.raw`\delta_{pin}\approx\frac{2(${fmt(c)})}{${fmt(q.pinSpan)}}\frac{${fmt(q.H)}(${p.n + 1})}{2}=\pm${fmt(tb.inPlane)}\ \mathrm{mm}`];
    note = 'CG นี้เป็นของชุดเสา ยังไม่ใช่ CG ทั้งคันหรือผลการพลิกหุ่น ความคลอนเป็นแบบประมาณ; ไม่ควรบวกทุกค่าแล้วถือว่าเป็นความคลาดเคลื่อนภาพที่วัดจริง ลูกศรที่ยอดไม่ได้ขยาย ×5';
  }

  if (topic !== 'gears') for (const j of st?.joints ?? []) {
    const [x, y] = pt([j.px, j.py]), active = topic === 'joints' && j.name === jointName;
    const g = svgNode('g', { class: 'la-joint-hit', role: 'button', tabindex: 0, 'aria-label': `ดูแรงที่หมุด ${j.name}`, 'data-joint': j.name }, svg);
    // Keep adjacent folded-stage hit areas from selecting the neighboring pin.
    svgNode('circle', { cx: x, cy: y, r: 5, fill: 'transparent' }, g);
    svgNode('circle', { cx: x, cy: y, r: active ? 5 : 3, class: active ? 'la-pin active' : 'la-pin' }, g);
    svgNode('title', {}, g, `ดูแรงที่ ${j.name}`);
    const choose = () => { jointName = j.name; selectTopic('joints'); };
    g.addEventListener('click', choose);
    g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choose(); } });
  }
  const leaders = svgNode('g', { class: 'la-leaders', 'pointer-events': 'none' }, svg);
  const labels = svgNode('g', { class: 'la-cards', 'pointer-events': 'none' }, svg);
  cards.forEach((c, i) => {
    const right = i >= 3, x = right ? 500 : 8, y = 65 + (i % 3) * 167, w = 212;
    const target = pt(c.anchor), edge = right ? x : x + w;
    svgNode('polyline', { points: `${edge},${y + 41} ${right ? 487 : 233},${y + 41} ${target[0]},${target[1]}`, fill: 'none', stroke: colors[topic], 'stroke-width': 1.3, opacity: .65 }, leaders);
    svgNode('circle', { cx: target[0], cy: target[1], r: 3.5, fill: colors[topic] }, leaders);
    const group = svgNode('g', { 'data-annotation': c.title }, labels);
    svgNode('rect', { x, y, width: w, height: 100, rx: 9, fill: '#ffffff', stroke: `${colors[topic]}55` }, group);
    svgNode('rect', { x, y: y + 12, width: 3, height: 28, rx: 1.5, fill: colors[topic] }, group);
    svgNode('text', { x: x + 12, y: y + 23, class: 'la-card-title' }, group, c.title);
    svgNode('text', { x: x + 12, y: y + 45, class: 'la-card-formula', textLength: c.formula.length > 29 ? w - 24 : undefined, lengthAdjust: 'spacingAndGlyphs' }, group, c.formula);
    svgNode('text', { x: x + 12, y: y + 70, class: 'la-card-value', fill: colors[topic] }, group, c.value);
    if (c.note) svgNode('text', { x: x + 12, y: y + 88, class: 'la-card-note' }, group, c.note);
  });
  $('lift-equation-detail').innerHTML = '<strong>แทนค่าที่มุมนี้</strong>' + math.map(s => `<div class="lift-live-equation">${equation(s)}</div>`).join('');
  $('lift-annotation-note').textContent = note;
}

function selectTopic(value) {
  topic = value;
  document.querySelectorAll('[data-lift-topic]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.liftTopic === topic)));
  render();
}
document.querySelectorAll('[data-lift-topic]').forEach(button => button.addEventListener('click', () => selectTopic(button.dataset.liftTopic)));
$('lift-point-select').addEventListener('change', e => { jointName = e.target.value; render(); });
$('lift-gear-select').addEventListener('change', e => { gearSide = e.target.value; render(); });
window.addEventListener('mrc-lift-frame', event => { frame = event.detail; if (!$('tab-lift').hidden) render(); });
window.addEventListener('load', () => { if (frame) render(); });
