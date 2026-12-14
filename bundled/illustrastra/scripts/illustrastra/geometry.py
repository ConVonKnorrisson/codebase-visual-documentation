"""Polygon triangulation and topology diagnostics."""

from collections import Counter
from math import hypot

from .core import EPS, O, add, cross, dot, sub


def triangulate(vertices, face):
    """Ear clipping for simple planar outlines. Nonplanar quads split on 0–2."""
    if len(face) == 3:
        yield face
        return
    if len(face) == 4:
        a, b, c, d = (vertices[i] for i in face)
        if dot(cross(sub(b, a), sub(c, a)), cross(sub(c, a), sub(d, a))) >= 0:
            yield face[:3]
            yield (face[0], face[2], face[3])
            return
    normal = O
    for i, j in zip(face, face[1:] + face[:1]):
        normal = add(normal, cross(vertices[i], vertices[j]))
    k = max(range(3), key=lambda i: abs(normal[i]))
    if abs(normal[k]) < EPS:
        raise ValueError("Zero-area polygon. Check profile for crossings")
    u, v = (k + 1) % 3, (k + 2) % 3
    sign = 1 if normal[k] > 0 else -1
    xy = {i: (vertices[i][u], vertices[i][v]) for i in face}

    def area(i, j, l):
        x, y = xy[i]
        a, b = xy[j]
        c, d = xy[l]
        return sign * ((a - x) * (d - y) - (b - y) * (c - x))

    ids = list(face)
    while len(ids) > 3:
        for i, b in enumerate(ids):
            a, c = ids[i - 1], ids[(i + 1) % len(ids)]
            if area(a, b, c) <= EPS:
                continue
            if any(
                area(a, b, p) >= -EPS
                and area(b, c, p) >= -EPS
                and area(c, a, p) >= -EPS
                for p in ids
                if p not in (a, b, c)
            ):
                continue
            yield a, b, c
            ids.pop(i)
            break
        else:
            raise ValueError(
                "Cannot triangulate. Check for self-intersection or duplicates"
            )
    yield tuple(ids)


def triangles(mesh):
    for f in mesh.faces:
        yield from triangulate(mesh.vertices, f)


def audit(part):
    """Per-mesh counts. Assembly contacts remain independent."""
    report = []
    for m in part.meshes:
        edges = Counter((i, j) for f in m.faces for i, j in zip(f, f[1:] + f[:1]))
        pairs = {tuple(sorted(e)) for e in edges}
        counts = [edges[i, j] + edges[j, i] for i, j in pairs]
        bad = total = 0
        volume = 0.0
        for tri in triangles(m):
            a, b, c = (m.vertices[i] for i in tri)
            normal = cross(sub(b, a), sub(c, a))
            bad += hypot(*normal) < EPS
            total += 1
            volume += dot(a, normal) / 6
        report.append(
            {
                "name": m.name,
                "vertices": len(m.vertices),
                "triangles": total,
                "boundary": counts.count(1),
                "nonmanifold": sum(n > 2 for n in counts),
                "winding": sum(edges[i, j] == 2 or edges[j, i] == 2 for i, j in pairs),
                "degenerate": bad,
                "signed_volume": volume if all(n == 2 for n in counts) else None,
            }
        )
    return report
