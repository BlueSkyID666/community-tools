---
title: OpenFracture
tagline: Real-time planar mesh fracturing and constrained cap triangulation for destructible props, debris shards, and dual-material breakable geometry.
kind: library
category: mesh-processing
platforms:
  - unity
tags:
- mesh-fracture
- destruction
- mesh-slicing
- triangulation
- geometry
- csharp
- unity
- threejs-port
license: MIT
repo_url: https://github.com/dgreenheck/OpenFracture
demo_url: ""
image_url: https://user-images.githubusercontent.com/3814912/148176407-a0c49ba0-c704-4b60-89a3-cea47175b6c2.gif
install_cmd: git clone https://github.com/dgreenheck/OpenFracture.git
author:
  github: dgreenheck
  name: Dan Greenheck
  url: https://github.com/dgreenheck
agent_prompt: |
  Integrate OpenFracture or port its planar mesh fracturing and cap triangulation pipeline from https://github.com/dgreenheck/OpenFracture into my game project.
  1. Read the upstream README and MIT LICENSE first.
  2. Inspect `Runtime/Scripts/Fragment/Fragmenter.cs` (`Fracture`, `FractureAsync`, `CreateFragment`), `MeshSlicer.cs` (`Slice`, `SplitTriangles`, `FillCutFaces`, `LinePlaneIntersection`), `FragmentData.cs` (`AddCutFaceVertex`, `WeldCutFaceVertices`), and `ConstrainedTriangulator.cs` (`Triangulate`, `ApplyConstraints`, `DiscardTrianglesViolatingConstraints`).
  3. Ask before adding dependencies or overwriting existing geometry/physics files, and confirm whether we are installing the Unity C# library directly or porting the planar slicer to Three.js/TypeScript or another target stack.
  4. Preserve separate exterior (slot 0) and interior cap (slot 1) submeshes, keep exterior and cap vertices unwelded across attribute seams, orient top caps toward `-n` and bottom caps toward `+n`, and treat failed cuts transactionally so the parent mesh remains intact.
  5. Verify with a closed tetrahedron cut fixture (`o=(0,1,0)`, `n=(1,0,0)`): confirm 6 exterior + 2 interior triangles per child, exact interpolated edge hit `(0,0,1)` and UV `(0.5,0.5)`, outward cap normals, watertight edges, and a 2-cut FIFO test preserving clipped interior faces in slot 1.
verify_note: Reviewed dgreenheck/OpenFracture FIFO fragmenter, planar mesh slicer, and constrained cap triangulator at commit 6d0ddff.
capabilities:
  - destruction-fracture
  - mesh-cutting
  - voronoi-fracture
  - physics-interaction
search_terms:
  - destructible buildings
  - real-time mesh fracture
  - Voronoi shattering
  - breakable props
  - environmental destruction
technology:
  - "C#"
  - Unity
threejs_integration: reference
feature_compat:
  voronoi-fracture: requires-port
related:
  - three-bvh-csg
  - meshshears
  - manifold
  - rapier
---

> Open-source project by **[dgreenheck](https://github.com/dgreenheck)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Destructible crates, shattering pillars, and sliced props add tactile weight to action games, yet pre-authoring fractured variations for every asset bloats production pipelines and disk budgets. **OpenFracture** implements runtime planar mesh splitting: it iteratively bisects a mesh through local bounding-box centers, interpolates surface normals and UVs cleanly across cut edges, and caps newly exposed cross-sections into a dedicated interior material slot using constrained triangulation.

Although authored in C# for Unity, OpenFracture's core geometry pipeline is engine-agnostic and clean to port into TypeScript/Three.js, Rust, or custom WebGPU geometry builders—making it directly useful in Directed Workbench workflows or browser-based physics sandboxes that need on-demand breakable props with distinct exterior and cross-section textures.

## Technical Architecture & Key Source Files

OpenFracture splits destruction into four modular stages—queue orchestration, plane classification and triangle clipping, cap vertex welding, and 2D constrained triangulation:

- **FIFO Fragment Driver & Options:** [`Fragmenter.cs`](https://github.com/dgreenheck/OpenFracture/blob/6d0ddff64173193f024638c2de2dbeb8a2525965/Runtime/Scripts/Fragment/Fragmenter.cs#L24-L177) implements both synchronous (`Fracture`) and coroutine-paced (`FractureAsync`) splitting loops, computing each fragment's local AABB center (`sliceOrigin`) and sampling random cut-plane normals across enabled axes configured in [`FractureOptions.cs`](https://github.com/dgreenheck/OpenFracture/blob/6d0ddff64173193f024638c2de2dbeb8a2525965/Runtime/Scripts/Options/FractureOptions.cs#L8-L49). Completed fragments are instantiated via [`CreateFragment`](https://github.com/dgreenheck/OpenFracture/blob/6d0ddff64173193f024638c2de2dbeb8a2525965/Runtime/Scripts/Fragment/Fragmenter.cs#L207-L259).
- **Dual-Slot Planar Mesh Slicer:** [`MeshSlicer.cs`](https://github.com/dgreenheck/OpenFracture/blob/6d0ddff64173193f024638c2de2dbeb8a2525965/Runtime/Scripts/Fragment/MeshSlicer.cs#L19-L204) classifies both ordinary and prior-cap vertex buffers against the cutting plane (`Slice`, `SplitTriangles`), keeping earlier cut caps intact inside submesh slot 1 when subsequent planes intersect them. Mixed-side triangles are cyclically rotated to put the lone vertex last without flipping winding, split via [`LinePlaneIntersection`](https://github.com/dgreenheck/OpenFracture/blob/6d0ddff64173193f024638c2de2dbeb8a2525965/Runtime/Scripts/Fragment/MeshSlicer.cs#L260-L317) into two triangles on the paired side and one on the lone side, and bridged by [`FillCutFaces`](https://github.com/dgreenheck/OpenFracture/blob/6d0ddff64173193f024638c2de2dbeb8a2525965/Runtime/Scripts/Fragment/MeshSlicer.cs#L70-L132).
- **Fragment Buffers & Cap Welding:** [`FragmentData.cs`](https://github.com/dgreenheck/OpenFracture/blob/6d0ddff64173193f024638c2de2dbeb8a2525965/Runtime/Scripts/Fragment/FragmentData.cs#L5-L314) maintains separate vertex lists for exterior geometry and current cut caps (`SlicedMeshSubmesh`, `AddCutFaceVertex`) so sharp cap normals and planar interior UVs never bleed into smooth exterior seams. [`WeldCutFaceVertices`](https://github.com/dgreenheck/OpenFracture/blob/6d0ddff64173193f024638c2de2dbeb8a2525965/Runtime/Scripts/Fragment/FragmentData.cs#L195-L245) merges coincident cut endpoints and remaps boundary constraints prior to triangulation.
- **Constrained Cap Triangulator:** [`ConstrainedTriangulator.cs`](https://github.com/dgreenheck/OpenFracture/blob/6d0ddff64173193f024638c2de2dbeb8a2525965/Runtime/Scripts/Fragment/ConstrainedTriangulator.cs#L65-L510) projects welded contour vertices to a normalized 2D plane (`Triangulate`), recovers cut edges by flipping intersecting diagonals (`ApplyConstraints`, `RemoveIntersectingEdges`), prunes exterior/hole triangles using directed boundary edges (`DiscardTrianglesViolatingConstraints`), and reuses the resulting index topology for both children with opposite winding and inverted normals.

## Integration & Implementation Playbook

1. **Validate Input Topology & Material Slots:** Require closed, consistently wound triangle meshes with per-vertex positions, normals, and UVs. Map submesh slot `0` to exterior faces and slot `1` to interior faces; seed a FIFO queue with the source mesh snapshot.
2. **Compute Local Cut Plane & Signed Distances:** Dequeue the oldest fragment, compute its local AABB midpoint `o`, normalize a nonzero cut normal `n`, and evaluate `d(p) = n · (p - o)` for every vertex. Start with tolerance `ε = 1e-6 × AABB_diagonal`; in a defensive port, reject zero normals or planes that graze referenced vertices within `ε` rather than risking degenerate clips.
3. **Clip Mixed Triangles Transactionally:** Copy same-side triangles directly to their child submesh. For each mixed triangle, compute both edge-plane intersection fractions `t = d(a) / (d(a) - d(b))` before emitting geometry—interpolating position, UV, and renormalized normal at `t`. Emit two triangles to the paired side, one to the lone side, and append distinct cap vertices plus oppositely oriented contour edges for top and bottom children.
4. **Weld & Triangulate Cross-Section Caps:** Weld only cap vertices (never merging across exterior attribute seams). Walk the directed segment graph into closed loops (in a minimal browser port, require degree-2 vertices and ear-clip simple planar loops, or port the full constrained Delaunay flip pass for concave/holed sections).
5. **Assign Planar Interior UVs & Publish Shards:** Project `p - o` onto an orthonormal tangent basis `(u, v)` on the cut plane, apply UV scale and offset, orient the top cap toward `-n` and bottom cap toward `+n`, and append cap triangles to slot `1`. Verify non-empty index counts (do not rely solely on submesh slot count) before spawning render meshes and optional convex physics hulls.

## Performance Budget, Trade-offs & Verification

- **Work & Memory Scaling:** For `V` vertices, `T` triangles, and `S` intersected triangles, one cut performs `V` plane evaluations, `T` triangle classifications, up to `2S` line-plane intersections, and up to `8S` new pre-weld vertex records across both children. A naive linear weld over `2S` top cap points performs `O(S²)` comparisons—swap in a spatial hash grid when slicing high-poly meshes. Packed vertex/index storage runs ~32 bytes per vertex (pos + normal + UV as `float32`) plus 12 bytes per triangle (`uint32` indices).
- **Common Pitfalls:**
  - *Silent dropped faces:* If either intersection on a mixed triangle fails, upstream emits zero triangles for it—log intersection failures and treat cuts transactionally so the parent mesh stays intact on failure.
  - *Inverted interior lighting:* Reversed winding turns caps inside out; compare each cap triangle's geometric cross product against `-n` (top) and `+n` (bottom).
  - *Empty child spawning:* Upstream checks submesh slot presence rather than non-zero index counts; always verify actual triangle count before creating physics bodies or draw calls.
- **Verification Checklist:**
  - Slice a closed outward-wound tetrahedron `A=(1,0,0)`, `B=(1,2,0)`, `C=(-1,0,2)`, `D=(-1,0,-2)` (`UV(A)=(0,0)`, `UV(C)=(1,1)`) through `o=(0,1,0)` with `n=(1,0,0)`: assert `t = 0.5` on `AC` (`pos=(0,0,1)`, `UV=(0.5,0.5)`), 6 exterior + 2 interior triangles (8 total) per child, and cap normals `(-1,0,0)` / `(1,0,0)`.
  - Run a 2-cut FIFO test (`target = 3`, normal `+X` twice): confirm the second plane cuts the first top child at `x = 0.5` and preserves clipped earlier cap faces in slot `1`.
  - Verify `target = 1` performs zero splits and that a zero normal or coplanar vertex cleanly aborts without corrupting the source mesh.

## Source & Licensing

- **Repository:** [dgreenheck/OpenFracture](https://github.com/dgreenheck/OpenFracture)
- **License:** MIT — free to use, adapt, and port into commercial or indie games with copyright notice retention.
