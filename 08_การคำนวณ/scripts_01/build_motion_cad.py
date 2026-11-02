"""Render orthographic CAD views for the motion sprite; retain assembly millimetres.
Run: python3 build_motion_cad.py /path/Assam3.stl
Uses orthographic projection and a depth buffer (visualisation, not collision/CG).
"""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '08_การคำนวณ/scripts_22'))
from build_assam_sections import load_stl


def render(v, matrix, destination):
    projected = v @ matrix.T
    points = projected[:, :, :2]
    bounds = np.array([points.reshape(-1, 2).min(0), points.reshape(-1, 2).max(0)])
    normals = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    normals /= np.maximum(lengths[:, None], 1e-12)
    light = np.array([-.35, -.4, .85]); light /= np.linalg.norm(light)
    shade = .60 + .40 * np.maximum(0, normals @ light)
    colors = np.tile([.82, .90, .86], (len(v), 1)) * shade[:, None]
    # Colour identifies wheel-zone geometry for readability, not CAD materials.
    centres = v.mean(1)
    tyres = (np.abs(centres[:, 0] - 37.1) < 50) & ((centres[:, 1] < -85) | (centres[:, 1] > 110))
    colors[tyres] = np.array([.28, .36, .40]) * shade[tyres, None]
    a, b = points[:, 1] - points[:, 0], points[:, 2] - points[:, 0]
    area = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    visible = (np.abs(area) > 1e-7) & (normals @ matrix[2] > 1e-7)
    # Rasterise once with a depth buffer, then animate one lightweight image.
    size = bounds[1] - bounds[0]
    width = 1200
    height = round(width * size[1] / size[0])
    screen = points.copy()
    screen[:, :, 0] = (points[:, :, 0] - bounds[0, 0]) / size[0] * width
    screen[:, :, 1] = (bounds[1, 1] - points[:, :, 1]) / size[1] * height
    depth = np.full((height, width), -np.inf)
    pixels = np.zeros((height, width, 4), dtype=np.uint8)
    for i in np.flatnonzero(visible):
        triangle = screen[i]
        xmin, ymin = np.maximum(0, np.floor(triangle.min(0)).astype(int))
        xmax, ymax = np.minimum([width - 1, height - 1], np.ceil(triangle.max(0)).astype(int))
        if xmin > xmax or ymin > ymax:
            continue
        yy, xx = np.mgrid[ymin:ymax + 1, xmin:xmax + 1]
        a, b, c = triangle
        denominator = (b[1]-c[1])*(a[0]-c[0]) + (c[0]-b[0])*(a[1]-c[1])
        if abs(denominator) < 1e-10:
            continue
        u = ((b[1]-c[1])*(xx+.5-c[0]) + (c[0]-b[0])*(yy+.5-c[1])) / denominator
        w = ((c[1]-a[1])*(xx+.5-c[0]) + (a[0]-c[0])*(yy+.5-c[1])) / denominator
        t = 1-u-w
        z = u*projected[i,0,2] + w*projected[i,1,2] + t*projected[i,2,2]
        patch = depth[ymin:ymax+1, xmin:xmax+1]
        mask = (u >= -1e-9) & (w >= -1e-9) & (t >= -1e-9) & (z > patch)
        patch[mask] = z[mask]
        rgba = np.append(np.round(colors[i]*255), 255).astype(np.uint8)
        pixels[ymin:ymax+1, xmin:xmax+1][mask] = rgba
    Image.fromarray(pixels).save(destination)
    return np.round(bounds, 5).tolist()


def main():
    v, data = load_stl(sys.argv[1])
    asset_dir = ROOT / 'motion-simulator/assets'
    top = render(v, np.eye(3), asset_dir / 'motion-assam3-top.png')
    # Orthographic camera basis: view from above and from the +x/+y corner.
    camera = np.array([1., 1., 1.5]); camera /= np.linalg.norm(camera)
    horizontal = np.cross([0., 0., 1.], camera); horizontal /= np.linalg.norm(horizontal)
    vertical = np.cross(camera, horizontal)
    render(v, np.array([horizontal, vertical, camera]), asset_dir / 'motion-assam3-iso.png')
    parts = json.loads((asset_dir / 'robot-parts.json').read_text())
    wheels = sorted([p['com_mm'][:2] for p in parts if p['cat'] == 'tyre'], key=lambda p: p[1])
    if len(wheels) != 2:
        raise ValueError('Expected two driven wheels in the registered component table')
    # Existing component centroids are rounded to 0.01 mm; axle datum is approximate.
    axle = np.round(np.mean(wheels, axis=0), 6).tolist()
    metadata = {'source': 'Assam3.stl', 'sha256': hashlib.sha256(data).hexdigest(),
                'triangleCount': len(v), 'units': 'mm', 'forwardAxis': '+x',
                'topBoundsMm': top, 'axleMidpointMm': axle, 'wheelCentresMm': wheels,
                'axleSource': 'robot-parts.json tyre centroids; rounded 0.01 mm',
                'topImage': 'motion-assam3-top.png', 'referenceImage': 'motion-assam3-iso.png'}
    (asset_dir / 'motion-assam3.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(metadata, ensure_ascii=False))


if __name__ == '__main__':
    main()
