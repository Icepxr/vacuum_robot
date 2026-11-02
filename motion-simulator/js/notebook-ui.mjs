// Presentation only: keep existing inputs, output nodes and calculation modules intact.
const panels = [...document.querySelectorAll('main[role="tabpanel"]')];
const tabButtons = [...document.querySelectorAll('[role="tab"][data-tab]')];
const titles = {
  motion: ['ระบบขับเคลื่อน', 'ความเร็วล้อ เส้นทาง และความละเอียดของ encoder'],
  air: ['ระบบทางลมและแรงดูด', 'สำรวจทางเดินฝุ่น จุดทำงาน และการสูญเสียแรงดัน'],
  power: ['ระบบพลังงาน', 'เปรียบเทียบโหลด กระแสสูงสุด และเวลาทำงาน'],
  lift: ['ระบบกล้องและเสายก', 'สำรวจท่าของแขน แรงบิด และแรงที่ข้อต่อ'],
  robot: ['หุ่นทั้งคันและจุด CoG', 'สำรวจการกระจายมวล ฐานรองรับ และการทรงตัว'],
  flow: ['ลำดับการทำงานของหุ่น', 'ใครทำอะไร ส่งอะไรต่อให้ใคร และขั้นไหนใช้จริงแล้ว'],
};

function make(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}

function organizeInputs(panel, key) {
  const aside = panel.querySelector('.controls-panel');
  const validations = [...aside.querySelectorAll('.validation')];
  aside.id = `${key}-inputs`;
  aside.tabIndex = -1;
  const groups = [[]];
  for (const child of [...aside.children]) {
    if (child.classList.contains('divider')) {
      child.remove();
      groups.push([]);
    } else groups.at(-1).push(child);
  }
  const header = make('div', 'controls-intro');
  const caption = make('div');
  caption.append(make('p', 'eyebrow', '01 / INPUT PARAMETERS'), make('h2', '', 'ตั้งค่าการคำนวณ'));
  header.append(caption);
  const reset = aside.querySelector('.panel-heading button');
  if (reset) header.append(reset);
  aside.prepend(header);
  groups.forEach((group, index) => {
    const heading = group.find(node => node.classList.contains('panel-heading'));
    if (!heading) return;
    const title = heading.querySelector('h2')?.textContent || `หมวด ${index + 1}`;
    const detail = make('details', 'input-group');
    detail.open = key === 'flow' ? (index === 0 || !window.matchMedia('(max-width: 900px)').matches)
      : !window.matchMedia('(max-width: 900px)').matches && (key === 'motion' || (key === 'robot' ? index === 1 : index === 0));
    const summary = make('summary');
    summary.append(make('span', 'group-index', String(index + 1).padStart(2, '0')), make('span', '', title));
    detail.append(summary);
    const body = make('div', 'input-group-body');
    const headingActions = [...heading.querySelectorAll('button')];
    if (headingActions.length) {
      const actions = make('div', 'input-group-actions');
      actions.append(...headingActions);
      body.append(actions);
    }
    for (const node of group) if (node !== heading) body.append(node);
    heading.remove();
    detail.append(body);
    aside.append(detail);
  });
  // Invalid inputs must remain visible even when a parameter group is closed.
  header.after(...validations);
}

function organizeMotionViews(workspace) {
  const geometry = workspace.querySelector('.geometry-panel');
  const simulation = workspace.querySelector('.simulation-panel');
  const selector = make('div', 'view-selector');
  selector.setAttribute('role', 'group');
  selector.setAttribute('aria-label', 'เลือกภาพจำลองการเคลื่อนที่');
  const views = [geometry, simulation];
  const buttons = ['เรขาคณิตและวงเลี้ยว', 'เส้นทางเคลื่อนที่'].map((text, index) => {
    const button = make('button', '', text);
    button.type = 'button';
    button.setAttribute('aria-controls', views[index].id);
    button.addEventListener('click', () => select(index));
    selector.append(button);
    return button;
  });
  function select(index) {
    views.forEach((view, i) => view.hidden = i !== index);
    buttons.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index)));
  }
  select(0);
  geometry.before(selector);
  document.getElementById('start').addEventListener('click', () => select(1));
}

function foldArticle(article, index) {
  const heading = article.querySelector('.panel-heading');
  const title = heading?.querySelector('h2')?.textContent || 'รายละเอียด';
  const equations = !!article.querySelector('.calc-steps, .formula-list');
  const kind = equations ? 'สูตรและการแทนค่า' : article.classList.contains('cad-panel') ? 'ข้อมูลอ้างอิง' : article.classList.contains('chart-panel') ? 'กราฟและรายละเอียด' : 'ตารางและการวิเคราะห์';
  const detail = make('details', 'notebook-entry');
  detail.open = equations;
  const summary = make('summary');
  summary.append(make('span', 'entry-index', String(index + 1).padStart(2, '0')), make('h3', '', title), make('span', 'entry-kind', kind));
  article.before(detail);
  const body = make('div', 'notebook-entry-body');
  detail.append(summary, body);
  body.append(article);
  // Keep buttons and live status in the content, outside the disclosure control.
  heading?.querySelector('div:first-child')?.remove();
  if (heading && !heading.children.length) heading.remove();
  article.classList.add('notebook-article');
  return detail;
}

for (const panel of panels) {
  const key = panel.id.replace('tab-', '');
  const workspace = panel.querySelector('.workspace');
  workspace.id = `${key}-workspace`;
  workspace.tabIndex = -1;
  organizeInputs(panel, key);

  const visual = workspace.querySelector('article');
  visual.id = `${key}-visual`;
  if (key === 'motion') workspace.querySelector('.simulation-panel').id = 'motion-path-view';
  const intro = make('div', 'workspace-intro');
  const caption = make('div');
  caption.append(make('p', 'eyebrow', '02 / SIMULATION & RESULTS'), make('h2', '', titles[key][0]), make('p', 'workspace-description', titles[key][1]));
  intro.append(caption, make('span', 'workspace-badge', key === 'flow' ? 'ผังจากโค้ดจริง' : 'แบบจำลอง'));
  workspace.prepend(intro);
  const metrics = workspace.querySelector(':scope > .result-grid');
  if (metrics) {
    const overview = make('div', 'simulation-overview');
    const visuals = make('div', 'visual-column');
    intro.after(overview);
    overview.append(visuals, metrics);
    visuals.append(visual);
    if (key === 'motion') visuals.append(workspace.querySelector('.simulation-panel'));
  }
  if (key === 'lift') {
    const comparison = make('div', 'lift-comparison');
    visual.before(comparison);
    comparison.append(visual, workspace.querySelector('.lift-annotation-panel'));
  }
  if (key === 'motion') organizeMotionViews(workspace);

  const book = make('section', 'calculation-book');
  book.id = `${key}-calculations`;
  book.tabIndex = -1;
  book.setAttribute('aria-label', 'สมุดคำนวณสำหรับตรวจด้วยมือ');
  const bookHeader = make('div', 'notebook-heading');
  const bookCaption = make('div');
  bookCaption.append(make('p', 'eyebrow', '03 / CALCULATION NOTEBOOK'), make('h2', '', 'สมุดคำนวณ'), make('p', '', 'สูตร การแทนค่า หน่วย และสมมติฐานเดิมครบทุกหัวข้อ'), make('p', 'math-scroll-hint', 'สมการยาวเลื่อนซ้าย–ขวาเพื่ออ่านได้'));
  const actions = make('div', 'notebook-actions');
  const expand = make('button', 'secondary-button', 'เปิดรายละเอียดทั้งหมด');
  const print = make('button', 'secondary-button print-button', 'พิมพ์ / บันทึก PDF');
  expand.type = print.type = 'button';
  actions.append(expand, print);
  bookHeader.append(bookCaption, actions);
  book.append(bookHeader);
  const articles = [...workspace.querySelectorAll('.formula-panel, .chart-panel, .conclusion-panel, .cad-panel')];
  // Put the full working before the supporting tables and charts.
  articles.sort((a, b) => Number(!!b.querySelector('.calc-steps, .formula-list')) - Number(!!a.querySelector('.calc-steps, .formula-list')));
  const entries = articles.map((article, index) => foldArticle(article, index));
  for (const entry of entries) book.append(entry);
  workspace.querySelectorAll(':scope > .lower-grid').forEach(grid => { if (!grid.children.length) grid.remove(); });
  workspace.append(book);
  const updateExpandLabel = () => expand.textContent = entries.every(entry => entry.open) ? 'ย่อรายละเอียด' : 'เปิดรายละเอียดทั้งหมด';
  entries.forEach(entry => entry.addEventListener('toggle', updateExpandLabel));
  expand.addEventListener('click', () => {
    const open = !entries.every(entry => entry.open);
    entries.forEach(entry => entry.open = open);
    updateExpandLabel();
  });
  print.addEventListener('click', () => window.print());
}

function activePanel() { return panels.find(panel => !panel.hidden); }
function syncNavigation() {
  const panel = activePanel();
  if (!panel) return;
  const key = panel.id.replace('tab-', '');
  document.getElementById('skip-workspace').href = `#${key}-workspace`;
  for (const [link, target] of [['jump-inputs', 'inputs'], ['jump-simulation', 'workspace'], ['jump-calculations', 'calculations']]) {
    document.getElementById(link).href = `#${key}-${target}`;
  }
  tabButtons.forEach(button => button.tabIndex = button.getAttribute('aria-selected') === 'true' ? 0 : -1);
}
new MutationObserver(syncNavigation).observe(document.querySelector('.tabs'), { attributes: true, subtree: true, attributeFilter: ['aria-selected'] });
syncNavigation();

// Follow the tab keyboard convention while delegating selection to the original app.
tabButtons.forEach((button, index) => button.addEventListener('keydown', event => {
  let target;
  if (event.key === 'ArrowRight') target = (index + 1) % tabButtons.length;
  if (event.key === 'ArrowLeft') target = (index - 1 + tabButtons.length) % tabButtons.length;
  if (event.key === 'Home') target = 0;
  if (event.key === 'End') target = tabButtons.length - 1;
  if (target === undefined) return;
  event.preventDefault();
  tabButtons[target].click();
  tabButtons[target].focus();
}));

let printState = [];
window.addEventListener('beforeprint', () => {
  if (printState.length) return;
  const panel = activePanel();
  if (!panel) return;
  printState = [...panel.querySelectorAll('details')].map(node => [node, node.open]);
  printState.forEach(([node]) => node.open = true);
});
window.addEventListener('afterprint', () => {
  printState.forEach(([node, open]) => node.open = open);
  printState = [];
});
