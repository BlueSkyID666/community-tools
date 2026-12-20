---
title: TrenchBroom
tagline: Industry-favorite brush-based 3D level editor built on rock-solid double-precision half-space polyhedron clipping and convex CSG.
kind: tool
category: level-design
platforms:
  - universal
  - godot
  - unity
  - unreal
  - threejs
tags:
  - level-editor
  - brush-geometry
  - csg
  - half-space-clipping
  - convex-polyhedron
  - quake-map
  - blockout
license: GPL-3.0
repo_url: https://github.com/TrenchBroom/TrenchBroom
demo_url: ""
image_url: https://raw.githubusercontent.com/TrenchBroom/TrenchBroom/master/www/images/screenshot.png
install_cmd: git clone https://github.com/TrenchBroom/TrenchBroom.git
author:
  github: TrenchBroom
  name: Kristian Duske & TrenchBroom Contributors
  url: https://github.com/TrenchBroom
agent_prompt: |
  Use TrenchBroom as a level-blockout editor (exporting .map/.obj/glTF into your game pipeline) or study TrenchBroom/TrenchBroom's half-space brush clipping & convex subtraction algorithms (respecting GPL-3.0 licensing!).
  1. Read the upstream README and GPL-3.0 LICENSE at https://github.com/TrenchBroom/TrenchBroom FIRST — never copy GPL-3.0 source code into a non-GPL/proprietary game without explicit legal approval from the user.
  2. Inspect the reference geometry architecture in `lib/TbMdlLib/src/Brush.cpp` (`createBrush`, `subtract`, `cloneInvertedFaceAttributesFrom`), `lib/TbMdlLib/include/mdl/Polyhedron_Clip.h` (`sealWithSinglePolygon`, `findNextIntersectingEdge`, `seamOrigin`, `faceWasSplit`), and `lib/TbMdlLib/include/mdl/Polyhedron_CSG.h` (`clipSubtrahend`, `sortPlanes`, `doSubtract`).
  3. Ask the user before adding dependencies or overwriting files; clarify whether they want an asset-import pipeline for TrenchBroom `.map`/`.obj` exports or a clean-room double-precision half-space convex clipper written from scratch in TypeScript/Rust/C++.
  4. Preserve double-precision plane math (`s(p) = n·p - d <= 0` retained), shared unordered-endpoint edge caches for crossing vertices, manifold incidence validation (every edge has 2 opposite half-edges, positive volume, zero surviving untagged world-box seed faces), and atomic commit on validation failure.
  5. Verify with an analytic `[0,2]^3` box seeded inside `[-10,10]^3` clipped by `x + y <= 1` (must produce a triangular prism: 6 vertices, 9 edges, 5 faces, volume `1.0` within `1e-8`), `x + y <= 2` (reusing vertical edges, volume `4.0`), `x <= 2` (`Unchanged`), `x <= 0` (`Empty`), missing box plane (`Incomplete`), and subtracting `[1,3] x [-1,5]^2` from `[0,4]^3` (two closed volume-16 fragments at `x in [0,1]` and `[3,4]`).
verify_note: Reviewed TrenchBroom half-space polyhedron clipping, cap sealing, and convex CSG subtraction in TbMdlLib.
capabilities:
  - level-design
  - procedural-cities
  - character-realism
  - skeletal-rigging
  - living-cities
  - destruction-fracture
  - environmental-interaction
search_terms:
  - level design
  - procedural worlds
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - level editor
  - brush geometry
technology:
  - Godot
  - Unity
  - Unreal Engine
  - Three.js
threejs_integration: ready
related:
  - comfyui-trellis2
  - phantom-camera
  - bitecs
  - camera-controls
---

> Open-source project by **[TrenchBroom](https://github.com/TrenchBroom)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Nothing beats brush-based level editing for fast greyboxing, boomer-shooter architecture, and guaranteed-convex collision hulls. **TrenchBroom** is the gold-standard cross-platform open-source level editor (supporting Quake, Half-Life, Godot via FuncGodot/Qodot, and OBJ/glTF pipelines), powered by a rock-solid **double-precision half-space polyhedron clipper**. Every brush starts as a world-bounds cube repeatedly sliced by its face planes; the exact same solid clipper then drives convex intersection and multi-fragment CSG subtraction without ever producing concave, cracked, or inside-out geometry.

For Directed Games teams blocking out levels in TrenchBroom and importing meshes/convex colliders into Three.js/WebGPU—or engineers building clean-room procedural brush/blockout tools inside **Directed Workbench**—TrenchBroom's half-space representation and manifold validation contract are the canonical blueprint. *(Note: TrenchBroom itself is **GPL-3.0**; use its exported level assets freely, or study the math to write clean-room code—do not paste GPL code into proprietary runtimes.)*

## Technical Architecture & Key Source Files

TrenchBroom's geometry core (`TbMdlLib`) layers plane-set brush management (`Brush.cpp`) atop a half-edge convex polyhedron clipper (`Polyhedron_Clip.h`) and CSG subtracter (`Polyhedron_CSG.h`):

- **Half-space vertex classification & seam sealing:** [`Polyhedron_Clip.h`](https://github.com/TrenchBroom/TrenchBroom/blob/2c08545703ea539d1b35d4701899b751c2ae06df/lib/TbMdlLib/include/mdl/Polyhedron_Clip.h#L75-L494) (`sealWithSinglePolygon`, `findNextIntersectingEdge`, `seamOrigin`, `faceWasSplit`) evaluates every vertex against the cutting plane (`s(p) = n · p - d` using `point_status_epsilon`). Zero vertices above returns `Unchanged` immediately; zero vertices below returns `Empty`. For a genuine cut, it walks adjacent faces, reuses on-plane vertices/edges, inserts strict crossing vertices along cut edges, splits crossed faces, strips the above half, seals the single open boundary loop with one cap polygon tagged to the cutting face, cleans redundant degree-two seam vertices, and reverts split neighbors if seam construction fails.
- **Brush construction & attribute preservation:** [`Brush.cpp`](https://github.com/TrenchBroom/TrenchBroom/blob/2c08545703ea539d1b35d4701899b751c2ae06df/lib/TbMdlLib/src/Brush.cpp#L380-L1294) (`createBrush`, `subtract`, `cloneInvertedFaceAttributesFrom`) initializes a world-bounds box, sorts and applies each face plane, validates that no untagged world-box seed face survives (flagging unbounded/incomplete brushes), heals short edges, and maps original or inverted cutter material/UV attributes onto surviving and newly sliced faces.
- **Convex CSG subtraction (`A \ B`):** [`Polyhedron_CSG.h`](https://github.com/TrenchBroom/TrenchBroom/blob/2c08545703ea539d1b35d4701899b751c2ae06df/lib/TbMdlLib/include/mdl/Polyhedron_CSG.h#L46-L317) (`clipSubtrahend`, `sortPlanes`, `bestIt`, `doSubtract`) first clips a copy of cutter $B$ by $A$'s planes (returning $A$ untouched if disjoint). It then orders trimmed $B$'s planes (favoring axis-aligned and opposing-normal pairs) and iteratively slices the remaining solid: each flipped cutter plane emits a convex exterior fragment while the original plane trims the remainder, discarding the final interior piece that lies inside all of $B$.

## Integration & Implementation Playbook

1. **Use double precision for all plane & intersection math:** Represent every face plane with a normalized outward unit normal $n$ and offset $d$ in world units (`retained: n · p - d <= 0`). Even if your renderer uploads `Float32Array` vertices, run clipping in `float64` to prevent cracks on slanted or iterated cuts.
2. **Cache crossing vertices by unordered edge endpoint IDs:** When clipping polygon loops cleanly in a new implementation, compute $t = s(a) / (s(a) - s(b))$ and insert `a + t * (b - a)` into a map keyed by `(min(a, b), max(a, b))` so both polygons sharing that edge receive the exact same vertex ID with zero T-junctions.
3. **Construct the cap from unmatched directed boundary edges:** After removing duplicate consecutive IDs and degenerate `< 3`-vertex loops, collect all directed edges lacking an opposite twin; reversed, they must form a single simple cycle whose Newell normal points along $+n$. Tag that cap loop with the cutting face ID.
4. **Validate manifold topology before committing:** Before publishing a rebuilt brush to rendering and physics collision, assert: every edge has exactly two opposite incidences, every face has positive area, total solid volume is positive, and zero untagged world-box seed faces remain. On failure (`Empty`, `Incomplete`, or invalid seam), reject atomically without mutating the prior valid brush.
5. **Preserve shared collinear subdivisions & start with explicit tolerance:** Start with $\epsilon = 10^{-8}$ world units for coordinates within `[-100, 100]` (`s > eps` above, `s < -eps` below), reuse on-band vertices without shifting them, and never delete a degree-two vertex from one face loop without deleting it from its incident neighbor.

## Performance Budget, Trade-offs & Verification

- **Complexity per cut:** With hash-map edge caching, each cut runs in $O(V + E)$ time and scratch space. Since a convex polyhedron after $j$ cuts obeys Euler's bounds $F \le 6 + j$ and $E \le 3F - 6$, a 64-plane brush needs at most 13,632 polygon-edge visits across its entire rebuild—sub-millisecond even in TypeScript.
- **Common pitfalls:** Computing edge intersections independently per face creates microscopic cracks and non-manifold edges. Allowing a world-box seed face to coincide with an input plane without tagging it triggers false `Incomplete` errors. Bad plane ordering during subtraction multiplies sliver fragments—verify volume conservation across all output fragments.
- **Verification checks:**
  - *Triangular prism & edge-reuse fixtures:* Seed `[-10, 10]^3`, apply the six planes of `[0, 2]^3`, then clip by `x + y <= 1`. Assert 6 vertices, 9 edges, 5 faces, cap cycle `(1,0,0), (0,1,0), (0,1,2), (1,0,2)`, and volume `1.0` within `1e-8` (with `x = 2` and `y = 2` gone). Repeat with `x + y <= 2` (reusing two vertical edges): assert 6 vertices, 9 edges, 5 faces, volume `4.0`.
  - *Degenerate & incomplete guards:* On `[0, 2]^3`, clipping by `x <= 2` must return `Unchanged`, `x <= 0` must return `Empty`, and omitting one box plane must return `Incomplete` with no mesh committed.
  - *CSG subtraction conservation:* Subtract `[1, 3] × [-1, 5]^2` from `[0, 4]^3`: assert exactly two closed fragments with X extents `[0, 1]` and `[3, 4]`, each volume `16.0` within `1e-8`, and zero positive-volume overlap.

## Source & Licensing

- **Repository:** [TrenchBroom/TrenchBroom](https://github.com/TrenchBroom/TrenchBroom)
- **License:** **GPL-3.0** — TrenchBroom is copyleft open source. You can freely use TrenchBroom as a level-authoring tool to build and export assets for commercial/closed-source games, **but** copying or linking TrenchBroom's C++ source code into your game requires complying with GPL-3.0 terms (or implementing clean-room geometry code independently).
