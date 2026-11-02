// flow-app.mjs — แถบ "ลำดับการทำงาน" · วาดผัง swimlane จาก flow-data.mjs
// เป็นผังอธิบาย ไม่ใช่แบบจำลอง: ไม่มีการคำนวณใหม่ ทุกขั้นชี้ไฟล์ต้นทาง
import { FLOWS, STATUS, TIMINGS, STALE, OPEN, CHECKED_AT } from './flow-data.mjs?v=20261008a';

const $ = (id) => document.getElementById(id);
const NS = 'http://www.w3.org/2000/svg';
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

const state = { flow: FLOWS[0].key, selected: null, shown: new Set(Object.keys(STATUS)), playing: null, playIndex: -1 };
const flowOf = (key) => FLOWS.find((f) => f.key === key);

// ---------- ตัวเลือกผัง ----------
function buildPicker() {
  const box = $('fl-picker');
  box.innerHTML = '';
  for (const group of ['1', '2']) {
    const head = document.createElement('p');
    head.className = 'fl-picker-group';
    head.textContent = group === '1' ? 'ผัง 1 · ครบเส้น' : 'ผัง 2 · ตัวหุ่นในสนาม';
    box.append(head);
    for (const f of FLOWS.filter((x) => x.group === group)) {
      const b = document.createElement('button');
      b.type = 'button';
      b.dataset.flow = f.key;
      b.textContent = f.name;
      b.addEventListener('click', () => selectFlow(f.key));
      box.append(b);
    }
  }
  const legend = $('fl-legend');
  legend.innerHTML = Object.entries(STATUS).map(([k, s]) =>
    `<label class="fl-filter"><input type="checkbox" data-status="${k}" checked><i class="fl-dot s-${k}"></i><span>${esc(s.label)}</span></label>`).join('') +
    `<div class="fl-edge-legend"><span><i class="ln main"></i>ลำดับหลัก</span><span><i class="ln alt"></i>ทางเลือก/ทำมือ</span><span><i class="ln fault"></i>หยุด/ผิดพลาด</span><span><i class="ln loop"></i>วนกลับ</span></div>`;
  legend.querySelectorAll('input[data-status]').forEach((cb) => cb.addEventListener('change', () => {
    cb.checked ? state.shown.add(cb.dataset.status) : state.shown.delete(cb.dataset.status);
    applyFilter();
  }));
}

function selectFlow(key) {
  stopPlay();
  state.flow = key;
  state.selected = null;
  document.querySelectorAll('#fl-picker button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.flow === key)));
  render();
  try { localStorage.setItem('mrc-flow-view', key); } catch {}
}

// ---------- วาดผัง ----------
function render() {
  const f = flowOf(state.flow);
  $('fl-title').textContent = f.title;
  $('fl-desc').textContent = f.description;
  const canvas = $('fl-canvas');
  canvas.innerHTML = '';
  canvas.style.setProperty('--lanes', f.lanes.length);
  const rows = Math.max(...f.steps.map((s) => s.row)) + 1;
  f.lanes.forEach((name, i) => {
    const bg = document.createElement('div');
    bg.className = 'fl-lane-bg';
    bg.style.gridColumn = String(i + 1);
    bg.style.gridRow = `1 / span ${rows + 1}`;
    const h = document.createElement('div');
    h.className = 'fl-lane-head';
    h.style.gridColumn = String(i + 1);
    h.textContent = name;
    canvas.append(bg, h);
  });
  const order = orderOf(f);
  for (const s of f.steps) {
    const card = document.createElement('button');
    card.type = 'button';
    card.className = `fl-card s-${s.status}`;
    card.id = `fl-step-${s.id}`;
    card.dataset.id = s.id;
    card.style.gridColumn = String(s.lane + 1);
    card.style.gridRow = String(s.row + 2);
    card.innerHTML = `<span class="fl-num">${order.indexOf(s.id) + 1}</span>` +
      `<span class="fl-card-title">${esc(s.title)}</span>` +
      (s.sub ? `<span class="fl-card-sub">${esc(s.sub)}</span>` : '') +
      ((s.chips || []).length ? `<span class="fl-chips">${s.chips.map((c) => `<i>${esc(c)}</i>`).join('')}</span>` : '') +
      `<span class="fl-badge s-${s.status}">${esc(STATUS[s.status].short)}${s.warn ? ' · ⚠' : ''}</span>`;
    card.addEventListener('click', () => { stopPlay(); select(s.id); });
    canvas.append(card);
  }
  const svg = document.createElementNS(NS, 'svg');
  svg.id = 'fl-edges';
  svg.setAttribute('aria-hidden', 'true');
  svg.innerHTML = `<defs>${['main', 'alt', 'fault', 'loop', 'hot'].map((k) =>
    `<marker id="fl-arrow-${k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="fl-arrowhead ${k}"/></marker>`).join('')}</defs>`;
  canvas.append(svg);
  renderMetrics(f);
  applyFilter();
  requestAnimationFrame(drawEdges);
  showDetail(null);
}

// ลำดับอ่าน: แถวก่อน แล้วเลนซ้ายไปขวา
function orderOf(f) {
  return [...f.steps].sort((a, b) => a.row - b.row || a.lane - b.lane).map((s) => s.id);
}

function rectIn(el, host) {
  const r = el.getBoundingClientRect(), h = host.getBoundingClientRect();
  const x = r.left - h.left + host.scrollLeft, y = r.top - h.top + host.scrollTop;
  return { l: x, t: y, r: x + r.width, b: y + r.height, cx: x + r.width / 2, cy: y + r.height / 2 };
}

function drawEdges() {
  const canvas = $('fl-canvas');
  const svg = $('fl-edges');
  if (!canvas || !svg || canvas.offsetParent === null) return;
  const f = flowOf(state.flow);
  svg.querySelectorAll('g.fl-edge').forEach((n) => n.remove());
  canvas.querySelectorAll('.fl-edge-label').forEach((n) => n.remove());
  svg.setAttribute('width', canvas.scrollWidth);
  svg.setAttribute('height', canvas.scrollHeight);
  const loopLane = new Map();
  for (const e of f.edges) {
    const a = $(`fl-step-${e.from}`), b = $(`fl-step-${e.to}`);
    if (!a || !b) continue;
    const A = rectIn(a, canvas), B = rectIn(b, canvas);
    let d, lx, ly;
    if (e.kind === 'loop' || B.b <= A.t + 2) {
      // วนกลับขึ้นข้างบน: ออกขวา → ขึ้น → เข้าขวาของเป้า
      const k = loopLane.get(e.from) || 0; loopLane.set(e.from, k + 1);
      const x = Math.max(A.r, B.r) + 16 + k * 10;
      d = `M${A.r} ${A.cy} H${x} V${B.cy} H${B.r + 2}`;
      lx = x; ly = A.cy;   // ป้ายวางข้างเส้นช่วงต้น (ช่องเลนถัดไปในแถวนั้นว่าง)
    } else if (Math.abs(A.cy - B.cy) < 6 || (B.t < A.b - 2)) {
      // แถวเดียวกัน
      if (B.l >= A.r) { d = `M${A.r} ${A.cy} H${B.l - 2}`; lx = (A.r + B.l) / 2; }
      else { d = `M${A.l} ${A.cy} H${B.r + 2}`; lx = (A.l + B.r) / 2; }
      ly = A.cy;
    } else if (Math.abs(A.cx - B.cx) < 6) {
      d = `M${A.cx} ${A.b} V${B.t - 2}`; lx = A.cx; ly = (A.b + B.t) / 2;
    } else {
      // ลงก่อน แล้วเลี้ยวไปเลนเป้า ในช่องว่างใต้การ์ดต้นทาง
      const ym = A.b + Math.min(18, (B.t - A.b) / 2);
      d = `M${A.cx} ${A.b} V${ym} H${B.cx} V${B.t - 2}`; lx = (A.cx + B.cx) / 2; ly = ym;
    }
    const kind = e.kind || 'main';
    const g = document.createElementNS(NS, 'g');
    g.setAttribute('class', `fl-edge ${kind}`);
    g.dataset.from = e.from; g.dataset.to = e.to;
    const p = document.createElementNS(NS, 'path');
    p.setAttribute('d', d);
    p.setAttribute('marker-end', `url(#fl-arrow-${kind})`);
    g.append(p);
    svg.append(g);
    if (e.label) {
      const t = document.createElement('span');
      t.className = `fl-edge-label ${kind}`;
      t.dataset.from = e.from; t.dataset.to = e.to;
      t.textContent = e.label;
      t.style.left = `${lx}px`; t.style.top = `${ly}px`;
      canvas.append(t);
    }
  }
  highlight();
}

// ---------- เลือก / ไฮไลต์ ----------
function select(id) {
  state.selected = state.selected === id ? null : id;
  highlight();
  showDetail(state.selected);
}

function highlight() {
  const id = state.selected;
  const canvas = $('fl-canvas');
  canvas.classList.toggle('has-selection', !!id);
  canvas.querySelectorAll('.fl-card').forEach((c) => c.classList.toggle('is-selected', c.dataset.id === id));
  canvas.querySelectorAll('g.fl-edge, .fl-edge-label').forEach((g) => {
    const on = !!id && (g.dataset.from === id || g.dataset.to === id);
    g.classList.toggle('is-hot', on);
    if (g.tagName === 'g') g.querySelector('path').setAttribute('marker-end', `url(#fl-arrow-${on ? 'hot' : [...g.classList].find((k) => ['main', 'alt', 'fault', 'loop'].includes(k))})`);
  });
}

function showDetail(id) {
  const box = $('fl-detail');
  const f = flowOf(state.flow);
  const s = id && f.steps.find((x) => x.id === id);
  if (!s) {
    box.innerHTML = `<p class="fl-detail-empty">แตะการ์ดเพื่อดูรายละเอียด ที่มา และข้อควรระวัง · กด ▶ เพื่อไล่ทีละขั้น</p>`;
    return;
  }
  const n = orderOf(f).indexOf(s.id) + 1;
  const ins = f.edges.filter((e) => e.to === s.id).map((e) => f.steps.find((x) => x.id === e.from)?.title).filter(Boolean);
  const outs = f.edges.filter((e) => e.from === s.id).map((e) => `${f.steps.find((x) => x.id === e.to)?.title}${e.label ? ` (${e.label})` : ''}`);
  box.innerHTML = `<div class="fl-detail-head"><span class="fl-num">${n}</span><div><p class="eyebrow">${esc(f.lanes[s.lane])}</p><h3>${esc(s.title)}</h3></div><span class="fl-badge s-${s.status}">${esc(STATUS[s.status].label)}</span></div>` +
    (s.sub ? `<p>${esc(s.sub)}</p>` : '') +
    ((s.details || []).length ? `<ul>${s.details.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : '') +
    (s.warn ? `<p class="fl-warn">⚠ ${esc(s.warn)}</p>` : '') +
    `<dl class="fl-io">${ins.length ? `<div><dt>มาจาก</dt><dd>${ins.map(esc).join(' · ')}</dd></div>` : ''}${outs.length ? `<div><dt>ไปต่อ</dt><dd>${outs.map(esc).join(' · ')}</dd></div>` : ''}</dl>` +
    `<p class="fl-src"><b>ที่มา:</b> ${(s.src || []).map((x) => `<code>${esc(x)}</code>`).join(' ')}</p>`;
}

function applyFilter() {
  $('fl-canvas').querySelectorAll('.fl-card').forEach((c) => {
    const st = [...c.classList].find((k) => k.startsWith('s-')).slice(2);
    c.classList.toggle('is-dim', !state.shown.has(st));
  });
}

function renderMetrics(f) {
  const n = (k) => f.steps.filter((s) => s.status === k).length;
  const warns = f.steps.filter((s) => s.warn).length;
  const card = (label, value, unit) => `<article class="metric"><span>${label}</span><strong>${value}</strong><small>${unit}</small></article>`;
  $('fl-metrics').innerHTML = card('ขั้นในผังนี้', f.steps.length, 'ขั้น') + card('ใช้งานจริงแล้ว', n('live'), 'ขั้น') +
    card('โค้ดมี · ยังไม่ยืนยัน', n('code'), 'ขั้น') + card('ยังไม่มี / ยังไม่ตัดสิน', n('gap'), 'ขั้น') +
    card('แค่ออกแบบไว้', n('design'), 'ขั้น') + card('มีข้อควรระวัง ⚠', warns, 'ขั้น');
}

// ---------- เล่นทีละขั้น ----------
function stopPlay() {
  if (state.playing) clearInterval(state.playing);
  state.playing = null;
  state.playIndex = -1;
  $('fl-play').setAttribute('aria-pressed', 'false');
  $('fl-play').textContent = '▶ ไล่ทีละขั้น';
  $('fl-canvas')?.querySelectorAll('.fl-card').forEach((c) => c.classList.remove('is-done'));
}
function step() {
  const f = flowOf(state.flow);
  const order = orderOf(f).filter((id) => state.shown.has(f.steps.find((s) => s.id === id).status));
  state.playIndex += 1;
  if (state.playIndex >= order.length) { stopPlay(); return; }
  const id = order[state.playIndex];
  order.slice(0, state.playIndex).forEach((p) => $(`fl-step-${p}`)?.classList.add('is-done'));
  state.selected = id;
  highlight();
  showDetail(id);
  const card = $(`fl-step-${id}`), wrap = $('fl-scroll');
  if (card && wrap) {
    const c = card.getBoundingClientRect(), w = wrap.getBoundingClientRect();
    if (c.left < w.left || c.right > w.right) wrap.scrollBy({ left: c.left - w.left - w.width / 2 + c.width / 2, behavior: 'smooth' });
    if (c.top < 80 || c.bottom > window.innerHeight - 40) card.scrollIntoView({ block: 'center', behavior: 'smooth' });
  }
}
function togglePlay() {
  if (state.playing) { stopPlay(); return; }
  const ms = Number($('fl-speed').value) || 1600;
  $('fl-play').setAttribute('aria-pressed', 'true');
  $('fl-play').textContent = '■ หยุด';
  step();
  state.playing = setInterval(step, ms);
}

// ---------- สมุด: ตารางเวลา · เอกสาร stale · เรื่องค้าง ----------
function renderNotebook() {
  $('fl-timings').innerHTML = TIMINGS.map(([what, val, src, tag]) =>
    `<div><dt>${esc(what)}</dt><dd><code>${esc(src)}</code><strong>${esc(val)}</strong></dd><dd class="fl-tag">[${esc(tag)}]</dd></div>`).join('');
  $('fl-stale').innerHTML = `<table class="pw-matrix"><thead><tr><th>เอกสารเดิมเขียนว่า</th><th>ของจริงตอนนี้ (โค้ด / บันทึก C ล่าสุด)</th></tr></thead><tbody>` +
    STALE.map(([a, b]) => `<tr><td>${esc(a)}</td><td>${esc(b)}</td></tr>`).join('') + '</tbody></table>';
  $('fl-open').innerHTML = OPEN.map((x) => `<li>${esc(x)}</li>`).join('');
  $('fl-checked').textContent = CHECKED_AT;
}

// ---------- เริ่ม ----------
buildPicker();
renderNotebook();
$('fl-play').addEventListener('click', togglePlay);
$('fl-speed').addEventListener('change', () => { if (state.playing) { const i = state.playIndex; clearInterval(state.playing); state.playing = setInterval(step, Number($('fl-speed').value)); state.playIndex = i; } });
let saved = null;
try { saved = localStorage.getItem('mrc-flow-view'); } catch {}
selectFlow(flowOf(saved) ? saved : FLOWS[0].key);
const ro = new ResizeObserver(() => requestAnimationFrame(drawEdges));
ro.observe($('fl-canvas'));
window.addEventListener('mrc-tab', (ev) => { if (ev.detail === 'flow') requestAnimationFrame(drawEdges); else stopPlay(); });
document.fonts?.ready.then(() => requestAnimationFrame(drawEdges));
