---
title: "Godot Planet Generator"
tagline: "Cube-sphere quadtree planetary LOD terrain with skirted normal rings, async worker builds, and hole-free sibling swaps."
kind: library
category: worlds-terrain
tags:
  - planet-terrain
  - cube-sphere
  - quadtree
  - lod
  - godot
  - gdscript
  - procedural-worlds
license: ""
repo_url: "https://github.com/Hoimar/Planet-Generator"
demo_url: ""
image_url: ""
install_cmd: "git clone https://github.com/Hoimar/Planet-Generator.git"
author:
  github: "Hoimar"
  name: "Hoimar"
  url: "https://github.com/Hoimar"
agent_prompt: |
  Before integrating or porting planetary quadtree terrain from `Hoimar/Planet-Generator`, read the upstream `README.md` and check the repository's license file on GitHub.

  Inspect these key GDScript source files:
  - `addons/hoimar.planetgen/scripts/quadtree/cube_quadtree.gd` (`_face_quadtrees`)
  - `addons/hoimar.planetgen/scripts/quadtree/quadnode.gd` (`terrain_job`, `visit`)
  - `addons/hoimar.planetgen/scripts/terrain/patch_data.gd` (`manager`)
  - `addons/hoimar.planetgen/scripts/terrain/terrain_patch.gd` (`_process`, `build`, `init_physics`, `calc_normals`, `set_visible`)

  Then integrate into Godot or port the cube-sphere quadtree patch pipeline to Three.js / WebGPU / Rust / C#:
  1. Ask the user before adding dependencies or overwriting existing terrain/planet files.
  2. Generate six face quadtrees (`+/-X`, `+/-Y`, `+/-Z`) whose patches expand by border width `b` (`N = R + 2b`, `F = 1 + 2b/(R - 1)`), accumulate smooth normals on undipped positions, and then radially dip only the outermost perimeter ring once (`BORDER_DIP^s`) to hide T-junction cracks.
  3. Keep a splitting parent visible until all four children complete asynchronously, retain parent meshes while split for instant merges, and tag background jobs with a generation token so cancelled splits can never attach stale patches.
  4. Verify with the `R=3, b=1, BORDER_DIP=0.8, radius=10, MIN_DISTANCE=2` +X root fixture (25 vertices, 96 indices, exact center `(10,0,0)` with `+X` normal, dipped border `(8/sqrt(5), 0, 16/sqrt(5))`, split threshold `distance < 20`), plus 3-of-4 child completion and retreat-cancellation tests.
verify_note: "Reviewed Hoimar/Planet-Generator cube_quadtree, quadnode, patch_data, and terrain_patch scripts at commit a6626b9."
---

> Open-source project by **[Hoimar](https://github.com/Hoimar)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Rendering seamless orbit-to-surface planetary terrain breaks naive sphere meshes immediately: poles pinch, synchronous subdivision hitches frames, and cracks open along LOD boundaries whenever neighboring patches sit at different depths. **Godot Planet Generator** (`Hoimar/Planet-Generator`) offers a remarkably readable cube-sphere quadtree implementation that solves seam normals, crack hiding, and asynchronous streaming without complex cross-face neighbor stitching tables.

For Directed Games developers building space exploration, orbital sandboxes, or seamless planetary worlds in Godot, Three.js, or WebGPU, its architecture shows how an expanded border ring simultaneously provides continuous smooth normals *and* acts as a radially dipped skirt—while a clean 4-state quadnode machine guarantees parents never vanish until all four child meshes finish building on worker threads.

## Technical Architecture & Key Source Files

The system orchestrates six independent cube-face quadtrees, asynchronous patch-generation jobs, and self-visiting rendered patch meshes.

- **Six-face cube-sphere root setup**: [`cube_quadtree.gd#L8-L18`](https://github.com/Hoimar/Planet-Generator/blob/a6626b9d600eebcba909183395e34c319e49369e/addons/hoimar.planetgen/scripts/quadtree/cube_quadtree.gd#L8-L18) (`_face_quadtrees`) spawns one root node per cube face normal (`+/-X`, `+/-Y`, `+/-Z`) at `depth = 1, size = 1` and broadcasts viewer updates down the hierarchy.
- **Atomic quadtree split/merge state machine**: [`quadnode.gd#L13-L89`](https://github.com/Hoimar/Planet-Generator/blob/a6626b9d600eebcba909183395e34c319e49369e/addons/hoimar.planetgen/scripts/quadtree/quadnode.gd#L13-L89) (`terrain_job`, `visit`) drives LOD transitions using a strict distance check (`distance(viewer, managerOrigin + patchLodCenter) < MIN_DISTANCE * s * radius`). Each node computes tangent axes `A = s * (U.y, U.z, U.x)` and `B = s * normalize(U x A)`, shifts child quadrant offsets in scaled space, and places the LOD center on the base sphere (`radius * normalize(C)`). A `SPLITTING` parent stays visible until none of its four children remain `PREPARING`, at which point all four promote together and the parent hides (remaining attached for instant reuse). A `SPLIT` parent merges only when out of range and all four immediate children report `MAY_MERGE`.
- **Expanded-ring mesh synthesis, smooth normals & skirt dipping**: [`patch_data.gd#L21-L40`](https://github.com/Hoimar/Planet-Generator/blob/a6626b9d600eebcba909183395e34c319e49369e/addons/hoimar.planetgen/scripts/terrain/patch_data.gd#L21-L40) (`manager`) and [`terrain_patch.gd#L20-L202`](https://github.com/Hoimar/Planet-Generator/blob/a6626b9d600eebcba909183395e34c319e49369e/addons/hoimar.planetgen/scripts/terrain/terrain_patch.gd#L20-L202) (`_process`, `build`, `init_physics`, `calc_normals`, `set_visible`) sample an expanded grid of `N = R + 2b` points per edge (`F = 1 + 2b / (R - 1)`), project each grid sample onto unit sphere direction `d = normalize(C + (2x/(N-1) - 1)*F*A + (2y/(N-1) - 1)*F*B)`, and displace radially via the user's terrain height function. Smooth normals accumulate area-weighted triangle cross products *before* the outermost ring is radially dipped once by `BORDER_DIP^s`, hiding inter-LOD cracks without distorting interior edge lighting. Raw elevations update shared planet min/max extrema under a mutex to normalize `UV.x`, and optional triangle-mesh colliders build from the dipped geometry and toggle with patch visibility.

## Integration & Implementation Playbook

Key contracts to enforce when integrating into Godot or porting to Three.js/WebGPU:

- **Input validation & transform policy**: Enforce core resolution `R >= 2` and integer border `b >= 0`. Notice that upstream LOD distance adds the planet manager's world translation to the planet-local `patchLodCenter` without applying rotation or scale; if your planet spins or scales dynamically, transform the viewer into planet-local space before distance checks.
- **No cross-face neighbor pointers required**: Because skirts mask T-junctions and the extra sample ring aligns normals across adjacent patches, you do not need neighbor-balancing logic—just keep `UV.x` normalization guarded against zero-width elevation ranges (`UV.x = 0`).
- **Stale-job cancellation safety**: Tag every queued patch build with a monotonically increasing node generation token so completed jobs returning after an early camera retreat are discarded harmlessly.

Implementation steps:

1. **Initialize the six face roots**: Spawn root nodes for `+/-X`, `+/-Y`, `+/-Z` with your planet radius, maximum depth (e.g., `6`), `R = 17`, `b = 1`, `BORDER_DIP = 0.99`, and `MIN_DISTANCE = 2`, queuing each initial patch in `PREPARING`.
2. **Build expanded patch meshes off-thread**: Index vertices as `x * N + y`. Triangulate each cell consistently with your target renderer's front-face winding, compute area-weighted smooth normals on the undipped mesh, dip perimeter vertices exactly once (avoiding double-dipping the four corners), assign elevation `UV.x`, and optionally prepare collision arrays.
3. **Drain completions on the main thread**: Discard jobs whose generation token no longer matches the node. Activate root patches immediately; place completed child patches in `WAITING` without attaching them to the scene graph yet.
4. **Visit attached patches deepest-first**: On each frame (after draining completions), traverse a snapshot of attached patches (including hidden `SPLIT` parents) deepest-first so leaf nodes transition to `MAY_MERGE` before parents evaluate merges. Promote children atomically only when all four are ready; on merge, increment generation tokens, abort/drop child jobs, free child meshes, and unhide the retained parent.

## Performance Budget, Trade-offs & Verification

- **Per-patch compute & memory cost**: Building one patch runs `N^2` terrain noise evaluations and `2 * (N - 1)^2` triangle cross products. With float32 position, normal, and UV attributes plus uint32 indices, each patch uses `32*N^2 + 24*(N - 1)^2` bytes—about **19.3 KB** at `R = 17, b = 1` (`N = 19`), before engine staging copies or physics colliders. Retaining split parents means a parent plus four children can hold five live payloads simultaneously. Profile terrain sampling, normal synthesis, worker wait latency, GPU upload, and peak live mesh count across orbital flybys.
- **Trade-offs & risks**:
  - *Visible holes or pop-in*: Point to premature parent hiding; assert parents only hide after all four siblings are `WAITING`/ready.
  - *Elevation UV seams*: Because shared planet min/max extrema mutate as deeper patches discover higher peaks or deeper trenches, patches built earlier may carry slightly different `UV.x` ranges; prefer deterministic analytical elevation bounds if exact biome-LUT continuity is required.
  - *Threshold chatter*: A single strict split/merge cutoff (`distance < MIN_DISTANCE * s * radius`) can thrash when a camera hovers right on the boundary; instrument split/merge churn before adding merge hysteresis.
- **Verification checks**:
  - *Exact `+X` root fixture*: Set `R = 3, b = 1, BORDER_DIP = 0.8, radius = 10, MIN_DISTANCE = 2` at origin with raw elevation `d.z` mapped to constant radius `10` (`N = 5, F = 2, A = +Z, B = -Y`). Assert exactly `25` vertices and `96` indices, center vertex `(2, 2)` at `(10, 0, 0)` with normal `+X`, dipped edge vertex `(4, 2)` at `(8/sqrt(5), 0, 16/sqrt(5))` within `1e-6`, no split when viewer sits at `(30, 0, 0)` (exact distance `20`), and a split triggered at `(29, 0, 0)`.
  - *Async state-machine checks*: Finish 3 of 4 children and verify the parent stays the sole visible mesh; finish the 4th and assert atomic swap; retreat mid-split and inject a late stale job completion to verify zero leaked child attachments; confirm changing `BORDER_DIP` never alters interior vertex normals; verify equal-depth neighboring cube faces sample identical unit directions along their shared undipped core edge.

## Source & Licensing

- **Repository**: [https://github.com/Hoimar/Planet-Generator](https://github.com/Hoimar/Planet-Generator)
- **License**: Not specified in registry metadata — verify the upstream repository's license terms on GitHub before commercial or game redistribution.
