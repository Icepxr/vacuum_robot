"""Volume centroid of binary STL, in the STL's own coordinate frame (assumed mm).

This is a homogeneous-solid centroid, NOT the assembled robot's mass centre.
No material density, infill, component masses or assembly transforms are inferred.
"""
import collections
import json
import math
import pathlib
import struct

ROOT = pathlib.Path(__file__).resolve().parents[1]


def analyze(path):
    data = path.read_bytes()
    count = struct.unpack_from('<I', data, 80)[0]
    if len(data) != 84 + count * 50:
        raise ValueError('Expected binary STL with standard 50-byte facets')
    triangles = []
    for i in range(count):
        numbers = struct.unpack_from('<9f', data, 84 + i * 50 + 12)
        triangles.append([numbers[j:j + 3] for j in (0, 3, 6)])
    vertices = [v for t in triangles for v in t]
    lower = [min(v[a] for v in vertices) for a in range(3)]
    upper = [max(v[a] for v in vertices) for a in range(3)]
    ref = [(lower[a] + upper[a]) / 2 for a in range(3)]
    volumes, moments = [], [[], [], []]
    edges = collections.Counter()
    orientations = collections.Counter()
    degenerate = 0
    for triangle in triangles:
        a, b, c = [tuple(v[k] - ref[k] for k in range(3)) for v in triangle]
        cross = (b[1]*c[2]-b[2]*c[1], b[2]*c[0]-b[0]*c[2], b[0]*c[1]-b[1]*c[0])
        volume = sum(a[k]*cross[k] for k in range(3)) / 6
        volumes.append(volume)
        for k in range(3):
            moments[k].append(volume * (a[k] + b[k] + c[k]) / 4)
        ids = [tuple(round(x, 4) for x in v) for v in triangle]
        if len(set(ids)) < 3:
            degenerate += 1
            continue  # collapsed zero-size facets must not contribute topology edges
        for u, v in zip(ids, ids[1:] + ids[:1]):
            edge = tuple(sorted((u, v)))
            edges[edge] += 1
            orientations[edge] += 1 if u < v else -1
    signed_volume = math.fsum(volumes)
    if abs(signed_volume) < 1e-9:
        raise ValueError('Zero signed volume')
    centroid = [ref[k] + math.fsum(moments[k]) / signed_volume for k in range(3)]
    edge_errors = sum(n != 2 for n in edges.values())
    winding_errors = sum(n != 0 for n in orientations.values())
    return {
        'file': str(path.relative_to(ROOT)), 'coordinate_frame': 'own STL origin; assumed mm',
        'triangles': count, 'bounds_mm': [lower, upper],
        'size_mm': [upper[k]-lower[k] for k in range(3)],
        'signed_volume_mm3': signed_volume,
        'homogeneous_volume_centroid_mm': centroid,
        'centroid_relative_to_bounds_min_mm': [centroid[k]-lower[k] for k in range(3)],
        'topology_check_vertex_quantization_mm': 0.0001,
        'edges_not_shared_by_two_triangles': edge_errors,
        'edges_with_unbalanced_orientation': winding_errors,
        'collapsed_facets_after_quantization': degenerate,
        'watertight_oriented_edge_check_passed': edge_errors == winding_errors == 0,
        'limitation': 'Not robot CG; requires assembly transforms and actual component masses.',
    }


if __name__ == '__main__':
    results = [analyze(ROOT / '05_CAD' / 'ARIA_001' / name) for name in ('Robot_lowerpart.stl', 'Robot_upperpart.stl')]
    output = ROOT / '04_การวิเคราะห์โครงสร้าง' / 'cad_centroid_results.json'
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(results, ensure_ascii=False, indent=2))
