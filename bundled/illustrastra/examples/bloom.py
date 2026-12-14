"""One half-petal equation. Two surfaces share the midrib of each petal."""

from math import cos, pi, sin, tau

from illustrastra import add, bezier, curve, group, sphere, surface, tube

camera = {
    "size": (840, 920),
    "view": (-66, 34),
    "background": "#102936",
    "padding": 0.09,
}


def petal(length, width, lift, curl, tones):
    def point(u, v):
        span = width * (0.016 + sin(pi * u) ** 0.73) * (0.58 + 0.65 * u)
        rib = 0.22 * sin(u * pi)
        fringe = 0.053 * sin(13 * u + v) * u
        return (
            length * u,
            span * v + 0.14 * sin(4 * u),
            lift * u
            + rib
            + curl * u**4
            + span * (v * v * (0.24 + fringe) + 0.06 * u * v),
        )

    a = surface(lambda u, v: point(u, v - 1), 32, 9, tones[0])
    b = surface(point, 32, 9, tones[1])
    blade = a.join("wing", b, "v0", "v1")
    veins = {}
    for i in range(-2, 3):
        path = curve(lambda t, i=i: add(point(t * 0.87, i * 0.25), (0, 0, 0.009)), 24)
        veins[str(i)] = tube(path, 0.016, tones[2], 6, scale=lambda t: 1 - 0.87 * t)
    return group(blade=blade, veins=group(**veins))


def build(t):
    parts = {}
    open_amount = 0.5 - 0.5 * cos(tau * t)
    for k, (count, length, width, z, curl, tones) in enumerate(
        [
            (8, 2.52, 0.98, 0.58, -0.52, ("#c33757", "#df3a56", "#ff9e74")),
            (7, 2.07, 0.83, 1.08, -0.32, ("#f95750", "#ff684f", "#ffce83")),
            (5, 1.42, 0.70, 1.34, -0.24, ("#ff935b", "#ffad64", "#ffe58c")),
        ]
    ):
        for i in range(count):
            angle = 360 * i / count + k * 137.5
            petals = petal(
                length + 0.11 * sin(i * 7),
                width,
                z + 0.17 * cos(i * 4) - open_amount * 0.37,
                curl,
                tones,
            )
            parts[f"p{k}_{i}"] = petals.move(0.065, 0, 0.03 * k).turn(angle)
    parts["heart"] = sphere(0.39, "#e57622").move(z=0.29)
    for i in range(24):
        r = 0.11 + 0.39 * (i / 24) ** 0.6
        h = 1.26 - 0.4 * r + 0.09 * sin(i * 2)
        rail = bezier((0, 0, 0.3), (r * 0.34, 0, 0.88), (r, 0, h), n=10)
        parts[f"s{i}"] = group(
            stalk=tube(rail, 0.023, "#ffb932", 7),
            anther=sphere(0.068, "#ffe785", 10).move(*rail[-1]),
        ).turn(i * 137.5)
    rail = bezier((-0.6, 0.3, -4.25), (0.9, 0.2, -2.9), (-0.21, 0, -1.7), (0, 0, 0))
    parts["stem"] = tube(
        rail, 0.102, "#55aaa0", scale=lambda t: 1.04 - 0.26 * sin(t * pi)
    )
    for k, (t0, angle) in enumerate([(0.24, 187), (0.49, 18)]):
        pos = rail[round(24 * t0)]
        parts[f"leaf{k}"] = (
            petal(2.38, 0.67, 1.3, -0.24, ("#228c83", "#45b398", "#acf096"))
            .turn(angle)
            .move(*pos)
        )
    return group(**parts)
