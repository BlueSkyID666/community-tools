---
title: MapGenerator
tagline: Procedural TypeScript city and building generator using tensor-field streamlines, planar face extraction, parcel subdivision, and 3D mesh export.
kind: library
category: level-design
platforms:
  - universal
  - threejs
tags:
  - procgen
  - city-generator
  - tensor-fields
  - buildings
  - level-design
  - typescript
  - stl-export
license: LGPL-3.0
repo_url: https://github.com/ProbableTrain/MapGenerator
demo_url: ""
image_url: https://repository-images.githubusercontent.com/252236610/f74e6a80-8ad5-11ea-95b0-c612a7ac42cb
install_cmd: git clone https://github.com/ProbableTrain/MapGenerator.git
author:
  github: ProbableTrain
  name: ProbableTrain
  url: https://github.com/ProbableTrain
verify_note: Reviewed ProbableTrain/MapGenerator tensor-field street tracing, planar graph face extraction, lot subdivision, and building mesh extrusion.
agent_prompt: |
  You are helping a game developer study, integrate, or cleanly port techniques from ProbableTrain/MapGenerator (https://github.com/ProbableTrain/MapGenerator) into a browser/Three.js/WebGPU or native procedural city generator.
  1. Read the repository README and LGPL-3.0 LICENSE first. Advise the user on LGPL-3.0 obligations (especially for bundled JS/TS web builds) before copying code directly, and offer a clean-room implementation of the algorithms if they need permissive licensing.
  2. Inspect the key TypeScript sources:
     - Tensor-field streets: src/ts/impl/tensor_field.ts, src/ts/impl/basis_field.ts, src/ts/impl/integrator.ts, src/ts/impl/grid_storage.ts, src/ts/impl/streamlines.ts
     - Street graph, faces & parcels: src/ts/impl/graph.ts (Node, deleteDanglingNodes, getNodesAlongSegment), src/ts/impl/polygon_finder.ts (stepShrink, stepDivide, getRightmostNode), src/ts/impl/polygon_util.ts
     - Building preview & mesh export: src/ts/ui/buildings.ts, src/ts/model_generator.ts (getSTL, polygonToMesh)
  3. Ask whether the user wants street-network generation only, full parcel subdivision + 3D extruded buildings (e.g., Three.js BufferGeometry/GLB), or both.
  4. Ask before adding dependencies or overwriting existing world-generation files.
  5. Preserve key contracts: decode double-angle tensors via atan2(B, A)/2, enforce half-open bounds [O, O+(W,H)) and rebuilt spatial grids per regeneration, split streets explicitly at intersections before face walking, prune degree-1 dead ends, filter exterior walks by signed area, and check d > h before perspective roof projection.
  6. Verify with the 7-vertex Euler streamline fixture on [0,25)x[0,20), radial tensor check at offset (2,0), and the [0,24]x[0,16] four-street parcel fixture yielding two depth-30 prisms ([4,12]x[4,12] and [12,20]x[4,12], 12 triangles each).
capabilities:
  - level-design
  - procedural-cities
  - weather-precipitation
  - wind-simulation
  - dynamic-sky
  - atmospheric-scattering
  - character-realism
  - skeletal-rigging
search_terms:
  - level design
  - procedural worlds
  - realistic weather
  - dynamic weather
  - photorealistic sky
  - atmospheric scattering
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
technology:
  - Three.js
  - TypeScript
threejs_integration: ready
related:
  - accesskit
  - fantasy-map-generator
  - magicarticulate
  - pages
---

> Open-source project by **[ProbableTrain](https://github.com/ProbableTrain)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Generating believable towns and cities in indie games requires more than tossing boxes onto a rectangular grid—real urban layouts bend smoothly around rivers, radiate from plazas, merge grids at awkward angles, and subdivide irregular city blocks into human-scaled lots. **MapGenerator** is a TypeScript procedural city generator implementing the classic **tensor-field streamline street synthesis** paired with **planar graph face extraction, setback insetting, recursive lot subdivision, and extruded building meshes**.

For Directed Games creators and coding agents designing open-world towns, tabletop strategy maps, or blockout skylines to refine in **Directed Workbench**, MapGenerator provides a clean, end-to-end TypeScript blueprint that runs directly in the browser and exports crisp 3D geometry ready for Three.js or WebGPU rendering.

## Technical Architecture & Key Source Files

MapGenerator splits urban synthesis into two distinct stages under `src/ts/`: continuous tensor-field street tracing and discrete planar parcel/building extraction.

### Blended Tensor-Field Street Generation

Rather than placing roads along a single rigid lattice, MapGenerator blends arbitrary grid and radial basis fields into a smooth unoriented 2D tensor field and traces both orthogonal eigenvector families (major roads and minor cross-streets).

- **Tensor field & basis weights** ([tensor_field.ts#L21-L133](https://github.com/ProbableTrain/MapGenerator/blob/f487e4cee321d105d5b0e14258363fa8b4d004ef/src/ts/impl/tensor_field.ts#L21-L133), [basis_field.ts#L49-L139](https://github.com/ProbableTrain/MapGenerator/blob/f487e4cee321d105d5b0e14258363fa8b4d004ef/src/ts/impl/basis_field.ts#L49-L139)): Rejects sea/river points with a zero tensor, otherwise accumulates weighted double-angle pairs—`(cos 2θ, sin 2θ)` for grid bases and `(dy² - dx², -2*dx*dy)` for radial bases—weighted by `r^(-a)` (smooth) or `max(0, 1 - r)^a` (`r = |p - centre| / size`), with optional Simplex noise rotations for parks and organic districts. Double-angle representation prevents opposite-pointing unit vectors from canceling out; decoding `θ = atan2(B, A) / 2` yields the major axis and its orthogonal minor axis.
- **Streamline integration, spacing grids & loose-end joining** ([integrator.ts#L5-L42](https://github.com/ProbableTrain/MapGenerator/blob/f487e4cee321d105d5b0e14258363fa8b4d004ef/src/ts/impl/integrator.ts#L5-L42), [grid_storage.ts#L18-L156](https://github.com/ProbableTrain/MapGenerator/blob/f487e4cee321d105d5b0e14258363fa8b4d004ef/src/ts/impl/grid_storage.ts#L18-L156), [streamlines.ts#L34-L506](https://github.com/ProbableTrain/MapGenerator/blob/f487e4cee321d105d5b0e14258363fa8b4d004ef/src/ts/impl/streamlines.ts#L34-L506)): Maintains two uniform `dsep`-width spatial grids (one per family) for `3 × 3` neighborhood spacing checks. Each seed grows bidirectional forward/backward fronts (stopping on bounds, water, `dtest` proximity, sharp `streamlineTurned` reversals, or loop closure within `dcirclejoin` after escaping), commits paths with `> 5` vertices, and extends dangling endpoints (`joinDanglingStreamlines`) toward nearby candidate streets within `joinangle`.

### Street-Derived Parcel & Building Extrusion

Once street polylines exist, MapGenerator turns their intersections into closed city blocks, insets lots for sidewalks, recursively slices large blocks into buildable parcels, and extrudes 3D building masses.

- **Intersection graph & dead-end pruning** ([graph.ts#L27-L233](https://github.com/ProbableTrain/MapGenerator/blob/f487e4cee321d105d5b0e14258363fa8b4d004ef/src/ts/impl/graph.ts#L27-L233)): Intersects consecutive street segments, welds nearby vertices within radius `0.001` in a quadtree, orders nodes along each segment, connects consecutive vertices bidirectionally, and recursively strips degree-1 dangling spurs (`deleteDanglingNodes`) before face extraction.
- **Face walking, setback insetting & recursive subdivision** ([polygon_finder.ts#L17-L243](https://github.com/ProbableTrain/MapGenerator/blob/f487e4cee321d105d5b0e14258363fa8b4d004ef/src/ts/impl/polygon_finder.ts#L17-L243), [polygon_util.ts#L123-L220](https://github.com/ProbableTrain/MapGenerator/blob/f487e4cee321d105d5b0e14258363fa8b4d004ef/src/ts/impl/polygon_util.ts#L123-L220)): Walks directed half-edges choosing the smallest nonnegative turn from the backward heading (`getRightmostNode`) to extract rings with `< 20` vertices whose centroid lies on non-park land. Insets blocks by `setback = 4` (via negative JSTS buffer), then recursively splits lots exceeding `2 * minArea` (`minArea = 50`, rejecting slivers with `A < 0.5 * M` or `A / P² < 0.04`) perpendicular to their longest edge with a randomized cut offset `(0.4 + 0.2 * U) * (a + b)` (5% chance to preserve an undivided courtyard/landmark).
- **2.5D roof projection & STL mesh export** ([buildings.ts#L10-L163](https://github.com/ProbableTrain/MapGenerator/blob/f487e4cee321d105d5b0e14258363fa8b4d004ef/src/ts/ui/buildings.ts#L10-L163), [model_generator.ts#L18-L203](https://github.com/ProbableTrain/MapGenerator/blob/f487e4cee321d105d5b0e14258363fa8b4d004ef/src/ts/model_generator.ts#L18-L203)): Assigns building heights (`20 + 20 * U`), projects fast 2.5D preview roofs using `k = d / (d - h)` (`d = 1000 / zoom`), and extrudes separate road, block, and building layers into flat-topped 3D prisms (`polygonToMesh`) scaled by `0.02` for ZIP-packaged STL export.

## Integration & Implementation Playbook

1. **Harden streamline integration & bounds checks in a clean port**: Start with straightforward Euler integration (`h = 2`, `dsep = 8`, `dtest = 6`, `dcirclejoin = 4`, `dlookahead = 12`, `joinangle = π/6`, `pathIterations = 64`) rather than upstream's non-standard 3-tap `RK4Integrator`. Reject out-of-bounds insertions cleanly (instead of snapping them to cell `(0,0)`), validate initial front points, drop rejected tail vertices, rebuild spatial grids on every regeneration, and step connector fractions once through `1.0` using `ceil(length / h)`.
2. **Split segments explicitly and filter exterior faces**: Proximity between streamlines does not automatically create graph vertices—always intersect raw (unsimplified) segments with 2D cross-product tests (`t, u ∈ [0, 1]`), weld within `0.001`, prune degree-1 leaves, rebuild directed adjacency, and filter out the unbounded exterior ring by signed polygon area (keeping clockwise bounded rings in Y-up mathematical XY, flipping sign if using Y-down canvas space).
3. **Avoid heavy GIS dependencies for convex-lot prototypes**: For lightweight WebGPU/Three.js prototypes without JSTS, you can implement inward half-plane intersection for convex blocks and half-plane polygon clipping for recursive lot slicing, reporting and skipping concave/collapsed rings. Notice also that upstream's cutter formula `(0.4 + 0.2 * U) * (a + b)` scales the coordinate *sum* rather than interpolating `a + t*(b - a)`—replace it with proper affine interpolation `lerp(a, b, 0.4 + 0.2 * U)` unless you specifically want upstream translation-sensitive parity.
4. **Emit direct Three.js/GLB prisms**: Triangulate each surviving lot footprint for roof and reversed floor caps, stitch outward-facing wall quads (`2 * m` vertices, `4 * m - 4` triangles per `m`-gon prism), and guard `d <= h` before rendering 2.5D perspective previews.

## Performance Budget, Trade-offs & Verification

- **Memory & scaling**: Two uniform spatial grids over a `256 × 256` world at `dsep = 8` allocate `2,048` buckets. Each 64-round Euler trace performs at most `129` field evaluations and `2,304` bucket scans when checking both families. Naive pairwise street intersection tests `S * (S - 1) / 2` pairs (`4,950` at `S = 100`)—swap in a sweep-line or BVH for metropolis-scale road networks.
- **Common pitfalls**:
  - *Giant overlapping city-wide slabs*: Retaining the exterior unbounded face during half-edge walking extrudes the entire town silhouette as one roof.
  - *Whole-stage fallback surprises*: Upstream falls back across an *entire stage* (`divided → inset → raw faces`) if all lots fail, causing rejected geometry to reappear unexpectedly unless handled per-ring.
  - *Missing intersections after simplification*: Running Douglas-Peucker simplification before planar graph construction shifts vertices off junctions; always build the street graph from raw polylines.
  - *Singular weights at radial centers*: Guard `r == 0` when using smooth `r^(-a)` decay to prevent `Infinity`/`NaN` tensor components.
- **Verification checklist**:
  - **Euler streamline fixture**: On `[0, 25) × [0, 20)` with empty masks/bases, seed `(12, 10)`, `h = 2`, `pathIterations = 3`, `dcirclejoin = 4`, assert the 7-vertex major road at `x = [6, 8, 10, 12, 14, 16, 18], y = 10`. Verify `dsep = 8` spacing passes at exact distance `8.0` and fails at `7.999` across cell boundaries, and verify a radial basis at offset `(2, 0)` (`size = 10, decay = 1`) produces weighted pair `(-3.2, 0)` within `1e-9` and a vertical major axis.
  - **Parcel & extrusion fixture**: Surround `[0, 24] × [0, 16]` with four streets, `setback = 4`, `minArea = 50`, and constant RNG `0.5`. Assert inset `[4, 20] × [4, 12]` (`A = 128, P = 48`) splits along `x = 12` into two depth-`30` prisms (`[4, 12] × [4, 12]` and `[12, 20] × [4, 12]`, `12` triangles each, scaled max Z `0.6`). Verify a `5 × 5` lot survives, `4 × 4` and `100 × 1` slivers fail, and adding an outward dead-end street leaves lots unchanged.

## Source & Licensing

- **Repository**: [https://github.com/ProbableTrain/MapGenerator](https://github.com/ProbableTrain/MapGenerator)
- **License**: LGPL-3.0 — **weak copyleft license**. Dynamically linked or cleanly separated LGPL usage requires preserving user ability to relink/replace the library (which can be tricky in minified/bundled JS web builds); check LGPL-3.0 compliance or write a clean-room implementation of the algorithms for proprietary web games.
