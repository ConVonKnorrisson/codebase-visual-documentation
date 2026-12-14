import json
import struct
import unittest
import zlib
from math import dist, pi, sin
from xml.etree import ElementTree as ET

import illustrastra as i


class Geometry(unittest.TestCase):
    def assertPoint(self, a, b):
        self.assertLess(dist(a, b), 1e-7)

    def test_refine(self):
        points = i.bezier((0, 0), (1, 3), (2, 0), n=1, tol=0.005)
        self.assertGreater(len(points), 8)
        self.assertPoint(points[len(points) // 2], (1, 1.5, 0))
        self.assertEqual(len(i.resample(points, 12)), 12)
        with self.assertRaises(ValueError):
            i.chain(points, points)

    def test_solid_topology(self):
        rail = i.bezier((0, 0, 0), (0, 1, 3), (2, 4, 5))
        for p in (
            i.sphere(1),
            i.torus(2, 0.2),
            i.cylinder(1, 2),
            i.box(2, 3, 4, radius=0.2),
            i.tube(rail, 0.1),
            i.extrude(i.rectangle(3, 3), 2, twist=60, taper=0.5, steps=6),
            i.lathe([(2, 0), (2, 1), (1, 1), (1, 0)], loop=True),
        ):
            (m,) = i.audit(p)
            self.assertGreater(m["signed_volume"], 0)
            for k in ("boundary", "nonmanifold", "winding", "degenerate"):
                self.assertEqual(m[k], 0)

    def test_concave(self):
        p = i.extrude([(0, 0), (3, 0), (3, 1), (1, 1), (1, 3), (0, 3)], 2)
        self.assertAlmostEqual(i.audit(p)[0]["signed_volume"], 10)

    def test_patch(self):
        b = i.curve(lambda t: (t, 0, sin(pi * t)), 8)
        top = i.curve(lambda t: (t, 2, 0), 8)
        p = i.patch(b, top, [(0, 0), (0, 2)], [(1, 0), (1, 2)])
        self.assertEqual(i.audit(p)[0]["boundary"], 18)
        for a, c in zip(p["v0"].points, b):
            self.assertPoint(a, c)
        with self.assertRaises(ValueError):
            i.patch(b, top, [(0, 1), (0, 2)], [(1, 0), (1, 2)])

    def test_nested_mate(self):
        base = i.box(3, 4, 1).turn(25, i.X).move(2, 3, 4)
        dial = i.group(shaft=i.cylinder(0.1, 2))
        part = base.join("dial", dial, "shaft/bottom", "front", twist=72, gap=0.3)
        port = part["dial/shaft/top"]
        self.assertPoint(port.origin, base["front"].point(z=2.3))
        self.assertPoint(port.normal, base["front"].normal)
        self.assertEqual(len(part.select("dial").meshes), 1)
        self.assertNotIn("dial/shaft/top", base.ports)
        self.assertPoint(base.face(0).normal, base["back"].normal)
        self.assertEqual(len(base.edge(0, 0).points), 2)

    def test_hinge(self):
        p = i.surface(lambda u, v: (u, v), 2, 2)
        q = p.join("tab", p, "v0", "v1", fold=90)
        self.assertPoint(q["tab/v1"].points[-1], (1, 1, 1))
        r = p.stitch("v0", p["v1"], reverse=True)
        self.assertPoint(r["v0"].points[0], (1, 1, 0))

    def test_space_curve_alignment(self):
        p = i.surface(lambda u, v: (u, v, sin(5 * u) + v * u))
        q = p.turn(83, (1, 2, 3)).move(4, 5, 6)
        fitted = q.stitch("v0", p["v0"])
        for a, b in zip(p.meshes[0].vertices, fitted.meshes[0].vertices):
            self.assertPoint(a, b)
        with self.assertRaisesRegex(ValueError, "mismatch"):
            q.stitch("v0", p["v0"], fold=40)
        with self.assertRaisesRegex(ValueError, "sample counts"):
            q.stitch("v0", p["u1"])

    def test_bad_inputs(self):
        for fn in (
            lambda: i.Frame(normal=i.X, x=i.X),
            lambda: i.box(1, 1, 0),
            lambda: i.vec((0, float("nan"))),
            lambda: i.loft([i.circle(1), i.circle(1, 8)]),
            lambda: i.extrude(i.rectangle(1, 1)[::-1], 2),
        ):
            with self.assertRaises(ValueError):
                fn()


class Outputs(unittest.TestCase):
    def test_svg(self):
        scene = i.box(2, 2, 1).join("cap", i.box(2, 2, 2), "bottom", "top")
        root = ET.fromstring(
            i.svg(
                scene,
                view=(0, 90),
                size=(100, 100),
                title="a & b",
                labels={"cap/top": ("x < y", 70, 50)},
            )
        )
        self.assertEqual(root[0].text, "a & b")
        names = {
            node.attrib["data-part"] for node in root if "data-part" in node.attrib
        }
        self.assertEqual(names, {"cap/part"})

    def test_depth(self):
        p = i.box(2, 2, 1, "#ff0000")
        q = i.box(1, 1, 0.1, "#0000ff").move(z=1)
        for scene in (i.group(a=p, b=q), i.group(b=q, a=p)):
            data = i.png(scene, view=(-90, 90), size=(33, 33), aa=2)
            self.assertEqual(data[1:4], b"PNG")
            pixels = zlib.decompress(data[41:-16])
            center = 16 * 133 + 65
            self.assertGreater(pixels[center + 2], pixels[center])
            self.assertEqual(pixels[4], 0)

    def test_glb(self):
        data = i.glb(i.box(2, 3, 4))
        magic, version, length, n = struct.unpack_from("<4sIII", data)
        self.assertEqual((magic, version, length), (b"glTF", 2, len(data)))
        doc = json.loads(data[20 : 20 + n])
        self.assertEqual(doc["accessors"][0]["max"], [1, 4, 1.5])
        self.assertEqual(doc["accessors"][1]["count"], 36)
        self.assertEqual(doc["buffers"][0]["byteLength"], len(data) - 28 - n)

    def test_motion(self):
        def build(t):
            return i.box(1, 1, 1).move(x=t)

        root = ET.fromstring(i.animate(build, frames=4, size=(60, 40), window=(i.O, 4)))
        groups = root.findall("{*}g")
        self.assertEqual(len(groups), 4)
        self.assertEqual(
            [g.get("visibility") for g in groups], ["visible"] + ["hidden"] * 3
        )
        self.assertNotEqual(groups[0][0].get("points"), groups[-1][0].get("points"))
        with self.assertRaises(ValueError):
            i.animate(build)


class Attachments(unittest.TestCase):
    def test_tangent(self):
        def fn(u, v):
            return u, v, u * u + 3 * v

        for u in (0, 0.25, 1):
            f = i.tangent(fn, u, 0)
            self.assertLess(dist(f.normal, i.unit((-2 * u, -3, 1))), 0.00001)
            self.assertEqual(f.origin, fn(u, 0))
            part = i.cylinder(0.1, 0.2).mate("bottom", f)
            self.assertAlmostEqual(i.dot(part["bottom"].normal, f.normal), -1)

    def test_closed_seam(self):
        ring = i.Seam(i.arc(1))
        self.assertEqual(len(ring.points), 48)
        a = i.torus(1, 0.1).port("joint", ring)
        b = a.turn(123, (2, 4, 1)).move(2, 5, 1)
        result = b.stitch("joint", a["joint"])
        self.assertLess(
            dist(result.meshes[0].vertices[10], a.meshes[0].vertices[10]), 1e-7
        )
