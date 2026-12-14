# Geometry field guide

Import from illustrastra. Values are ordinary tuples. Points accept (x,y) with implicit z=0 or (x,y,z). Work near unit scale. Right handed, +Z up, front faces −Y. Rotations use degrees. Python math functions use radians. O, X, Y, Z are origin and unit vectors. Use add(a,b), sub(a,b), mul(a,k), dot, cross, unit, mix(a,b,t) and rotate(v,axis,degrees) on 3-vectors.

## From equation to solid

```python
from math import sin, cos, tau
from illustrastra import curve, extrude


def rim(t):
    a = tau * t
    r = 1 + 0.17 * cos(7 * a)
    return r * cos(a), r * sin(a)


scene = extrude(curve(rim, 96), 1.8, "#d78145", twist=40, steps=12, taper=0.68)
```

- curve(fn,n=32,tol=None,depth=10) samples n intervals on [0,1] including both endpoints. Positive tol adds recursive midpoint subdivision. Seed enough intervals to catch the highest frequency. bezier(*controls,n=24,tol=None) uses de Casteljau evaluation. arc(r,start=0,stop=360,n=48,center=O) lies in XY. chain(*edges) checks endpoints. resample(points,n,closed=False) returns n points evenly spaced by polyline length.
- circle(r,n=48) and rectangle(w,d,radius=0,n=6) return open lists of points around the origin in counterclockwise order. Supply simple rings without holes. A repeated closing point is optional. extrude(profile,height,color,taper=1,twist=0,steps=1) scales and rotates about the origin. Add intermediate steps for twists.
- box(w,d,h,color,radius=0) and cylinder(r,h,color,n=48) extend upward from z=0. sphere(r,color,n=36) and torus(major,minor,color,n=48,sides=16) center at O. Color is optional #RRGGBB. Use .paint(color) for a whole assembly.
- loft(sections,color,caps=True,loop=False) connects corresponding points on successive 3D rings. Equalize counts and align starting indices and winding first. Planar ends required for caps. Orient rings counterclockwise looking against travel. loop connects last section to first, omitting caps.
- lathe(profile,color,n=48,loop=False,caps=True) revolves (radius,z) pairs about Z, ordered from bottom to top along the outside. Only endpoints may have radius zero. Include at least two off-axis samples. To form a bore continue down the inner wall with loop=True, omitting a duplicated endpoint.
- sweep(profile,path,color,scale=lambda t:1,roll=lambda t:0,up=None,caps=True) transports an XY ring along an open 3D path. up specifies the initial local X reference. scale and roll receive normalized sample index. Avoid reversals and radii wider than a bend. tube(path,radius,color,n=12,**kwargs) sweeps a circle.
- surface(fn,nu=24,nv=16,color=...) samples fn(u,v) over the unit square. patch(bottom,top,left,right,color) interpolates four sampled boundaries with Coons blending. Bottom and top run left to right, sides bottom to top. Match opposite sample counts and corner positions. Both produce sheets. Avoid collapsed corners.
- mesh(vertices,faces,color,name="part") accepts ordered index loops, zero based. Keep outward winding. Use triangles for warped surfaces. Nonplanar quads usually split across 0–2. Larger simple polygons use ear clipping.

## From part to assembly

All placement methods return new values. Save the result. part.bounds gives min and max corners. part.move(x=0,y=0,z=0) translates. part.turn(degrees,axis=Z,pivot=O) rotates about a world line. group(base=a, lid=b) prefixes all ports and mesh names. part.select("base") isolates that branch with its full names.

- Inspect part.ports or fetch part["top"]. A Frame(origin=O,normal=Z,x=None) is a plane with a local X direction. f.point(x,y,z) maps local offsets into world coordinates. Use part.port("socket",Frame(...)) to add or replace a named attachment.
- Boxes expose front, back, left, right, bottom and top. Cylinders, extrusions and capped lofts expose bottom and top at sample means, plus bottom_rim and top_rim. Lathes and spheres expose axial endpoints. For arbitrary polygons call part.face(face_index,component=0) or part.edge(face_index,edge_index,component=0) for a Frame or Seam. component indexes part.meshes.
- child.mate("bottom",parent["top"],twist=0,gap=0,opposed=True) returns the positioned child alone. The origin coincides, normals oppose, X axes align. Positive gap moves along the target normal. Twist rotates about that normal. Set opposed=False to align normals.
- parent.join("lid",child,"bottom","top",gap=.1) returns both pieces. Target can also be a Frame or Seam. Access the new child through result["lid/top"]. Join a completed assembly the same way using a path as source. Choose unique child names.
- Sheet seams u0 and u1 run along increasing v. v0 and v1 run along increasing u. For arbitrary shared samples use Seam(points,normal=Z). child.stitch("v0",parent["v1"],fold=30,reverse=False,tol=1e-7) aligns chords and checks **every** point. join dispatches automatically for Seam targets. Use reverse to reverse target order. For a straight seam, normal sets sheet roll and positive fold rotates about the directed target edge. A curved seam fixes roll by its geometry. Reuse its exact samples and order. Rim seams use the last distinct sample as the chord end.
- Placement is rigid. Contacts remain separately editable meshes, with no boolean fusion, collision resolution or automatic deformation. build(t) should rebuild from parameters for dependent edits. For an exploded view drive gap from t and keep nested details in the moving child.

## Attach detail to an equation

Use tangent(fn,u,v) to place a part on a curved surface. It approximates the local X direction from increasing u, and the normal from the cross product of the u and v derivatives. Reverse one parameter to flip the normal. It samples the equation independently of tessellation. Keep the underlying mesh fine enough to avoid a visible gap.

```python
from illustrastra import cylinder, surface, tangent
def roof(u,v):
    return 4*u, 2*v, 2*u*(1-u)
scene = surface(roof,32,8,"#3a7378")
for k in range(5):
    mount = tangent(roof, .1+.2*k, .5)
    scene = scene.join(f"stud{k}", cylinder(.09,.13,"#ffaf45"), "bottom", mount)
```
