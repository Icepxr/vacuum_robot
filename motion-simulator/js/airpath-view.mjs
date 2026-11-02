// Draw only exported STL sections. The dashed route is a 1D explanatory path.
const NS = 'http://www.w3.org/2000/svg';
const AXES = ['x', 'y', 'z'];
export function sectionCaption(data, view, cross) {
  const section = view === 'cross' ? data.cross[cross] : data[view];
  return `Assam3.stl · ${AXES[section.axis]} = ${section.positionMm} mm · แกนภาพ ${section.axes.map(a => AXES[a]).join(' / ')} · หน่วย mm${view === 'cross' ? ' · หน้าตัดคงที่ แสดงความเร็วเฉลี่ย ไม่เคลื่อนอนุภาค' : ' · เส้นประคือเส้นทางอธิบาย'} `;
}
export function buildAssamScene(svg, data, view, cross) {
  const section = view === 'cross' ? data.cross[cross] : data[view];
  const extent = view === 'cross' ? (cross === 'hole' ? [-65, 290, -140, 165] : [-140, 165, 3, 167]) : data.paths[view].extent;
  const [x0, x1, y0, y1] = extent, W = 1100, H = 520, pad = 42;
  const scale = Math.min((W - 2 * pad) / (x1 - x0), (H - 2 * pad) / (y1 - y0));
  const ox = (W - scale * (x1 - x0)) / 2, oy = (H - scale * (y1 - y0)) / 2;
  const mapX = x => ox + (x - x0) * scale, mapY = y => H - oy - (y - y0) * scale;
  function el(tag, attrs, parent = svg) {
    const node = document.createElementNS(NS, tag);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    parent.appendChild(node); return node;
  }
  function text(x, y, label, cls = 'air-zone-label', anchor = 'middle') {
    const node = el('text', {x: mapX(x), y: mapY(y), class: cls, 'text-anchor': anchor});
    node.textContent = label; return node;
  }
  function line(points, cls) {
    el('polyline', {points: points.map(([x,y]) => `${mapX(x)},${mapY(y)}`).join(' '), class: cls, fill: 'none'});
  }
  for (let x = Math.ceil(x0 / 50) * 50; x < x1; x += 50) {
    el('line', {x1:mapX(x),x2:mapX(x),y1:mapY(y0),y2:mapY(y1),stroke:'#24404d','stroke-width':.5});
    text(x,y0-8,String(x));
  }
  for (let y = Math.ceil(y0 / 50) * 50; y < y1; y += 50) {
    el('line', {x1:mapX(x0),x2:mapX(x1),y1:mapY(y),y2:mapY(y),stroke:'#24404d','stroke-width':.5});
    text(x0-5,y,String(y),'air-zone-label','end');
  }
  const names = section.axes.map(a => AXES[a]);
  text(x1,y0-8,`${names[0]} [mm]`,'air-zone-label','end');
  text(x0,y1+6,`${names[1]} [mm]`,'air-zone-label','start');
  for (const contour of section.contours) line(contour, 'cad-line');
  const labels = {};
  if (view === 'cross') {
    const coordinates = data.sampleCoordinatesMm;
    if (cross === 'channel' || cross === 'bin') {
      const [left,right] = coordinates[cross === 'channel' ? 'channelY' : 'binY'];
      const bottom = cross === 'channel' ? coordinates.channelZ[0] : coordinates.binFloorZ;
      const top = coordinates.channelZ[1];
      el('rect', {x:mapX(left),y:mapY(top),width:(right-left)*scale,height:(top-bottom)*scale,
        fill:'rgba(48,213,232,.13)',stroke:'#30d5e8','stroke-dasharray':'5 4'});
      text((left+right)/2,top+9,`${(right-left).toFixed(0)} × ${(top-bottom).toFixed(0)} mm${cross === 'bin' ? ' · อ้างอิง' : ''}`);
      text((left+right)/2,(top+bottom)/2+7,'⊗ ลมตั้งฉากกับภาพ');
      labels[section.region] = text((left+right)/2,(top+bottom)/2-6,'','air-speed-label');
    } else if (cross === 'hole') {
      const center = coordinates.holeY.reduce((a,b)=>a+b,0)/2;
      text(0,center+20,`รูขึ้น blower Ø${data.profile.holeDiaMm} mm`);
      text(0,center+5,'⊙ ลมขึ้นจากภาพ');
      labels[4] = text(0,center-10,'','air-speed-label');
    } else {
      text(15,136,'ช่องแปรง · ลมเข้าสู่กล่อง');
      labels[0] = text(15,116,'','air-speed-label');
    }
  } else {
    line(data.paths[view].pts,'flow-path');
    if (view === 'side') {
      line([[x0,data.floorZ],[x1,data.floorZ]],'floor-line');
      text(x0+4, data.floorZ+5,'พื้นอ้างอิง CAD','air-zone-label','start');
      // Icons only: these components are absent from the supplied STL.
      text(242,140,'◌ แปรง (สัญลักษณ์)');
      text(-2,140,'↑ blower (สัญลักษณ์)');
      text(110,88,'ช่องตรง'); text(-26,88,'ถัง');
    } else {
      text(240,-115,'ช่องแปรง / กล่อง'); text(110,43,'ช่องตรง'); text(-28,80,'ถัง');
      text(0,-40,'↑ รูขึ้น blower (ฉายจากชั้นบน)');
    }
    const positions = view === 'side' ? {0:[264,20],2:[110,77],3:[-26,64],4:[27,111]}
      : {0:[245,-90],2:[110,-12],3:[-26,63],4:[0,-56]};
    for (const [key,[x,y]] of Object.entries(positions)) labels[key] = text(x,y,'','air-speed-label');
  }
  return {mapX,mapY,labels,layerParticles:el('g',{})};
}
