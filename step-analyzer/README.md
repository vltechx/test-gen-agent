# STEP Analyzer

A small learning project: read a STEP file with [build123d](https://github.com/gumyr/build123d) and print the part's volume, surface area, bounding box, solid count, face types and holes. It is separate from `part-analyzer-api/`, which works on STL meshes.

## Run it

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python analyze_step.py samples/plate_two_holes.step
.venv/bin/pytest
```

`make_samples.py` builds the two sample parts in code and writes them to `samples/`. You only need to run it again if you change a part:

- `plate_two_holes.step`: an 80 × 50 × 5 mm plate with two Ø8 through holes.
- `bracket.step`: a 5 mm thick L-bracket with a 5 mm inner fillet and three Ø6 holes.

## STEP vs STL

| | STL | STEP |
|---|---|---|
| What's stored | Triangles only | Exact surfaces (planes, cylinders, splines…), their edges, and how they connect |
| Units | None; you assume mm | Stored in the file. Open CASCADE converts to mm when it reads it |
| A Ø8 hole is… | Many flat triangles that approximate a tube | One cylindrical face with radius 4 and an axis |
| Typical source | Export for 3D printing | Exchange format between CAD programs |

## B-Rep vs mesh

STEP files hold a **B-Rep** (boundary representation). A solid is described by its boundary: **faces**, each lying on an exact mathematical surface, trimmed by **edges**, which meet at **vertices**. Because the surfaces are exact, volume and area are computed from the real geometry, and the model knows *what kind* of surface each face is.

A **mesh** (STL) is only an approximation made of triangles. Anything like "this is a hole of radius 4" has to be guessed from the triangles.

## How this differs from trimesh

| Part Analyzer (trimesh, STL) | STEP Analyzer (build123d, STEP) |
|---|---|
| `trimesh.load(...)` | `import_step(path)` |
| `mesh.volume`, `mesh.area` | `shape.volume`, `shape.area`: exact, not from triangles |
| `mesh.extents` | `shape.bounding_box().size` |
| `mesh.is_watertight`: has to be checked | A solid is closed by definition. Open models simply have no solids |
| `mesh.split()` → separate bodies | `shape.solids()` |
| Triangles all look the same | `face.geom_type` says plane, cylinder, cone, sphere, B-spline, … |
| No notion of holes | Cylindrical faces have a `radius` and an `axis_of_rotation` |

The layers are similar to trimesh, but the kernel underneath is Open CASCADE, the C++ CAD engine also used by FreeCAD. **OCP** is the Python binding to it, and **build123d** is the friendly API on top. `analyze_step.py` calls OCP directly once (`BRepTools.UVBounds_s`) to show what's underneath.

## How holes are detected

A cylindrical face counts as part of a hole when two things are true:

1. **It faces its own axis.** Every face has an outward normal that points out of the material. Inside a hole, that normal points toward the axis. On a pin or boss, it points away.
2. **Its faces wrap all the way around.** Faces that share the same axis line and radius are grouped together, and their angles must add up to 360°. This rules out inner fillets: they face their axis, but only cover 90°.

Limitations: only cylindrical holes are found. Countersinks (cones) and threads are not recognised, and blind holes are counted the same as through holes.
