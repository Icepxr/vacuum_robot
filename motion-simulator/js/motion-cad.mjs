// Register the top-view sprite to the differential-drive axle, not the body centre.
export function cadSpriteRect(cad, pixelsPerMetre) {
  const [[xmin,ymin],[xmax,ymax]] = cad.topBoundsMm;
  const [axleX,axleY] = cad.axleMidpointMm;
  if (![xmin,ymin,xmax,ymax,axleX,axleY,pixelsPerMetre].every(Number.isFinite)
      || xmax <= xmin || ymax <= ymin || pixelsPerMetre <= 0) throw new Error('มิติภาพ CAD ไม่ถูกต้อง');
  const scale = pixelsPerMetre / 1000;
  return {x:(xmin-axleX)*scale, y:(axleY-ymax)*scale,
    width:(xmax-xmin)*scale, height:(ymax-ymin)*scale};
}
