"""Export reproducible air-path sections from the user's binary Assam3 STL.

Coordinates and units are retained: x longitudinal, y transverse, z up, mm.
Only triangle/plane intersections are drawn. No CFD or mesh repair is performed.
Run: python3 build_assam_sections.py /path/to/Assam3.stl [output.json]
"""
import hashlib
import json
from pathlib import Path
import struct
import sys
from collections import defaultdict

import numpy as np


def load_stl(path):
    data = Path(path).read_bytes()
    count = struct.unpack_from('<I', data, 80)[0]
    if len(data) != 84 + 50 * count:
        raise ValueError('Expected a binary STL with a complete triangle table')
    dtype = np.dtype([('normal', '<f4', (3,)), ('v', '<f4', (3, 3)), ('attr', '<u2')])
    return np.frombuffer(data, dtype=dtype, count=count, offset=84)['v'].astype(float), data


def section_segments(triangles, axis, position):
    distance = triangles[:, :, axis] - position
    selected = triangles[(distance.min(1) <= 0) & (distance.max(1) >= 0)]
    axes = [a for a in range(3) if a != axis]
    segments = []
    for triangle in selected:
        d = triangle[:, axis] - position
        if np.all(np.abs(d) < 1e-8):
            continue  # Coplanar facets are not a unique section boundary.
        points = []
        for i, j in [(0, 1), (1, 2), (2, 0)]:
            if abs(d[i]) < 1e-8:
                points.append(triangle[i, axes])
            if d[i] * d[j] < 0:
                t = -d[i] / (d[j] - d[i])
                points.append((triangle[i] + t * (triangle[j] - triangle[i]))[axes])
        points = np.unique(np.round(points, 6), axis=0)
        if len(points) == 2 and np.linalg.norm(points[1] - points[0]) > 1e-5:
            segments.append(points)
    return np.asarray(segments)


def polylines(segments):
    # Join only shared endpoints, quantized to 0.0001 mm; simplify straight runs.
    edges = set()
    adjacency = defaultdict(list)
    for segment in segments:
        a, b = [tuple(np.round(point * 10000).astype(int)) for point in segment]
        if a != b:
            edges.add(tuple(sorted([a, b])))
    for a, b in sorted(edges):
        adjacency[a].append(b)
        adjacency[b].append(a)
    remaining = set(edges)
    result = []
    starts = sorted(adjacency, key=lambda a: (len(adjacency[a]) == 2, a))
    for start in starts:
        for neighbor in sorted(adjacency[start]):
            edge = tuple(sorted([start, neighbor]))
            if edge not in remaining:
                continue
            line = [start, neighbor]
            remaining.remove(edge)
            current = neighbor
            while len(adjacency[current]) == 2:
                choices = [p for p in adjacency[current] if tuple(sorted([current, p])) in remaining]
                if not choices:
                    break
                nxt = choices[0]
                remaining.remove(tuple(sorted([current, nxt])))
                line.append(nxt)
                current = nxt
                if current == start:
                    break
            pts = np.array(line, dtype=float) / 10000
            keep = [pts[0]]
            for i in range(1, len(pts) - 1):
                a, b = pts[i] - keep[-1], pts[i + 1] - pts[i]
                area = abs(a[0] * b[1] - a[1] * b[0])
                if area > .01 * max(np.linalg.norm(a + b), 1e-8) or np.dot(a, b) < 0:
                    keep.append(pts[i])
            keep.append(pts[-1])
            result.append(np.round(keep, 3).tolist())
    return result


def make_section(v, axis, position):
    return {'axis': axis, 'positionMm': position,
            'axes': [[1, 2], [0, 2], [0, 1]][axis],
            'contours': polylines(section_segments(v, axis, position))}


def ray_hits(v, axis, point):
    """Intersect an axis-parallel line with facets, using projected barycentrics."""
    axes = [a for a in range(3) if a != axis]
    a = v[:, 0, axes]
    b, c = v[:, 1, axes] - a, v[:, 2, axes] - a
    d = np.asarray(point) - a
    det = b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0]
    valid = np.abs(det) > 1e-10
    t = np.zeros(len(v)); u = np.zeros(len(v))
    t[valid] = (d[valid, 0] * c[valid, 1] - d[valid, 1] * c[valid, 0]) / det[valid]
    u[valid] = (b[valid, 0] * d[valid, 1] - b[valid, 1] * d[valid, 0]) / det[valid]
    valid &= (t >= -1e-7) & (u >= -1e-7) & (t + u <= 1 + 1e-7)
    z = v[:, 0, axis] + t * (v[:, 1, axis] - v[:, 0, axis]) + u * (v[:, 2, axis] - v[:, 0, axis])
    return np.unique(np.round(z[valid], 5))


def enclosing(hits, coordinate):
    return float(hits[hits < coordinate].max()), float(hits[hits > coordinate].min())


def main():
    source = Path(sys.argv[1])
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / 'motion-simulator/assets/airpath-assam3.json'
    v, data = load_stl(source)
    bounds = np.array([v.reshape(-1, 3).min(0), v.reshape(-1, 3).max(0)])
    floor = float(bounds[0, 2])
    # Section/ray inspection documented in file 22 §22.12. Nominal approximations
    # (effective channel length, inlet footprint, brush and ramp) are kept explicit.
    ch_y = enclosing(ray_hits(v, 1, [110, 65]), 15.4)
    ch_z = enclosing(ray_hits(v, 2, [110, 15.4]), 65)
    bin_y = enclosing(ray_hits(v, 1, [-30, 65]), 15.4)
    bin_floor = enclosing(ray_hits(v, 2, [-30, 15.4]), 65)[0]
    hole_y = enclosing(ray_hits(v, 1, [0, 95.5]), 15.4)
    front = float(ray_hits(v, 2, [225, 15.4]).min())
    rear = float(ray_hits(v, 2, [270, 15.4]).min())
    transition = enclosing(ray_hits(v, 2, [210, 15.4]), 65)[0]
    profile = {'edgeFrontMm': round(front - floor, 2), 'edgeRearMm': round(rear - floor, 2),
               'chWidMm': round(ch_y[1] - ch_y[0], 2), 'chHgtMm': round(ch_z[1] - ch_z[0], 2), 'chLenMm': 165,
               'bayWidMm': round(bin_y[1] - bin_y[0], 2), 'bayHgtMm': round(ch_z[1] - bin_floor, 2),
               'holeDiaMm': round(hole_y[1] - hole_y[0], 2)}
    debris = {'stepMm': round(ch_z[0] - transition, 2), 'rampDeg': 20, 'brushDiaMm': 41}
    # A schematic streamline through sampled voids, not a solved flow trajectory.
    path = [[248, 15.4, 13], [242, 15.4, 32], [215, 15.4, 36],
            [190, 15.4, 51], [175, 15.4, 62], [45, 15.4, 62],
            [15, 15.4, 65], [0, 15.4, 80], [0, 15.4, 105], [0, 15.4, 125]]
    def projected(axes):
        return [[p[axes[0]], p[axes[1]]] for p in path]
    payload = {
        'source': 'Assam3.stl · หน่วย mm · พิกัด assembly เดิม · 4 ต.ค. 2026',
        'sha256': hashlib.sha256(data).hexdigest(), 'triangleCount': len(v),
        'boundsMm': np.round(bounds, 5).tolist(), 'floorZ': floor,
        'profile': profile, 'debrisProfile': debris,
        'sampleCoordinatesMm': {'channelY': ch_y, 'channelZ': ch_z, 'binY': bin_y,
                                'binFloorZ': bin_floor, 'holeY': hole_y, 'frontZ': front,
                                'rearZ': rear, 'transitionZ': transition},
        'measurements': [
            {'name': 'ช่องตรง กว้าง', 'old': 25, 'latest': profile['chWidMm'], 'unit': 'mm', 'status': 'CAD: x=110, z=65'},
            {'name': 'ช่องตรง สูง', 'old': 50, 'latest': profile['chHgtMm'], 'unit': 'mm', 'status': 'CAD: x=110, y=15.4'},
            {'name': 'ช่องตรง ยาวเชิงแบบจำลอง', 'old': 165, 'latest': profile['chLenMm'], 'unit': 'mm', 'status': 'ประมาณการเดิม; รวมช่วงรอยต่อ'},
            {'name': 'ถัง กว้างที่หน้าตัดอ้างอิง', 'old': 84.9, 'latest': profile['bayWidMm'], 'unit': 'mm', 'status': 'CAD: x=−30, z=65; มีถังสอดภายใน'},
            {'name': 'ถัง สูงที่หน้าตัดอ้างอิง', 'old': 50, 'latest': profile['bayHgtMm'], 'unit': 'mm', 'status': 'CAD: พื้นถังถึงหลังคา; ไม่ใช่พื้นที่คงที่ทั้งถัง'},
            {'name': 'รูขึ้น blower', 'old': 79.9, 'latest': profile['holeDiaMm'], 'unit': 'mm', 'status': 'CAD: x=0, z=95.5; เส้นผ่านศูนย์กลางที่แนวตัด'},
            {'name': 'ขั้นอ้างอิงเข้าช่องตรง', 'old': 15, 'latest': debris['stepMm'], 'unit': 'mm', 'status': 'CAD: z พื้นช่อง − z ที่ x=210; ช่วงรอยต่อโค้ง'},
            {'name': 'ขอบหน้า / ขอบหลังถึงพื้น CAD', 'old': '8.2 / 27.2', 'latest': f"{profile['edgeFrontMm']} / {profile['edgeRearMm']}", 'unit': 'mm', 'status': 'ประมาณการจากล้อ CAD; ต้องวัดตัวจริง'},
        ],
        'side': make_section(v, 1, 15.4), 'top': make_section(v, 2, 65),
        'cross': {
            'channel': {'title': 'ช่องตรง · x = 110 mm', 'region': 2, **make_section(v, 0, 110)},
            'inlet': {'title': 'ช่องแปรง · x = 245 mm', 'region': 0, **make_section(v, 0, 245)},
            'bin': {'title': 'ถังขยะ · x = −30 mm', 'region': 3, **make_section(v, 0, -30)},
            'hole': {'title': 'รูขึ้น blower · z = 95.5 mm', 'region': 4, **make_section(v, 2, 95.5)},
        },
        'paths': {
            'side': {'pts': projected([0, 2]), 'seg': [0, 1, 1, 1, 2, 2, 3, 4, 4],
                     'boxDrop': [[207, 30], [220, 31]], 'chDrop': [[70, 46], [175, 47]],
                     'binDrop': [[-32, 51], [17, 53]], 'extent': [-65, 290, 3, 167]},
            'top': {'pts': projected([0, 1]), 'seg': [0, 1, 1, 1, 2, 2, 3, 4, 4],
                    'boxDrop': [[207, 4], [220, 26]], 'chDrop': [[70, 7], [175, 23]],
                    'binDrop': [[-32, -15], [17, 40]], 'extent': [-65, 290, -140, 165]},
        },
        'path3dMm': path,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')) + '\n')
    print(f'{output}: {len(v):,} triangles, {output.stat().st_size:,} bytes')


if __name__ == '__main__':
    main()
