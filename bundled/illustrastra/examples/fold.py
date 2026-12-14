"""One sheet, three rigid panels. The two hinges always meet."""

from math import cos, pi

from illustrastra import Frame, surface

camera = {
    "size": (940, 560),
    "view": (-63, 34),
    "background": "#faf5ea",
    "window": ((1.8, 1.2, 0.7), 8.3),
}
vector = {
    "title": "Folding a channel from three panels",
    "labels": {
        "left/v0": ("Return", 147, 450),
        "right/v1": ("Flange", 768, 100),
        "center": ("Base", 759, 339),
    },
}


def panel(width, color):
    return surface(lambda u, v: (3.6 * u, width * v, 0), 1, 1, color)


def build(t):
    angle = 51 - 32 * cos(2 * pi * t)
    base = panel(2.4, "#16847f").port("center", Frame((2.25, 1.87, 0)))
    # u increases along both hinges. Rotate the near panel around its far edge.
    tray = base.join("left", panel(1.25, "#ed8041"), "v1", "v0", fold=-angle)
    return tray.join("right", panel(1.6, "#efb63a"), "v0", "v1", fold=angle)
