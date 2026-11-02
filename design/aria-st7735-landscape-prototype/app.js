/*
 * Three landscape directions for the 160x128 ST7735, switchable with ?variant=A|B|C.
 * Prototype only: no network requests, persistence, robot commands, or firmware writes.
 */

const COLORS = {
  bg: '#462284', panel: '#280e56', ink: '#ffffff', muted: '#ded2fa', unknown: '#baa8e4',
  accent: '#e8b2ff', ok: '#40f0aa', warn: '#ffcc40', bad: '#ff7092', stop: '#80102c'
};

const GROUPS = {
  everyday: 'อยู่ด้วยกัน', connection: 'เชื่อมต่อ', camera: 'กล้องและมิเตอร์', attention: 'ต้องดูแล'
};

const STATES = [
  { id:'ready', title:'พร้อมใช้งาน', description:'หน้าหลักสำหรับอ่านค่าคุณภาพอากาศ', group:'everyday', source:'Page::Ready', tone:'ok', kind:'air', co2:539, tvoc:23, temp:'29.0', humidity:55, mode:'idle' },
  { id:'manual', title:'ขับเอง', description:'ข้อมูลอากาศยังอยู่ พร้อมเปลี่ยนไอคอนโหมดเป็นจอย', group:'everyday', source:'Page::Driving', tone:'ok', kind:'air', co2:539, tvoc:23, temp:'29.0', humidity:55, mode:'joystick' },
  { id:'mission', title:'กำลังทำภารกิจ', description:'ข้อมูลอากาศยังอยู่ พร้อมไอคอนเส้นทาง', group:'everyday', source:'Page::Mission', tone:'ok', kind:'air', co2:539, tvoc:23, temp:'29.0', humidity:55, mode:'route' },
  { id:'air-waiting', title:'รอค่าคุณภาพอากาศ', description:'เซนเซอร์เชื่อมต่อแต่ยังไม่มีค่าก๊าซ', group:'everyday', source:'Page::AirWaiting', tone:'muted', kind:'air', co2:null, tvoc:null, temp:'29.0', humidity:55, mode:'idle' },
  { id:'high-co2', title:'ค่า eCO₂ ระดับสูง', description:'ยกระดับสีเกจโดยไม่เพิ่มข้อความเกินจำเป็น', group:'everyday', source:'Page::Ready / high value', tone:'warn', kind:'air', co2:1260, tvoc:380, temp:'29.0', humidity:55, mode:'idle' },

  { id:'connecting', title:'กำลังเชื่อมต่อ', description:'ยังไม่เคยได้รับ heartbeat จาก Pi', group:'connection', source:'Page::Connecting', tone:'muted', kind:'message', icon:'orbit', label:'Connecting', hint:'', hud:{link:'bad', camera:'unknown', network:'unknown', mode:'idle'} },
  { id:'welcome', title:'ชวนเปิดหน้าควบคุม', description:'มีข้อมูลจาก Pi แล้ว แต่ยังไม่มี browser client', group:'connection', source:'Page::Welcome', tone:'accent', kind:'welcome', ip:'192.168.1.42', hint:':8000/drive' },
  { id:'pending', title:'ลิงก์อยู่ แต่ข้อมูลเก่า', description:'heartbeat ยังอยู่ แต่ telemetry ไม่สด', group:'connection', source:'Page::DataWaiting', tone:'warn', kind:'message', icon:'orbit', label:'Data pending', hint:'', hud:{link:'warn', camera:'unknown', network:'unknown', mode:'idle'} },
  { id:'offline', title:'Pi หลุดการเชื่อมต่อ', description:'เคยได้รับข้อมูลแล้ว แต่ heartbeat หาย', group:'connection', source:'Page::Offline', tone:'bad', kind:'message', icon:'link', label:'Pi offline', hint:'Check USB', hud:{link:'bad', camera:'unknown', network:'unknown', mode:'idle'} },

  { id:'capturing', title:'กำลังถ่ายภาพ', description:'กล้องกำลังเก็บภาพมิเตอร์', group:'camera', source:'Page::Capturing', tone:'accent', kind:'message', icon:'camera', label:'Capturing', hint:'' },
  { id:'saved', title:'บันทึกภาพแล้ว', description:'ภาพถูกบันทึกและกำลังรอ OCR', group:'camera', source:'Page::Saved', tone:'ok', kind:'message', icon:'check', label:'Photo saved', hint:'Reading...' },
  { id:'reading', title:'อ่านมิเตอร์สำเร็จ', description:'แสดงค่าที่อ่านได้แบบเด่นที่สุด', group:'camera', source:'Page::Reading', tone:'ok', kind:'reading', value:'289.4', label:'Meter reading', hint:'Saved' },
  { id:'unreadable', title:'อ่านตัวเลขไม่ออก', description:'แนะนำให้จัดกรอบภาพแล้วลองอีกครั้ง', group:'camera', source:'Page::Unreadable', tone:'warn', kind:'message', icon:'retry', label:'Try again', hint:'Adjust framing' },
  { id:'capture-failed', title:'ถ่ายภาพไม่สำเร็จ', description:'กล้องตอบกลับผิดพลาดหรือไม่มีเฟรม', group:'camera', source:'Page::CaptureFailed', tone:'bad', kind:'message', icon:'camera', label:'Camera error', hint:'No frame', hud:{link:'ok', camera:'bad', network:'ok', mode:'idle'} },

  { id:'deadman', title:'สัญญาณขับหมดเวลา', description:'หยุดการขับและรอเชื่อมต่อคำสั่งใหม่', group:'attention', source:'Page::Deadman', tone:'warn', kind:'message', icon:'pause', label:'Drive paused', hint:'Reconnect', mode:'pause' },
  { id:'no-ip', title:'ไม่มี IP', description:'Pi ยังไม่มีที่อยู่เครือข่ายสำหรับหน้า drive', group:'attention', source:'Page::NoWifi', tone:'bad', kind:'message', icon:'wifi', label:'No IP', hint:'Check network', hud:{link:'ok', camera:'unknown', network:'bad', mode:'idle'} },
  { id:'hot', title:'Pi ร้อนเกินไป', description:'แจ้งให้พักระบบจนกว่าอุณหภูมิจะลด', group:'attention', source:'Page::Hot', tone:'bad', kind:'message', icon:'heat', label:'Pi too hot', hint:'Let it cool' },
  { id:'no-camera', title:'กล้องยังไม่พร้อม', description:'คงข้อมูลอากาศไว้และขีดทับเฉพาะไอคอนกล้อง', group:'attention', source:'Page::NoCamera', tone:'bad', kind:'air', co2:539, tvoc:23, temp:'29.0', humidity:55, mode:'idle', hud:{link:'ok', camera:'bad', network:'ok', mode:'idle'} },
  { id:'disk', title:'พื้นที่เก็บข้อมูลใกล้เต็ม', description:'แทนบรรทัด TVOC ด้วยคำเตือนสั้น', group:'attention', source:'Page::Disk', tone:'warn', kind:'air', co2:539, tvoc:23, temp:'29.0', humidity:55, mode:'idle', warning:'Storage low' },
  { id:'no-air', title:'เซนเซอร์อากาศไม่พร้อม', description:'ไม่แสดงค่าก๊าซเก่า แต่ยังคงอุณหภูมิและความชื้น', group:'attention', source:'Page::NoAir', tone:'warn', kind:'air', co2:null, tvoc:null, temp:'29.0', humidity:55, mode:'idle', warning:'No air sensor' },
  { id:'estop', title:'หยุดฉุกเฉิน', description:'ตัด HUD ออกทั้งหมดและใช้พื้นแดงเฉพาะ safety state', group:'attention', source:'Page::Estop', tone:'bad', kind:'estop', icon:'stop', label:'E-STOP', hint:'Motors off' }
];

const VARIANTS = [
  { id:'A', name:'ORBIT RAIL' },
  { id:'B', name:'SIGNAL SPLIT' },
  { id:'C', name:'EDGE FRAME' }
];

const app = {
  variant: new URLSearchParams(location.search).get('variant')?.toUpperCase() || 'A',
  filter: 'all',
  selected: 0
};
if (!VARIANTS.some(item => item.id === app.variant)) app.variant = 'A';

const $ = selector => document.querySelector(selector);
const toneColor = tone => COLORS[tone] || COLORS.accent;
const escapeHtml = value => String(value).replace(/[&<>'"]/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[char]));

function iconShape(name) {
  const shapes = {
    link: '<path d="M7 6H5a4 4 0 0 0 0 8h3M13 6h2a4 4 0 0 1 0 8h-3M6 10h8"/>',
    camera: '<path d="M5 6l2-2h6l2 2h2a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2z"/><circle cx="10" cy="11.5" r="3.5"/>',
    wifi: '<path d="M2 7a12 12 0 0 1 16 0M5 10a8 8 0 0 1 10 0M8 13a3 3 0 0 1 4 0"/><circle cx="10" cy="16" r="1" fill="currentColor" stroke="none"/>',
    pause: '<path d="M6 5v10M14 5v10"/>',
    joystick: '<rect x="3" y="12" width="14" height="5" rx="2.5"/><path d="M10 12V7"/><circle cx="10" cy="4.5" r="2.5"/>',
    route: '<circle cx="4" cy="15" r="2"/><circle cx="16" cy="5" r="2"/><path d="M6 15h5a3 3 0 0 0 0-6H9a2 2 0 0 1 0-4h5"/>',
    orbit: '<ellipse cx="10" cy="10" rx="8" ry="3.6" transform="rotate(25 10 10)"/><ellipse cx="10" cy="10" rx="8" ry="3.6" transform="rotate(-25 10 10)"/><circle cx="10" cy="10" r="1.6" fill="currentColor" stroke="none"/>',
    check: '<path d="M3 10l4.5 4.5L17 5"/>',
    retry: '<path d="M16 8a7 7 0 1 0 1 6M16 3v5h-5"/>',
    heat: '<path d="M7 11V4a3 3 0 0 1 6 0v7a5 5 0 1 1-6 0zM10 7v7"/><path d="M15 5h3M15 9h2"/>',
    stop: '<circle cx="10" cy="10" r="8"/><rect x="6" y="6" width="8" height="8" rx="1" fill="currentColor"/>',
    thermo: '<path d="M7 11V4a3 3 0 0 1 6 0v7a5 5 0 1 1-6 0zM10 7v7"/>',
    drop: '<path d="M10 2c-2 4-5 7-5 11a5 5 0 0 0 10 0c0-4-3-7-5-11z"/>'
  };
  return shapes[name] || shapes.orbit;
}

function icon(name, x, y, size, color, state='ok', extra='') {
  const scale = size / 20;
  const slash = state === 'bad' ? '<path d="M1 19L19 1" stroke-width="2.4"/>' : '';
  const opacity = state === 'unknown' || state === 'idle' ? .48 : 1;
  return `<g transform="translate(${x} ${y}) scale(${scale})" color="${color}" opacity="${opacity}" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" ${extra}>${iconShape(name)}${slash}</g>`;
}

function hudFor(state) {
  if (state.hud) return state.hud;
  return { link:'ok', camera:'ok', network:'ok', mode: state.mode || 'idle' };
}

function healthColor(value) {
  return value === 'bad' ? COLORS.bad : value === 'warn' ? COLORS.warn : value === 'ok' ? COLORS.accent : COLORS.unknown;
}

function modeName(mode) {
  return mode === 'joystick' ? 'joystick' : mode === 'route' ? 'route' : mode === 'pause' ? 'pause' : 'pause';
}

function hud(state, variant) {
  const h = hudFor(state);
  const items = [
    ['link', h.link], ['camera', h.camera], ['wifi', h.network], [modeName(h.mode), h.mode === 'idle' ? 'idle' : (h.mode === 'pause' ? 'warn' : 'ok')]
  ];
  if (variant === 'B') {
    return items.map((item, index) => icon(item[0], 5, 20 + index * 25, 14, healthColor(item[1]), item[1])).join('');
  }
  const start = variant === 'C' ? 7 : 10;
  const gap = variant === 'C' ? 19 : 21;
  return items.map((item, index) => icon(item[0], start + index * gap, 3, 13, healthColor(item[1]), item[1])).join('');
}

function co2Color(value) {
  if (value == null) return COLORS.unknown;
  if (value < 600) return COLORS.ok;
  if (value < 1000) return COLORS.warn;
  if (value < 1500) return '#ff9648';
  return COLORS.bad;
}

function gauge(value, x, y, width, height=4) {
  const fraction = value == null ? 0 : Math.max(0, Math.min(1, (value - 400) / 1600));
  const fill = Math.max(0, width * fraction);
  const ticks = [600,800,1000,1500].map(v => x + width * ((v - 400) / 1600));
  return `<rect x="${x}" y="${y}" width="${width}" height="${height}" rx="${height/2}" fill="${COLORS.panel}"/>
    ${fill ? `<rect x="${x}" y="${y}" width="${fill.toFixed(2)}" height="${height}" rx="${height/2}" fill="${co2Color(value)}"/>` : ''}
    ${ticks.map(tx => `<path d="M${tx.toFixed(2)} ${y+height+1}v2" stroke="${COLORS.unknown}" stroke-width=".7"/>`).join('')}`;
}

function airMarkup(state, variant) {
  const value = state.co2 == null ? '--' : state.co2;
  const tvoc = state.warning || `TVOC ${state.tvoc == null ? '--' : state.tvoc} ppb`;
  const tvocColor = state.warning ? COLORS.warn : COLORS.muted;
  if (variant === 'A') {
    return `${hud(state, variant)}
      <path d="M0 19H160" stroke="${COLORS.panel}"/>
      <text x="50" y="58" text-anchor="middle" fill="${state.co2 == null ? COLORS.unknown : COLORS.ink}" font-size="31" font-weight="700">${value}</text>
      <text x="50" y="69" text-anchor="middle" fill="${COLORS.muted}" font-size="6" letter-spacing=".7">eCO₂ ppm</text>
      ${gauge(state.co2, 10, 79, 80, 4)}
      <path d="M99 27v91" stroke="${COLORS.panel}"/>
      <text x="128" y="43" text-anchor="middle" fill="${tvocColor}" font-size="7">${escapeHtml(tvoc)}</text>
      <path d="M106 52H151" stroke="${COLORS.panel}"/>
      ${icon('thermo',107,61,12,COLORS.muted)}<text x="132" y="71" text-anchor="middle" fill="${COLORS.ink}" font-size="10" font-weight="600">${state.temp}°C</text>
      ${icon('drop',107,88,12,COLORS.muted)}<text x="132" y="98" text-anchor="middle" fill="${COLORS.ink}" font-size="10" font-weight="600">${state.humidity}%</text>
      <text x="10" y="111" fill="${COLORS.unknown}" font-size="5.5" letter-spacing=".4">AIR QUALITY</text>
      <circle cx="91" cy="80.8" r="2.4" fill="${co2Color(state.co2)}"/>`;
  }
  if (variant === 'B') {
    return `<rect width="25" height="128" fill="${COLORS.panel}"/>${hud(state, variant)}
      <text x="91" y="55" text-anchor="middle" fill="${state.co2 == null ? COLORS.unknown : COLORS.ink}" font-size="34" font-weight="700">${value}</text>
      <text x="91" y="66" text-anchor="middle" fill="${COLORS.muted}" font-size="6" letter-spacing=".7">eCO₂ ppm</text>
      ${gauge(state.co2, 38, 76, 106, 5)}
      <text x="39" y="94" fill="${tvocColor}" font-size="7">${escapeHtml(tvoc)}</text>
      ${icon('thermo',39,102,11,COLORS.muted)}<text x="58" y="112" fill="${COLORS.ink}" font-size="8">${state.temp}°</text>
      ${icon('drop',96,102,11,COLORS.muted)}<text x="116" y="112" fill="${COLORS.ink}" font-size="8">${state.humidity}%</text>`;
  }
  return `${hud(state, variant)}
    <rect x="2" y="2" width="156" height="124" rx="9" fill="none" stroke="${COLORS.panel}" stroke-width="3"/>
    <text x="80" y="60" text-anchor="middle" fill="${state.co2 == null ? COLORS.unknown : COLORS.ink}" font-size="32" font-weight="700">${value}</text>
    <text x="80" y="71" text-anchor="middle" fill="${COLORS.muted}" font-size="6" letter-spacing=".7">eCO₂ ppm</text>
    <text x="80" y="86" text-anchor="middle" fill="${tvocColor}" font-size="7">${escapeHtml(tvoc)}</text>
    ${icon('thermo',37,96,11,COLORS.muted)}<text x="55" y="106" fill="${COLORS.ink}" font-size="8">${state.temp}°</text>
    ${icon('drop',96,96,11,COLORS.muted)}<text x="115" y="106" fill="${COLORS.ink}" font-size="8">${state.humidity}%</text>
    ${gauge(state.co2, 17, 116, 126, 4)}`;
}

function messageMarkup(state, variant) {
  const tone = toneColor(state.tone);
  if (variant === 'A') {
    return `${hud(state, variant)}<path d="M0 19H160" stroke="${COLORS.panel}"/>
      <rect x="3" y="3" width="154" height="122" rx="8" fill="none" stroke="${tone}" stroke-width="2"/>
      ${icon(state.icon, 25, 45, 42, tone)}
      <path d="M80 34v64" stroke="${COLORS.panel}"/>
      <text x="117" y="59" text-anchor="middle" fill="${tone}" font-size="${state.label.length > 10 ? 10 : 12}" font-weight="700">${escapeHtml(state.label)}</text>
      ${state.hint ? `<text x="117" y="76" text-anchor="middle" fill="${COLORS.muted}" font-size="6.5">${escapeHtml(state.hint)}</text>` : ''}`;
  }
  if (variant === 'B') {
    return `<rect width="25" height="128" fill="${COLORS.panel}"/>${hud(state, variant)}
      <path d="M35 18h113" stroke="${tone}" stroke-width="3"/>
      ${icon(state.icon, 75, 35, 34, tone)}
      <text x="92" y="86" text-anchor="middle" fill="${tone}" font-size="${state.label.length > 11 ? 10 : 12}" font-weight="700">${escapeHtml(state.label)}</text>
      ${state.hint ? `<text x="92" y="103" text-anchor="middle" fill="${COLORS.muted}" font-size="6.5">${escapeHtml(state.hint)}</text>` : ''}`;
  }
  return `${hud(state, variant)}
    <rect x="2" y="2" width="156" height="124" rx="9" fill="none" stroke="${tone}" stroke-width="3"/>
    ${icon(state.icon, 65, 31, 30, tone)}
    <text x="80" y="86" text-anchor="middle" fill="${tone}" font-size="${state.label.length > 11 ? 10 : 12}" font-weight="700">${escapeHtml(state.label)}</text>
    ${state.hint ? `<text x="80" y="103" text-anchor="middle" fill="${COLORS.muted}" font-size="6.5">${escapeHtml(state.hint)}</text>` : ''}`;
}

function welcomeMarkup(state, variant) {
  const tone = COLORS.accent;
  if (variant === 'A') {
    return `${hud(state, variant)}<path d="M0 19H160" stroke="${COLORS.panel}"/>
      ${icon('link', 22, 47, 38, tone)}
      <text x="112" y="55" text-anchor="middle" fill="${COLORS.ink}" font-size="10" font-weight="700">${state.ip}</text>
      <text x="112" y="74" text-anchor="middle" fill="${COLORS.muted}" font-size="7">${state.hint}</text>
      <text x="112" y="94" text-anchor="middle" fill="${tone}" font-size="5.5" letter-spacing=".8">OPEN IN BROWSER</text>`;
  }
  if (variant === 'B') {
    return `<rect width="25" height="128" fill="${COLORS.panel}"/>${hud(state, variant)}
      ${icon('link', 77, 27, 30, tone)}
      <text x="93" y="76" text-anchor="middle" fill="${COLORS.ink}" font-size="10" font-weight="700">${state.ip}</text>
      <text x="93" y="94" text-anchor="middle" fill="${COLORS.muted}" font-size="7">${state.hint}</text>`;
  }
  return `${hud(state, variant)}<rect x="2" y="2" width="156" height="124" rx="9" fill="none" stroke="${tone}" stroke-width="3"/>
    ${icon('link', 67, 28, 26, tone)}
    <text x="80" y="72" text-anchor="middle" fill="${COLORS.ink}" font-size="10" font-weight="700">${state.ip}</text>
    <text x="80" y="91" text-anchor="middle" fill="${COLORS.muted}" font-size="7">${state.hint}</text>`;
}

function readingMarkup(state, variant) {
  const tone = COLORS.ok;
  if (variant === 'A') {
    return `${hud(state, variant)}<path d="M0 19H160" stroke="${COLORS.panel}"/>
      ${icon('check', 18, 46, 34, tone)}
      <text x="108" y="61" text-anchor="middle" fill="${COLORS.ink}" font-size="25" font-weight="700">${state.value}</text>
      <text x="108" y="78" text-anchor="middle" fill="${tone}" font-size="7">${state.label}</text>
      <text x="108" y="94" text-anchor="middle" fill="${COLORS.muted}" font-size="6">${state.hint}</text>`;
  }
  if (variant === 'B') {
    return `<rect width="25" height="128" fill="${COLORS.panel}"/>${hud(state, variant)}
      <text x="92" y="62" text-anchor="middle" fill="${COLORS.ink}" font-size="30" font-weight="700">${state.value}</text>
      <text x="92" y="80" text-anchor="middle" fill="${tone}" font-size="7">${state.label}</text>
      <text x="92" y="97" text-anchor="middle" fill="${COLORS.muted}" font-size="6">${state.hint}</text>`;
  }
  return `${hud(state, variant)}<rect x="2" y="2" width="156" height="124" rx="9" fill="none" stroke="${tone}" stroke-width="3"/>
    <text x="80" y="64" text-anchor="middle" fill="${COLORS.ink}" font-size="31" font-weight="700">${state.value}</text>
    <text x="80" y="84" text-anchor="middle" fill="${tone}" font-size="7">${state.label}</text>
    <text x="80" y="101" text-anchor="middle" fill="${COLORS.muted}" font-size="6">${state.hint}</text>`;
}

function estopMarkup(state, variant) {
  const tone = COLORS.bad;
  if (variant === 'A') {
    return `<rect width="160" height="128" fill="${COLORS.stop}"/>
      <rect x="3" y="3" width="154" height="122" rx="8" fill="none" stroke="${tone}" stroke-width="3"/>
      ${icon('stop', 27, 43, 40, tone)}
      <text x="116" y="61" text-anchor="middle" fill="${COLORS.ink}" font-size="16" font-weight="800">E-STOP</text>
      <text x="116" y="80" text-anchor="middle" fill="${COLORS.ink}" font-size="7">Motors off</text>`;
  }
  if (variant === 'B') {
    return `<rect width="160" height="128" fill="${COLORS.stop}"/><rect width="25" height="128" fill="#4f0619"/>
      <path d="M35 17h113" stroke="${tone}" stroke-width="4"/>
      ${icon('stop', 77, 31, 30, tone)}
      <text x="92" y="86" text-anchor="middle" fill="${COLORS.ink}" font-size="16" font-weight="800">E-STOP</text>
      <text x="92" y="103" text-anchor="middle" fill="${COLORS.ink}" font-size="7">Motors off</text>`;
  }
  return `<rect width="160" height="128" fill="${COLORS.stop}"/><rect x="2" y="2" width="156" height="124" rx="9" fill="none" stroke="${tone}" stroke-width="4"/>
    ${icon('stop', 67, 25, 26, tone)}
    <text x="80" y="79" text-anchor="middle" fill="${COLORS.ink}" font-size="17" font-weight="800">E-STOP</text>
    <text x="80" y="99" text-anchor="middle" fill="${COLORS.ink}" font-size="7">Motors off</text>`;
}

function screenMarkup(state, variant=app.variant) {
  const label = `${state.title}: ${state.description}`;
  let content = '';
  if (state.kind === 'air') content = airMarkup(state, variant);
  else if (state.kind === 'message') content = messageMarkup(state, variant);
  else if (state.kind === 'welcome') content = welcomeMarkup(state, variant);
  else if (state.kind === 'reading') content = readingMarkup(state, variant);
  else content = estopMarkup(state, variant);
  const background = state.kind === 'estop' ? COLORS.stop : COLORS.bg;
  return `<div class="screen-bezel"><svg class="screen-canvas" viewBox="0 0 160 128" role="img" aria-label="${escapeHtml(label)}" preserveAspectRatio="xMidYMid meet">
    <rect width="160" height="128" fill="${background}"/>
    <path d="M-10 31C28 3 78 9 112-8M79 138c24-34 66-55 96-39" fill="none" stroke="#f0cbff" stroke-opacity=".035"/>
    ${content}
  </svg></div>`;
}

function currentState() { return STATES[app.selected]; }

function renderFocus() {
  const state = currentState();
  $('#focus-heading').textContent = state.title;
  $('#focus-description').textContent = state.description;
  $('#focus-index').textContent = `${String(app.selected + 1).padStart(2, '0')} / ${STATES.length}`;
  $('#focus-group').textContent = GROUPS[state.group];
  $('#focus-tone').textContent = ({ok:'Mint / Ready', warn:'Amber / Attention', bad:'Pink / Fault', accent:'Lavender / Active', muted:'Muted / Waiting'})[state.tone];
  $('#focus-source').textContent = state.source;
  $('#focus-screen').innerHTML = screenMarkup(state);
}

function cardMarkup(state, index) {
  const tone = toneColor(state.tone);
  return `<button class="state-card" type="button" data-state-index="${index}" aria-pressed="${index === app.selected}" aria-label="ขยายสถานะ ${escapeHtml(state.title)}">
    <div class="state-card-screen">${screenMarkup(state)}</div>
    <span class="state-card-copy">
      <span class="state-number">${String(index + 1).padStart(2, '0')}</span>
      <span><strong>${escapeHtml(state.title)}</strong><small>${escapeHtml(GROUPS[state.group])}</small></span>
      <i class="tone-dot" style="--tone:${tone}" aria-hidden="true"></i>
    </span>
  </button>`;
}

function renderGallery() {
  const visible = STATES.map((state, index) => ({state, index})).filter(item => app.filter === 'all' || item.state.group === app.filter);
  $('#visible-count').textContent = visible.length;
  $('#state-gallery').innerHTML = visible.length ? visible.map(item => cardMarkup(item.state, item.index)).join('') : '<p class="empty-state">ไม่พบสถานะในกลุ่มนี้</p>';
  document.querySelectorAll('[data-state-index]').forEach(button => button.addEventListener('click', () => {
    app.selected = Number(button.dataset.stateIndex);
    renderFocus();
    renderGallery();
    $('.focus-stage').scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block:'center'});
  }));
}

function renderVariant() {
  const item = VARIANTS.find(variant => variant.id === app.variant);
  $('#variant-label').textContent = `${item.id} · ${item.name}`;
  document.body.dataset.variant = app.variant;
  renderFocus();
  renderGallery();
}

function setVariant(direction) {
  const current = VARIANTS.findIndex(item => item.id === app.variant);
  app.variant = VARIANTS[(current + direction + VARIANTS.length) % VARIANTS.length].id;
  const url = new URL(location.href);
  url.searchParams.set('variant', app.variant);
  history.replaceState({}, '', url);
  renderVariant();
}

document.querySelectorAll('[data-filter]').forEach(button => button.addEventListener('click', () => {
  app.filter = button.dataset.filter;
  document.querySelectorAll('[data-filter]').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
  renderGallery();
}));

$('#previous-state').addEventListener('click', () => { app.selected = (app.selected - 1 + STATES.length) % STATES.length; renderFocus(); renderGallery(); });
$('#next-state').addEventListener('click', () => { app.selected = (app.selected + 1) % STATES.length; renderFocus(); renderGallery(); });
$('#previous-variant').addEventListener('click', () => setVariant(-1));
$('#next-variant').addEventListener('click', () => setVariant(1));
document.addEventListener('keydown', event => {
  if (['INPUT','TEXTAREA','SELECT'].includes(event.target.tagName) || event.target.isContentEditable) return;
  if (event.key === 'ArrowLeft') setVariant(-1);
  if (event.key === 'ArrowRight') setVariant(1);
});

renderVariant();
