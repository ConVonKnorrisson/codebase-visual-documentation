---
name: illustrastra
description: Create original procedural illustrations, isometric diagrams, technical cutaways, exploded assemblies and organic forms using Python curves, surfaces and joined 3D parts. Use for parameterized artwork, custom SVG diagrams, rendered PNGs or editable GLB models, especially when geometry, spatial relationships or repeatable variations matter. Use a charting tool for ordinary data plots and a photo editor for retouching.
---

# Illustrastra

Draw the subject from its defining relationships. The bundled Python library needs Python 3.9+ and the standard library. Every shape is generated from code. The examples demonstrate techniques and are never loaded by the library.

## Work from a visual question

- Identify what the viewer must recognize or understand at the final size. Choose the most revealing angle. For an explanation, decide which moving boundary, flow or contact carries the story. Expose it with a section, a gap or a second view.
- Block the silhouette in a few measurements. Establish one unit, a dominant mass and a meaningful accent. Reserve label space before detailing. On a familiar object find the distinguishing proportion, asymmetry or negative space.
- Build a short trusted Python file with a top-level **scene** or **build(t)** returning a Part. Keep parameters and equations in this file. Describe repeated structure once. Make the next likely edit a parameter change.
- Use named planes for stacks and sockets. Use shared curves for adjacent sheets. Derive attachments from the parent geometry so proportions survive edits. Group completed subassemblies before positioning them.
- Render early. Inspect an actual image at target size and at thumbnail size. Fix silhouettes, intersections, seams and unreadable contrasts before increasing sample counts. Check another angle for floating details. For motion, check extrema and a midpoint with a fixed camera window.
- Deliver the editable scene, the requested output and a short regeneration command. For portable handoff include the scripts directory if the recipient lacks the skill. Explain any unverified geometry. Never execute an untrusted scene as data.

## First render

Resolve DRAW to the absolute path of [scripts/draw.py](scripts/draw.py) beside this skill. Run from the working directory for the artwork. Use repository-approved scratch space for previews.

```python
from illustrastra import box, cylinder, Frame

base = box(4, 2.6, 0.42, "#254258", radius=0.23)
seat = Frame((0.6, 0, 0.42))
scene = base.join("dial", cylinder(0.8, 0.38, "#f18c50"), "bottom", seat)
camera = dict(view=(-58, 29), background="#f6f1e7")
```

```sh
python3 -B "$DRAW" scene.py -o draft.png --size 480 360 --views
python3 -B "$DRAW" scene.py --tree
python3 -B "$DRAW" scene.py --inspect --focus dial
python3 -B "$DRAW" scene.py -o final.png --size 1200 900 --aa 2
```

The runner imports the library automatically. For direct use add the skill's scripts directory to PYTHONPATH. Read [geometry](references/geometry.md) for precise signatures, orientation and joins. Read [output](references/output.md) for camera, labels, diagnostics and export limits.

## Choose a construction

| Shape or behavior | Construction | Worked scene |
| --- | --- | --- |
| Turned housing, nested controls, grip detail | lathe, rounded box, mate, join | [Camera](examples/camera.py) |
| Folded panels, assembly sequence, annotations | surface, edge stitch, fold angle | [Fold](examples/fold.py) |
| Petal, shell, branching path, fabric | sampled equation, paired boundaries, tube | [Bloom](examples/bloom.py) |
| Changing section or custom silhouette | loft, sweep, extrude or four-sided patch | [Geometry](references/geometry.md) |

Use PNG to check occlusion, SVG for editable diagrams with a modest face count and GLB for orbitable geometry in a 3D viewer. For a new aesthetic, change the geometry, material relationships and viewpoint together. Avoid decorating unrelated shapes to imply function.
