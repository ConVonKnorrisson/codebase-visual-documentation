"""Run a trusted Python scene and inspect or render its result."""

import json
import runpy
import sys
from argparse import ArgumentParser
from pathlib import Path

from . import Frame, Part, animate, audit, glb, png, svg


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "scene", type=Path, help="Python file defining scene or build(t)"
    )
    parser.add_argument("-o", "--out", type=Path, help="PNG, SVG or GLB path")
    parser.add_argument("--time", type=float, default=0, help="Passed to build(t)")
    parser.add_argument("--focus", help="Component path, e.g. body/lens")
    parser.add_argument("--view", nargs=2, type=float, metavar=("AZ", "EL"))
    parser.add_argument("--size", nargs=2, type=int, metavar=("W", "H"))
    parser.add_argument("--aa", type=int, choices=range(1, 5))
    parser.add_argument(
        "--views", action="store_true", help="Also render front, top and right"
    )
    parser.add_argument(
        "--inspect", action="store_true", help="Emit ports and topology as JSON"
    )
    parser.add_argument(
        "--solid", action="store_true", help="Require closed oriented meshes"
    )
    parser.add_argument("--frames", type=int, help="Render a loop of N poses to SVG")
    parser.add_argument("--seconds", type=float, default=2, help="Loop duration")
    parser.add_argument(
        "--tree", action="store_true", help="Summarize direct child names and ports"
    )
    args = parser.parse_args()
    sys.path.insert(0, str(args.scene.resolve().parent))
    source = runpy.run_path(str(args.scene))
    part = source["build"](args.time) if "build" in source else source.get("scene")
    if not isinstance(part, Part):
        parser.error("Define scene = Part(...) or def build(t): ... returning a Part")
    if args.focus:
        part = part.select(args.focus)
    if args.tree:
        prefix = args.focus + "/" if args.focus else ""
        children = {}
        for m in part.meshes:
            name = m.name.removeprefix(prefix).partition("/")[0]
            children[name] = children.get(name, 0) + 1
        direct = [
            k.removeprefix(prefix)
            for k in part.ports
            if "/" not in k.removeprefix(prefix)
        ]
        print(
            json.dumps({"components": children, "ports": direct, "bounds": part.bounds})
        )
    if args.inspect or args.solid or (not args.out and not args.tree):
        report = audit(part)
        if args.inspect or not args.out:
            ports = {
                k: (
                    {"origin": f.origin, "normal": f.normal, "x": f.x}
                    if isinstance(f, Frame)
                    else {
                        "start": f.points[0],
                        "end": f.points[-1],
                        "samples": len(f.points),
                    }
                )
                for k, f in part.ports.items()
            }
            print(
                json.dumps(
                    {"bounds": part.bounds, "meshes": report, "ports": ports}, indent=2
                )
            )
        if args.solid:
            issues = [
                m
                for m in report
                if any(
                    m[k] for k in ("boundary", "nonmanifold", "winding", "degenerate")
                )
                or (m["signed_volume"] or 0) <= 0
            ]
            if issues:
                parser.error(f"Open, reversed or degenerate mesh: {issues[0]}")
    if not args.out:
        return
    ext = args.out.suffix.lower()
    if args.frames is not None and (
        ext != ".svg" or "build" not in source or args.views or args.focus or args.solid
    ):
        parser.error(
            "--frames requires a build(t) scene and .svg output without --views, --focus or --solid"
        )
    if ext == ".glb":
        glb(part, args.out)
        return
    if ext not in (".png", ".svg"):
        parser.error("Use .png, .svg or .glb")
    options = dict(source.get("camera", {}))
    if args.view:
        options["view"] = args.view
    if args.size:
        options["size"] = args.size
    if args.focus:
        options.pop("window", None)
    if ext == ".png":
        options.update(source.get("raster", {}))
        if args.aa:
            options["aa"] = args.aa
        render = png
    else:
        if not args.focus:
            options.update(source.get("vector", {}))
        render = svg
    if args.frames is not None:
        animate(
            source["build"],
            args.out,
            frames=args.frames,
            seconds=args.seconds,
            **options,
        )
        return
    render(part, args.out, **options)
    if args.views:
        options.pop("labels", None)
        for name, view in [("front", (-90, 0)), ("top", (-90, 90)), ("right", (0, 0))]:
            render(
                part,
                args.out.with_name(args.out.stem + "-" + name + ext),
                **{**options, "view": view},
            )


if __name__ == "__main__":
    main()
