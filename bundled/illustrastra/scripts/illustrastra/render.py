"""Orthographic illustration outputs. PNG uses a depth buffer, SVG uses face order."""

import struct
import zlib
from html import escape
from math import ceil, cos, floor, hypot, radians, sin
from pathlib import Path

from .core import EPS, Frame, Z, add, cross, dot, mix, mul, sub, unit, vec
from .geometry import triangles


def rgb(color):
    data = bytes.fromhex(color.removeprefix("#"))
    if len(data) != 3:
        raise ValueError("Use #RRGGBB colors")
    return tuple(data)


def _camera(part, size, view, padding, window):
    w, h = size
    if w < 1 or h < 1 or not 0 <= padding < 0.5 or not part.meshes:
        raise ValueError("Check canvas dimensions, padding and nonempty scene")
    az, el = map(radians, view)
    right = (-sin(az), cos(az), 0)
    eye = (cos(az) * cos(el), sin(az) * cos(el), sin(el))
    up = cross(eye, right)
    if window is None:
        p = [v for m in part.meshes for v in m.vertices]
        x, y = [dot(v, right) for v in p], [dot(v, up) for v in p]
        sx, sy = max(x) - min(x), max(y) - min(y)
        s = min(w / max(EPS, sx), h / max(EPS, sy)) * (1 - 2 * padding)
        cx, cy = (max(x) + min(x)) / 2, (max(y) + min(y)) / 2
    else:
        center, width = window
        if width <= 0:
            raise ValueError("Window width must be positive")
        s = w / width
        cx, cy = dot(vec(center), right), dot(vec(center), up)

    def project(p):
        return (
            w / 2 + s * (dot(p, right) - cx),
            h / 2 - s * (dot(p, up) - cy),
            s * dot(p, eye),
        )

    return project, eye, unit(add(add(mul(right, -0.55), up), mul(eye, 0.68)))


def _lit(base, n, eye, light):
    if dot(n, eye) < 0:
        n = mul(n, -1)
    diffuse = max(0, dot(n, light))
    gleam = max(0, dot(n, unit(add(light, eye)))) ** 24
    rim = (1 - abs(dot(n, eye))) ** 4
    brightness = 0.62 + 0.44 * diffuse + 0.08 * dot(n, Z)
    return tuple(
        min(255, round(v * brightness + gleam * 31 + rim * 17 + t * (1 - diffuse)))
        for v, t in zip(base, (0, 4, 10))
    )


def _faces(part, project, eye, light):
    for index, m in enumerate(part.meshes):
        p = list(map(project, m.vertices))
        base = rgb(m.color)
        for tri in triangles(m):
            a, b, c = (m.vertices[i] for i in tri)
            normal = cross(sub(b, a), sub(c, a))
            if hypot(*normal) < EPS:
                continue
            n = unit(normal)
            if abs(dot(n, eye)) < EPS:
                continue
            yield tuple(p[i] for i in tri), _lit(base, n, eye, light), index


def _spans(tri, w, h):
    (x, y, z), (x1, y1, z1), (x2, y2, z2) = tri
    a, b, c, d = x1 - x, y1 - y, x2 - x, y2 - y
    det = a * d - b * c
    if abs(det) < EPS:
        return
    left = max(0, ceil(min(x, x1, x2) - 0.5))
    right = min(w - 1, floor(max(x, x1, x2) - 0.5))
    du, dv = d / det, -b / det
    for j in range(
        max(0, ceil(min(y, y1, y2) - 0.5)), min(h, floor(max(y, y1, y2) - 0.5) + 1)
    ):
        dy = j + 0.5 - y
        u0, v0 = (-dy * c) / det, (dy * a) / det
        lo, hi = left, right
        # Intersect this scanline with all three barycentric half-planes.
        for slope, bias in ((du, u0), (dv, v0), (-du - dv, 1 - u0 - v0)):
            if slope > EPS:
                lo = max(lo, ceil(x - 0.5 - (bias + EPS) / slope))
            elif slope < -EPS:
                hi = min(hi, floor(x - 0.5 - (bias + EPS) / slope))
            elif bias < -EPS:
                hi = -1
        if lo > hi:
            continue
        dz = du * (z1 - z) + dv * (z2 - z)
        start = z + u0 * (z1 - z) + v0 * (z2 - z)
        yield j * w + lo, j * w + hi + 1, start + (lo + 0.5 - x) * dz, dz


def _visible(faces, size):
    """Sample visibility, then paint polygons in occlusion order.

    Each winning triangle must cover all the triangles below it at that
    pixel. Discard fully hidden polygons. Intersections can create cycles.
    """
    import heapq

    w, h = size
    s = min(3, 2400 / max(w, h))
    width, height = ceil(w * s), ceil(h * s)
    indexed = [
        (tuple((x * s, y * s, z) for x, y, z in tri), color, i)
        for i, (tri, color, _) in enumerate(faces)
    ]
    _, _, winners = _raster(indexed, width, height)
    visible = set(winners)
    visible.discard(-1)
    above = {i: set() for i in visible}
    for i in visible:
        tri = indexed[i][0]
        for lo, hi, _, _ in _spans(tri, width, height):
            above[i].update(winners[lo:hi])
        above[i].discard(i)
        above[i].discard(-1)
    degree = dict.fromkeys(visible, 0)
    for targets in above.values():
        for j in targets:
            degree[j] += 1

    def key(i):
        return sum(p[2] for p in faces[i][0]), i

    ready = [key(i) for i in visible if degree[i] == 0]
    heapq.heapify(ready)
    while visible:
        if not ready:
            heapq.heappush(ready, min(map(key, visible)))
        _, i = heapq.heappop(ready)
        visible.remove(i)
        yield faces[i]
        for j in above[i]:
            degree[j] -= 1
            if not degree[j] and j in visible:
                heapq.heappush(ready, key(j))


def svg(
    part,
    path=None,
    *,
    size=(960, 760),
    view=(-55, 28),
    padding=0.08,
    window=None,
    background=None,
    title="Illustration",
    labels=None,
    ink="#182b38",
):
    """Editable triangles with optional leaders keyed by port name."""
    project, eye, light = _camera(part, size, view, padding, window)
    w, h = size
    lines = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title>'
        )
    ]
    if background:
        lines.append(f'<rect width="100%" height="100%" fill="{escape(background)}"/>')
    faces = _visible(list(_faces(part, project, eye, light)), size)
    for tri, color, index in faces:
        points = " ".join(f"{x:.2f},{y:.2f}" for x, y, _ in tri)
        name = escape(part.meshes[index].name)
        shade = "#" + bytes(color).hex()
        lines.append(
            f'<polygon data-part="{name}" points="{points}" fill="{shade}" '
            f'stroke="{shade}" stroke-width="1" stroke-linejoin="round"/>'
        )
    for key, (text, tx, ty) in (labels or {}).items():
        f = part[key]
        x, y, _ = project(
            f.origin
            if isinstance(f, Frame)
            else mix(
                f.points[(len(f.points) - 1) // 2], f.points[len(f.points) // 2], 0.5
            )
        )
        side = 1 if tx > x else -1
        anchor = "start" if side > 0 else "end"
        lines.extend(
            [
                f'<g fill="{escape(ink)}"><circle cx="{x}" cy="{y}" r="3"/>',
                f'<path d="M{x},{y} L{tx - side * 14},{ty} H{tx}" stroke="{escape(ink)}" fill="none"/>',
                (
                    f'<text x="{tx + side * 6}" y="{ty + 5}" font-family="sans-serif" font-size="16" '
                    f'text-anchor="{anchor}">{escape(text)}</text></g>'
                ),
            ]
        )
    lines.append("</svg>")
    text = "\n".join(lines)
    if path:
        Path(path).write_text(text, encoding="utf8")
    return text


def _raster(faces, w, h):
    depth = [float("-inf")] * (w * h)
    colors = [None] * (w * h)
    ids = [-1] * (w * h)
    for tri, color, index in faces:
        for lo, hi, start, dz in _spans(tri, w, h):
            for k in range(lo, hi):
                value = start + (k - lo) * dz
                if value > depth[k]:
                    depth[k], colors[k], ids[k] = value, color, index
    return depth, colors, ids


def _chunk(tag, data):
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data))
    )


def png(
    part,
    path=None,
    *,
    size=(800, 640),
    view=(-55, 28),
    padding=0.08,
    window=None,
    background=None,
    aa=1,
    outline=0,
    occlusion=True,
):
    """Opaque geometry, optional transparent canvas, supersampling and contact shading."""
    if aa not in (1, 2, 3, 4) or outline < 0:
        raise ValueError("Use aa=1..4 and nonnegative outline")
    width, height = size
    w, h = width * aa, height * aa
    camera = _camera(part, (w, h), view, padding, window)
    depth, colors, ids = _raster(_faces(part, *camera), w, h)
    bg = bytes((*rgb(background), 255)) if background else bytes(4)
    raw = bytearray()
    step = max(1, round(aa * outline))
    near = min(w, h) // 95 + 1
    offsets = [(s, 0) for s in (-step, step)] + [(0, s) for s in (-step, step)]
    samples = (
        [
            (i * r, j * r, r)
            for i, j in (
                (1, 0),
                (-1, 0),
                (0, 1),
                (0, -1),
                (1, 1),
                (-1, -1),
                (1, -1),
                (-1, 1),
            )
            for r in (near, near * 3)
        ]
        if occlusion
        else []
    )
    for y in range(h):
        raw.append(0)
        for x in range(w):
            k = y * w + x
            if ids[k] < 0:
                raw.extend(bg)
                continue
            z = depth[k]
            shade = 1.0
            if outline and any(
                not (0 <= x + i < w and 0 <= y + j < h)
                or (ids[k + i + j * w] != ids[k] and depth[k + i + j * w] < z)
                for i, j in offsets
            ):
                shade = 0.42
            for i, j, r in samples:
                if 0 <= x + i < w and 0 <= y + j < h:
                    dz = depth[k + i + j * w] - z
                    if r * 0.85 < dz < r * 9:
                        shade -= 0.022
            raw.extend(bytes(round(c * shade) for c in colors[k]))
            raw.append(255)
    if aa > 1:
        small = bytearray()
        for y in range(0, h, aa):
            small.append(0)
            for x in range(0, w, aa):
                cells = [
                    (y + j) * (4 * w + 1) + 1 + 4 * (x + i)
                    for j in range(aa)
                    for i in range(aa)
                ]
                alpha = sum(raw[k + 3] for k in cells)
                for c in range(3):
                    small.append(
                        round(
                            sum(raw[k + c] * raw[k + 3] for k in cells) / max(alpha, 1)
                        )
                    )
                small.append(round(alpha / (aa * aa)))
        raw = small
    data = (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + _chunk(b"IDAT", zlib.compress(raw))
        + _chunk(b"IEND", b"")
    )
    if path:
        Path(path).write_bytes(data)
    return data


def animate(build, path=None, *, frames=24, seconds=2, **options):
    """Self-contained stepped SVG. Reproject the actual geometry at each pose."""
    from hashlib import sha256
    from math import isfinite

    if frames < 2 or not isfinite(seconds) or seconds <= 0:
        raise ValueError("Use at least two frames and positive seconds")
    if options.get("window") is None:
        raise ValueError(
            "Set camera window=(center,width) for stable animation framing"
        )
    poses = []
    for i in range(frames):
        lines = svg(build(i / frames), **options).splitlines()
        poses.append("\n".join(lines[1:-1]))
    name = (
        "pose"
        + sha256((str(seconds) + str(frames) + poses[0]).encode()).hexdigest()[:14]
    )
    style = (
        f"@keyframes {name}{{0%{{visibility:visible}}"
        f"{100 / frames:.10f}%,100%{{visibility:hidden}}}}"
        f"@media (prefers-reduced-motion:no-preference){{.{name}{{"
        f"animation:{name} {seconds}s steps(1,end) infinite}}}}"
    )
    out = [lines[0], f"<style>{style}</style>"]
    for i, pose in enumerate(poses):
        fallback = "hidden" if i else "visible"
        delay = ((i - frames) % frames - frames) * seconds / frames
        out.append(
            f'<g class="{name}" visibility="{fallback}" style="animation-delay:{delay:.10f}s">{pose}</g>'
        )
    out.append("</svg>")
    text = "\n".join(out)
    if path:
        Path(path).write_text(text, encoding="utf8")
    return text
