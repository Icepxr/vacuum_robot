"""Orthographic views of the user's original STL, with unmodified CAD metadata.

Render the actual triangle mesh. Bounding boxes and solid centroids come from
scripts_24/arm_parts_volumes.json; this is not a new measured mass distribution.
"""
import json
from pathlib import Path
import struct
import hashlib
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path('/Users/daiyazwaehama/Downloads/arm assembly.stl')
OUT = ROOT / 'motion-simulator/assets'
data = SOURCE.read_bytes()
count = struct.unpack_from('<I', data, 80)[0]
assert len(data) == 84 + count * 50
dt = np.dtype([('normal', '<f4', (3,)), ('vertices', '<f4', (3, 3)), ('attr', '<u2')])
facets = np.frombuffer(data, dtype=dt, offset=84, count=count)
tri = facets['vertices'].astype(np.float64)
cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
norm = cross / np.maximum(np.linalg.norm(cross, axis=1)[:, None], 1e-20)
views = {}
for name, horizontal, depth in [('front', 0, 2), ('side', 2, 0)]:
    lo = tri[:, :, horizontal].min() - 8
    hi = tri[:, :, horizontal].max() + 8
    bottom, top, scale = -8., float(tri[:, :, 1].max() + 8), 3.
    width, height = int(np.ceil((hi-lo)*scale)), int(np.ceil((top-bottom)*scale))
    image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    points = np.stack([(tri[:, :, horizontal] - lo)*scale, (top-tri[:, :, 1])*scale], axis=2)
    shade = np.clip(0.33 + 0.55 * np.abs(norm[:, depth]) + 0.12 * norm[:, 1], 0, 1)
    for j in np.argsort(tri[:, :, depth].mean(axis=1), kind='stable'):
        s = float(shade[j])
        rgb = tuple(int(a + s*b) for a, b in [(83, 115), (99, 110), (115, 95)])
        draw.polygon([tuple(v) for v in points[j]], fill=(*rgb, 255))
    filename = f'cg-cad-{name}.png'
    image.save(OUT / filename)
    views[name] = dict(image=filename, horizontalAxis='x' if horizontal == 0 else 'z',
                       left=float(lo), right=float(lo+width/scale), bottom=bottom,
                       top=top, width=width, height=height, pxPerMm=scale)
parts = json.loads((ROOT/'08_การคำนวณ/scripts_24/arm_parts_volumes.json').read_text())
payload = dict(source=str(SOURCE), sha256=hashlib.sha256(data).hexdigest(), triangles=count,
               metadataSource='08_การคำนวณ/scripts_24/arm_parts_volumes.json',
               referenceThetaDeg=67.11545323006513, views=views, parts=parts,
               note='Original STL views; box centre != homogeneous-solid centroid != measured component CG. Coordinates assumed mm.')
(OUT/'cg-cad-source.json').write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')))
print(json.dumps(dict(triangles=count, parts=len(parts), views=views), ensure_ascii=False))
