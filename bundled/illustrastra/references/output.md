# Review and export

Run `python3 -B "$DRAW" scene.py -o file.png`. The output extension selects png, svg or glb. Each Python function accepts (part,path=None) and returns bytes or SVG text. The runner passes scene globals as keyword options.

```python
camera = dict(view=(-60, 25), size=(900, 680), padding=0.1, background="#fbf8ef")
raster = dict(aa=2, outline=0.6, occlusion=True)
vector = dict(
    title="Pump assembly", labels={"cap/top": ("Cap", 710, 120)}, ink="#192838"
)
```

- Orthographic view is eye azimuth from +X toward +Y and elevation above XY. Default view is (−55,28). Omit background for transparency. Padding is fractional per side. Camera auto-fits unless window=((cx,cy,cz),width_in_scene_units) is set. Use one window across motion frames or variants.
- PNG uses a depth buffer, directional shading, optional contact shading and outlines between separate meshes. aa=1 for drafts, 2 for finals. Cost scales with pixel count times aa squared. Use small previews while iterating.
- SVG exports editable shaded polygons with data-part attributes. A visibility pass orders overlapping polygons using samples up to 2400 pixels on the longest side. Tiny details, coplanar faces or cyclic overlaps can produce artifacts. Compare to PNG. Labels map port names to (text,x,y) in canvas pixels. The elbow ends there and text extends outward. Check for occlusion, clipping and crossed leaders at the final size. Use a concise descriptive title.
- GLB exports separate named meshes with flat shading in Y-up coordinates. One unit represents one meter. Camera settings, labels, motion and raster effects are excluded. Export a single pose with --time.
- CLI overrides include --view AZ EL, --size W H, --aa N, --time T and --focus path. --views adds front, top and right siblings. --inspect or omitting -o prints JSON ports, bounds and audit counts. Pipe to a file for large assemblies. --solid rejects boundary edges, inconsistent winding, degeneracy, nonmanifold edges and nonpositive signed volume per mesh. Skip it for intentional sheets. audit(part) returns the same counts. These checks cannot guarantee collision freedom, manifold vertices or manufacturability.
- For a reproducible check from the skill root run `PYTHONPATH=scripts python3 -B -m unittest discover -s tests`.

## Motion and discovery

Use --tree for a compact inventory of direct children with mesh counts and local ports. Follow with --focus name --tree to drill down, then --focus name --inspect for exact coordinates.

For a looping vector diagram define build(t) on [0,1), keep a fixed window and use a periodic pose. Run `python3 -B "$DRAW" examples/fold.py -o fold.svg --frames 36 --seconds 3` from the skill folder. The equivalent Python call is animate(build, "fold.svg", frames=36, seconds=3, **camera, **vector). Each pose is projected afresh. Keep meshes simple since file size grows with visible triangles times frames. CSS plays in supporting browsers with motion enabled. Reduced motion and static renderers show the first pose. Check the first, quarter and half poses with --time before committing to a loop. For other scenes without a fixed window use single poses until the framing is set.
