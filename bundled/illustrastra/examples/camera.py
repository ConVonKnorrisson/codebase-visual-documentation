"""A pocket camera. build(t) extends the lens during a focus cycle."""

from math import cos, tau

from illustrastra import Frame, X, arc, box, cylinder, group, lathe, torus, tube

shell, milk, red = "#ece4cc", "#fffae7", "#fa5629"
ink, iron, grey = "#142439", "#344257", "#788598"
camera = {
    "size": (960, 760),
    "view": (-61, 21),
    "background": "#b3d9db",
    "padding": 0.105,
}
raster = {"outline": 0.55}


def dial(r, h, n):
    ribs = {
        f"rib{i}": box(0.045, 0.054, h * 0.76, grey, radius=0.012)
        .move(r, 0, h * 0.12)
        .turn(i * 360 / n)
        for i in range(n)
    }
    return group(
        core=cylinder(r, h, iron),
        cap=cylinder(0.82 * r, 0.035, ink).move(z=h),
        mark=box(0.035, r * 0.54, 0.008, milk).move(0, -r * 0.51, h + 0.035),
        **ribs,
    )


def lens(t):
    travel = 0.16 * (1 - cos(t * tau))
    mount = cylinder(1.33, 0.16, ink, 80)
    last = "top"
    for name, r, h, c in [
        ("trim", 1.30, 0.06, grey),
        ("collar", 1.23, 0.19 + travel, iron),
        ("stripe", 1.235, 0.06, red),
        ("focus", 1.21, 0.35, ink),
        ("rim", 1.17, 0.09, grey),
        ("face", 1.13, 0.052, iron),
    ]:
        mount = mount.join(name, cylinder(r, h, c, 80), "bottom", last)
        last = name + "/top"
    z = mount[last].origin[2]
    bits = {}
    for i in range(64):
        bits[f"groove{i}"] = (
            box(0.042, 0.046, 0.30, iron).move(1.211, 0, z - 0.46).turn(360 * i / 64)
        )
    for i in range(36):
        bits[f"tick{i}"] = (
            box(
                0.088 if i % 3 == 0 else 0.04, 0.02, 0.008, milk if i % 3 == 0 else grey
            )
            .move(1.036, 0, z)
            .turn(i * 10)
        )
    for i, (r, c) in enumerate(
        [(0.94, ink), (0.87, grey), (0.795, ink), (0.71, "#23978e"), (0.62, ink)]
    ):
        bits[f"ring{i}"] = torus(r, 0.038, c, 64, 10).move(z=z + 0.014)
    bits["glass"] = lathe(
        [(0.61, 0), (0.61, 0.04), (0.50, 0.083), (0.3, 0.12), (0, 0.14)], "#0c3851", 72
    ).move(z=z)
    bits["iris"] = cylinder(0.35, 0.03, "#071427").move(z=z + 0.12)
    bits["glint"] = tube(arc(0.485, 78, 152, 20), 0.034, "#65e0db").move(z=z + 0.1)
    bits["flare"] = cylinder(0.111, 0.025, milk).move(-0.18, 0.19, z + 0.152)
    bits["dot"] = cylinder(0.049, 0.024, "#adfff2").move(0.32, -0.27, z + 0.11)
    return group(mount=mount, optics=group(**bits))


def build(t):
    body = box(5.6, 3.54, 1.55, shell, radius=0.43)
    body = body.join("skin", box(5.46, 3.4, 0.066, milk, radius=0.39), "bottom", "top")
    body = body.join(
        "band",
        box(5.5, 2.13, 0.10, iron, radius=0.23),
        "bottom",
        Frame((0, -0.415, 1.616)),
    )
    body = body.join("lens", lens(t), "mount/bottom", Frame((0.21, -0.19, 1.716)))
    body = body.join(
        "finder",
        box(1.13, 0.65, 0.16, ink, radius=0.135),
        "bottom",
        Frame((-1.82, 1.103, 1.616)),
    )
    body = body.join(
        "window", box(0.85, 0.45, 0.04, "#287480", radius=0.08), "bottom", "finder/top"
    )
    pieces = {
        "body": body,
        "shine": box(0.14, 0.35, 0.01, "#8de6da").move(-2, 1.11, 1.82),
        "button": cylinder(0.221, 0.12, red).move(-1.85, 0.29, 1.716),
        "bezel": torus(0.25, 0.03, ink).move(-1.85, 0.29, 1.74),
        "grip": box(0.7, 1.98, 0.16, ink, radius=0.21).move(2.24, -0.42, 1.716),
    }
    for j in range(5):
        pieces[f"slit{j}"] = box(0.068, 0.37, 0.025, iron, radius=0.032).move(
            1.65 + j * 0.148, 1.07, 1.618
        )
    for j in range(4):
        pieces[f"ridge{j}"] = box(0.045, 1.65, 0.025, iron, radius=0.021).move(
            2.04 + j * 0.132, -0.42, 1.876
        )
    for j, c in enumerate([red, "#ffa927", "#ffe568", "#48c1b6"]):
        pieces[f"stripe{j}"] = box(0.1, 1.18, 0.01, c).move(
            -2.01 + j * 0.106, -0.89, 1.716
        )
    chassis = group(**pieces).turn(90, X)
    control = dial(0.48, 0.25, 28).mate("core/bottom", Frame((1.91, -0.76, 1.77)))
    trigger = cylinder(0.34, 0.14, red).mate("bottom", Frame((-1.86, -0.76, 1.77)))
    return group(chassis=chassis, speed=control, shutter=trigger)
