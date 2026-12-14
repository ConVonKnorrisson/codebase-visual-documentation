"""Rigid assembly in a right-handed world. Angles in degrees."""

import re
from dataclasses import dataclass, replace
from math import cos, dist, hypot, isfinite, radians, sin
from types import MappingProxyType

O, X, Y, Z = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)
EPS = 1e-10


def vec(p):
    p = tuple(map(float, p))
    if len(p) == 2:
        p += (0.0,)
    if len(p) != 3 or not all(map(isfinite, p)):
        raise ValueError(f"Expected a finite 2D or 3D point, got {p}")
    return p


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def mul(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return (y * w - z * v, z * u - x * w, x * v - y * u)


def unit(a):
    n = hypot(*a)
    if n < EPS:
        raise ValueError(
            "Degenerate direction. Check coincident points or parallel axes"
        )
    return mul(a, 1 / n)


def mix(a, b, t):
    return add(a, mul(sub(b, a), t))


def rotate(v, axis, degrees):
    a = unit(vec(axis))
    c, s = cos(radians(degrees)), sin(radians(degrees))
    return add(add(mul(v, c), mul(cross(a, v), s)), mul(a, dot(v, a) * (1 - c)))


@dataclass(frozen=True)
class Frame:
    origin: tuple = O
    normal: tuple = Z
    x: tuple = None

    def __post_init__(self):
        n = unit(vec(self.normal))
        ref = vec(self.x) if self.x is not None else (X if abs(n[0]) < 0.99 else Y)
        object.__setattr__(self, "origin", vec(self.origin))
        object.__setattr__(self, "normal", n)
        object.__setattr__(self, "x", unit(sub(ref, mul(n, dot(n, ref)))))

    @property
    def y(self):
        return cross(self.normal, self.x)

    def point(self, x=0, y=0, z=0):
        return add(
            self.origin, add(mul(self.x, x), add(mul(self.y, y), mul(self.normal, z)))
        )


@dataclass(frozen=True)
class Seam:
    points: tuple
    normal: tuple = Z

    def __post_init__(self):
        pts = tuple(map(vec, self.points))
        if len(pts) < 2:
            raise ValueError("A seam needs two or more points")
        if len(pts) > 2 and dist(pts[0], pts[-1]) < EPS:
            pts = pts[:-1]
        object.__setattr__(self, "points", pts)
        object.__setattr__(self, "normal", unit(vec(self.normal)))

    @property
    def frame(self):
        p = self.points
        x = unit(sub(p[-1], p[0]))
        return Frame(p[0], cross(x, cross(self.normal, x)), x)


@dataclass(frozen=True)
class Mesh:
    vertices: tuple
    faces: tuple
    color: str
    name: str = "part"

    def __post_init__(self):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", self.color):
            raise ValueError("Color must be #RRGGBB")
        if not self.faces or not self.vertices:
            raise ValueError("Mesh needs vertices and faces")
        for f in self.faces:
            if len(f) < 3 or min(f) < 0 or max(f) >= len(self.vertices):
                raise ValueError(f"Invalid polygon {f}")


@dataclass(frozen=True)
class Part:
    meshes: tuple
    ports: dict

    def __post_init__(self):
        object.__setattr__(self, "ports", MappingProxyType(dict(self.ports)))

    def __getitem__(self, name):
        if name not in self.ports:
            raise KeyError(f"No port {name!r}. Available: {', '.join(self.ports)}")
        return self.ports[name]

    def port(self, name, frame):
        if not isinstance(frame, (Frame, Seam)):
            raise TypeError("Expected Frame or Seam")
        return Part(self.meshes, {**self.ports, name: frame})

    def face(self, index, component=0):
        """Get a planar polygon frame by mesh and face index."""
        m = self.meshes[component]
        p = [m.vertices[i] for i in m.faces[index]]
        center = tuple(sum(axis) / len(p) for axis in zip(*p))
        normal = O
        for a, b in zip(p, p[1:] + p[:1]):
            normal = add(normal, cross(sub(a, center), sub(b, center)))
        f = Frame(center, normal, sub(p[1], p[0]))
        if any(abs(dot(f.normal, sub(a, center))) > 1e-7 for a in p):
            raise ValueError("Non-planar face. Define a local tangent Frame instead")
        return f

    def edge(self, face, index, component=0):
        m = self.meshes[component]
        ids = m.faces[face]
        return Seam(
            (m.vertices[ids[index]], m.vertices[ids[(index + 1) % len(ids)]]),
            self.face(face, component).normal,
        )

    def select(self, path):
        prefix = path + "/"
        meshes = tuple(
            m for m in self.meshes if m.name.startswith(prefix) or m.name == path
        )
        if not meshes:
            raise KeyError(f"No component {path!r}")
        return Part(
            meshes, {k: v for k, v in self.ports.items() if k.startswith(prefix)}
        )

    def paint(self, color):
        return Part(tuple(replace(m, color=color) for m in self.meshes), self.ports)

    def _map(self, point, direction):
        def transform(f):
            if isinstance(f, Seam):
                return Seam(tuple(map(point, f.points)), direction(f.normal))
            return Frame(point(f.origin), direction(f.normal), direction(f.x))

        return Part(
            tuple(
                replace(m, vertices=tuple(map(point, m.vertices))) for m in self.meshes
            ),
            {k: transform(f) for k, f in self.ports.items()},
        )

    def move(self, x=0, y=0, z=0):
        delta = vec((x, y, z))
        return self._map(lambda p: add(p, delta), lambda v: v)

    def turn(self, degrees, axis=Z, pivot=O):
        pivot = vec(pivot)
        return self._align(
            Frame(pivot),
            Frame(pivot, rotate(Z, axis, degrees), rotate(X, axis, degrees)),
        )

    def _align(self, a, b):
        ax, ay, az = a.x, a.y, a.normal
        bx, by, bz = b.x, b.y, b.normal

        def direction(v):
            return add(
                mul(bx, dot(v, ax)), add(mul(by, dot(v, ay)), mul(bz, dot(v, az)))
            )

        return self._map(
            lambda p: add(b.origin, direction(sub(p, a.origin))), direction
        )

    def mate(self, source, target, *, twist=0, gap=0, opposed=True):
        a = self[source]
        if not isinstance(a, Frame) or not isinstance(target, Frame):
            raise TypeError("mate needs two frames. Use stitch for edges")
        n = target.normal
        return self._align(
            a,
            Frame(
                target.point(z=gap),
                mul(n, -1 if opposed else 1),
                rotate(target.x, n, twist),
            ),
        )

    def stitch(self, source, target, *, fold=0, reverse=False, tol=1e-7):
        a = self[source]
        if not isinstance(a, Seam) or not isinstance(target, Seam):
            raise TypeError("stitch needs two seams")
        if reverse:
            target = Seam(target.points[::-1], target.normal)
        if len(a.points) != len(target.points):
            raise ValueError("Different sample counts. Reuse the same boundary samples")

        def fit(edge):
            # A third non-collinear point fixes roll, even on a space curve.
            origin = edge.points[0]
            x = unit(sub(edge.points[-1], origin))
            vectors = [cross(x, sub(p, origin)) for p in edge.points]
            peak = max(hypot(*v) for v in vectors)
            n = next(v for v in vectors if hypot(*v) >= peak * (1 - 1e-8))
            return Frame(origin, n, x) if hypot(*n) > tol else edge.frame

        b = fit(target)
        out = self._align(fit(a), Frame(b.origin, rotate(b.normal, b.x, fold), b.x))
        error, i = max(
            (dist(p, q), i)
            for i, (p, q) in enumerate(zip(out[source].points, target.points))
        )
        if error > tol:
            raise ValueError(
                f"Seam mismatch {error:.6g} at sample {i}. Check direction, "
                "scale and fold (only straight seams hinge freely)"
            )
        return out

    def join(self, name, child, source, target, **kwargs):
        """Keep parent ports and expose transformed child ports under name/."""
        if any(m.name.startswith(name + "/") for m in self.meshes) or any(
            k.startswith(name + "/") for k in self.ports
        ):
            raise ValueError(f"Duplicate child {name}")
        f = self[target] if isinstance(target, str) else target
        place = child.stitch if isinstance(f, Seam) else child.mate
        return _combine(self, name, place(source, f, **kwargs))

    @property
    def bounds(self):
        axes = tuple(zip(*(p for m in self.meshes for p in m.vertices)))
        return tuple(map(min, axes)), tuple(map(max, axes))


def _combine(parent, name, child):
    if not name or "/" in name:
        raise ValueError("Use a nonempty name without /")
    return Part(
        parent.meshes
        + tuple(replace(m, name=name + "/" + m.name) for m in child.meshes),
        {**parent.ports, **{name + "/" + k: v for k, v in child.ports.items()}},
    )


def group(**parts):
    out = Part((), {})
    for name, child in parts.items():
        out = _combine(out, name, child)
    return out


def mesh(vertices, faces, color="#80aab0", name="part"):
    return Part(
        (Mesh(tuple(map(vec, vertices)), tuple(map(tuple, faces)), color, name),), {}
    )
