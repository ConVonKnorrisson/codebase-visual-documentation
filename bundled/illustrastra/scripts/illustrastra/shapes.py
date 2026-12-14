"""Functions become edges, cross sections, open sheets or closed shells."""

from math import atan2, cos, degrees, dist, hypot, pi, sin, tau

from .core import (
    EPS,
    Frame,
    O,
    Seam,
    X,
    Y,
    Z,
    add,
    cross,
    dot,
    mesh,
    mix,
    mul,
    rotate,
    sub,
    unit,
    vec,
)

DEFAULT = "#80aab0"


def curve(fn, n=32, *, tol=None, depth=10):
    """Sample [0,1] including endpoints. Optionally refine by chord error."""
    if n < 1 or depth < 0 or (tol is not None and tol <= 0):
        raise ValueError("Check curve segments, depth and tolerance")
    out = [vec(fn(0))]

    def step(a, b, p, q, d):
        if tol is not None:
            m = (a + b) / 2
            r = vec(fn(m))
            if dist(r, mix(p, q, 0.5)) > tol:
                if d == 0:
                    raise ValueError(
                        "Curve refinement limit reached. Increase n or depth"
                    )
                step(a, m, p, r, d - 1)
                step(m, b, r, q, d - 1)
                return
        out.append(q)

    for i in range(n):
        step(i / n, (i + 1) / n, out[-1], vec(fn((i + 1) / n)), depth)
    return tuple(out)


def bezier(*controls, n=24, tol=None):
    if len(controls) < 2:
        raise ValueError("Provide two or more control points")

    def evaluate(t):
        p = list(map(vec, controls))
        while len(p) > 1:
            p = [mix(a, b, t) for a, b in zip(p, p[1:])]
        return p[0]

    return curve(evaluate, n, tol=tol)


def arc(r, start=0, stop=360, n=48, center=O):
    return curve(
        lambda t: add(vec(center), rotate((r, 0, 0), Z, start + (stop - start) * t)), n
    )


def chain(*edges):
    out = []
    for edge in edges:
        e = tuple(map(vec, edge))
        if not e or (out and dist(out[-1], e[0]) > EPS):
            raise ValueError("Chain endpoints must coincide")
        out.extend(e[1:] if out else e)
    return tuple(out)


def _ring(points):
    p = tuple(map(vec, points))
    if p and dist(p[0], p[-1]) < EPS:
        p = p[:-1]
    if len(p) < 3 or any(dist(a, b) < EPS for a, b in zip(p, p[1:] + p[:1])):
        raise ValueError(
            "Profile needs at least three vertices without zero-length edges"
        )
    return p


def resample(points, n, *, closed=False):
    """Equal arc-length spacing along the sampled polyline."""
    p = _ring(points) if closed else tuple(map(vec, points))
    if closed:
        p += p[:1]
    lengths = [dist(a, b) for a, b in zip(p, p[1:])]
    if n < (3 if closed else 2) or not lengths or min(lengths) < EPS:
        raise ValueError("Check sample count and remove duplicate points")
    step = sum(lengths) / (n if closed else n - 1)
    out, j, start = [], 0, 0.0
    for i in range(n):
        while j < len(lengths) - 1 and start + lengths[j] < i * step:
            start += lengths[j]
            j += 1
        out.append(mix(p[j], p[j + 1], (i * step - start) / lengths[j]))
    return tuple(out)


def circle(r, n=48):
    if r <= 0 or n < 3:
        raise ValueError("Circle needs a positive radius and at least three samples")
    return arc(r, n=n)[:-1]


def rectangle(w, d, radius=0, n=6):
    a, b, r = w / 2, d / 2, radius
    if min(a, b) <= 0 or r < 0 or r > min(a, b):
        raise ValueError("Check rectangle dimensions and corner radius")
    corners = ((a, b), (-a, b), (-a, -b), (a, -b))
    if not r:
        return tuple(map(vec, corners))
    out = []
    for i, (x, y) in enumerate(corners):
        for p in arc(r, i * 90, (i + 1) * 90, n, (x * (1 - r / a), y * (1 - r / b))):
            if not out or dist(p, out[-1]) > EPS:
                out.append(p)
    return _ring(out)


def _center(ring):
    return tuple(sum(axis) / len(ring) for axis in zip(*ring))


def _cap(ring, sign):
    center = _center(ring)
    n = O
    for p, q in zip(ring, ring[1:] + ring[:1]):
        n = add(n, cross(sub(p, center), sub(q, center)))
    n = mul(unit(n), sign)
    if any(abs(dot(n, sub(p, center))) > 1e-7 for p in ring):
        raise ValueError("Non-planar cap. Use caps=False")
    return Frame(center, n)


def loft(sections, color=DEFAULT, *, caps=True, loop=False):
    rings = tuple(map(_ring, sections))
    if len(rings) < (3 if loop else 2) or len({len(r) for r in rings}) != 1:
        raise ValueError("Supply matching rings. Use resample(..., closed=True)")
    n, m = len(rings[0]), len(rings)
    faces = []
    for j in range(m if loop else m - 1):
        a, b = j * n, ((j + 1) % m) * n
        for i in range(n):
            k = (i + 1) % n
            faces.append((a + i, a + k, b + k, b + i))
    if caps and not loop:
        faces.extend([tuple(reversed(range(n))), tuple(range((m - 1) * n, m * n))])
    out = mesh([p for ring in rings for p in ring], faces, color)
    if not loop:
        for name, ring, sign in [("bottom", rings[0], -1), ("top", rings[-1], 1)]:
            if caps:
                out = out.port(name, _cap(ring, sign))
            out = out.port(name + "_rim", Seam(ring))
    return out


def extrude(profile, height, color=DEFAULT, *, taper=1, twist=0, steps=1):
    ring = _ring(profile)
    if height <= 0 or taper <= 0 or steps < 1 or any(abs(p[2]) > EPS for p in ring):
        raise ValueError("Use an XY profile, positive height, steps and taper")
    rings = []
    for i in range(steps + 1):
        t = i / steps
        rings.append(
            [
                add(
                    rotate(mul(p, 1 + t * (taper - 1)), Z, t * twist),
                    (0, 0, t * height),
                )
                for p in ring
            ]
        )
    if _cap(ring, 1).normal[2] < 0:
        raise ValueError("Supply a counterclockwise profile viewed from +Z")
    return loft(rings, color)


def box(w, d, h, color=DEFAULT, *, radius=0):
    out = extrude(rectangle(w, d, radius), h, color)
    for name, axis, length, x in [
        ("front", mul(Y, -1), d, X),
        ("back", Y, d, mul(X, -1)),
        ("right", X, w, Y),
        ("left", mul(X, -1), w, mul(Y, -1)),
    ]:
        out = out.port(name, Frame(add(mul(axis, length / 2), (0, 0, h / 2)), axis, x))
    return out


def cylinder(r, h, color=DEFAULT, n=48):
    return extrude(circle(r, n), h, color)


def sweep(
    profile,
    path,
    color=DEFAULT,
    *,
    scale=lambda t: 1,
    roll=lambda t: 0,
    up=None,
    caps=True,
):
    """Rotation-minimizing profile transport along a sampled open 3D rail."""
    p = tuple(map(vec, path))
    section = _ring(profile)
    if len(p) < 2 or any(abs(v[2]) > EPS for v in section):
        raise ValueError("Supply an XY section and at least two rail points")
    tangents = [unit(sub(b, a)) for a, b in zip(p, p[1:])]
    directions = (
        [tangents[0]]
        + [unit(add(a, b)) for a, b in zip(tangents, tangents[1:])]
        + [tangents[-1]]
    )
    last = directions[0]
    x = Frame(p[0], last, up).x
    rings = []
    for i, (origin, normal) in enumerate(zip(p, directions)):
        t = i / (len(p) - 1)
        axis = cross(last, normal)
        if hypot(*axis) > EPS:
            x = rotate(x, axis, degrees(atan2(hypot(*axis), dot(last, normal))))
        f = Frame(origin, normal, rotate(x, normal, roll(t)))
        s = scale(t)
        if s <= 0:
            raise ValueError("Sweep scale must be positive")
        rings.append([f.point(u * s, v * s) for u, v, _ in section])
        last = normal
    return loft(rings, color, caps=caps)


def tube(path, radius, color=DEFAULT, n=12, **kwargs):
    return sweep(circle(radius, n), path, color, **kwargs)


def lathe(profile, color=DEFAULT, n=48, *, loop=False, caps=True):
    """Revolve (radius, z) pairs, allowing axis poles at the ends."""
    p = tuple(profile)
    if len(p) < 2 or n < 3 or any(r < 0 for r, z in p):
        raise ValueError("Expected at least two nonnegative radial samples and n >= 3")
    if any(r == 0 for r, z in p[1:-1]) or (loop and (not p[0][0] or not p[-1][0])):
        raise ValueError("Only open meridian endpoints can touch the axis")
    rings = [
        tuple((r * cos(tau * i / n), r * sin(tau * i / n), z) for i in range(n))
        for r, z in p
        if r
    ]
    if len(rings) < 2:
        raise ValueError("Include at least two off-axis rings")
    if loop:
        return loft(rings, color, loop=True)
    m = loft(rings, color, caps=False).meshes[0]
    v, faces = list(m.vertices), list(m.faces)
    for j, sign in [(0, -1), (-1, 1)]:
        ids = (
            list(range(n))
            if j == 0
            else list(range(len(m.vertices) - n, len(m.vertices)))
        )
        if sign < 0:
            ids.reverse()
        if not p[j][0]:
            v.append((0, 0, p[j][1]))
            faces.extend((a, b, len(v) - 1) for a, b in zip(ids, ids[1:] + ids[:1]))
        elif caps:
            faces.append(ids)
    out = mesh(v, faces, color)
    for name, j, sign in [("bottom", 0, -1), ("top", -1, 1)]:
        out = out.port(name, Frame((0, 0, p[j][1]), mul(Z, sign)))
    return out


def sphere(r, color=DEFAULT, n=36):
    if r <= 0 or n < 6:
        raise ValueError("Use r > 0 and n >= 6")
    k = n // 2
    return lathe(
        [(0, -r)]
        + [(r * sin(pi * i / k), -r * cos(pi * i / k)) for i in range(1, k)]
        + [(0, r)],
        color,
        n,
    )


def torus(major, minor, color=DEFAULT, n=48, sides=16):
    if major <= minor or minor <= 0 or sides < 3:
        raise ValueError("Use major > minor > 0 and sides >= 3")
    return lathe(
        [
            (major + minor * cos(tau * i / sides), minor * sin(tau * i / sides))
            for i in range(sides)
        ],
        color,
        n,
        loop=True,
    )


def surface(fn, nu=24, nv=16, color=DEFAULT):
    if min(nu, nv) < 1:
        raise ValueError("Surface resolution must be positive")
    w = nu + 1
    v = [vec(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(w)]
    faces = [(a, a + 1, a + w + 1, a + w) for a in range(w * nv) if a % w != nu]
    out = mesh(v, faces, color)
    for name, edge, a in [
        ("v0", v[:w], 0),
        ("v1", v[-w:], w * (nv - 1)),
        ("u0", v[::w], 0),
        ("u1", v[nu::w], nu - 1),
    ]:
        normal = cross(sub(v[a + 1], v[a]), sub(v[a + w], v[a]))
        out = out.port(name, Seam(edge, normal))
    return out


def patch(bottom, top, left, right, color=DEFAULT):
    """Coons interpolation, opposite boundaries oriented in the same direction."""
    b, t, l, r = [tuple(map(vec, line)) for line in (bottom, top, left, right)]
    if min(len(b), len(l)) < 2 or len(b) != len(t) or len(l) != len(r):
        raise ValueError("Opposite boundaries need matching sample counts")
    if any(
        dist(p, q) > EPS
        for p, q in zip((b[0], b[-1], t[0], t[-1]), (l[0], r[0], l[-1], r[-1]))
    ):
        raise ValueError("Patch corners do not meet. Check edge directions")
    nu, nv = len(b) - 1, len(l) - 1

    def evaluate(u, v):
        i, j = round(u * nu), round(v * nv)
        bilinear = mix(mix(b[0], b[-1], u), mix(t[0], t[-1], u), v)
        return sub(add(mix(b[i], t[i], v), mix(l[j], r[j], u)), bilinear)

    return surface(evaluate, nu, nv, color)


def tangent(fn, u, v, step=1e-5):
    """Frame of an analytic surface, with one-sided differences at the boundary."""
    if not (0 <= u <= 1 and 0 <= v <= 1 and 0 < step <= 1):
        raise ValueError("u and v must lie in [0,1] and step in (0,1]")
    du = sub(vec(fn(min(1, u + step), v)), vec(fn(max(0, u - step), v)))
    dv = sub(vec(fn(u, min(1, v + step))), vec(fn(u, max(0, v - step))))
    return Frame(fn(u, v), cross(unit(du), unit(dv)), du)
