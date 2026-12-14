---
title: Claude of Tanks
tagline: TypeScript armored-vehicle ballistics module with articulated hull/turret/gun plate tracing, closed-cell clipping, and deterministic coplanar tie-breaking.
kind: library
category: gameplay-physics
tags:
  - ballistics
  - raycasting
  - typescript
  - tank-armor
  - gameplay-physics
  - collision
  - threejs
license: MIT
repo_url: https://github.com/Kevin-Liu-01/Claude-of-Tanks
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/Kevin-Liu-01/Claude-of-Tanks.git
author:
  github: Kevin-Liu-01
  name: Kevin Liu
  url: https://github.com/Kevin-Liu-01
agent_prompt: |
  Study `Kevin-Liu-01/Claude-of-Tanks` before editing files in the user's repository.
  1. Read the repository README and verify the MIT license terms.
  2. Inspect the plate-level armor tracing and aim wrapper sources:
     - `src/sim/armor.ts` (`ArmorPlate`, `ArmorPlateIntersection`, `buildFrames`, `breakCoplanarTies`, `intersectConvexCell`, `traceCollisionShell`, `finishFrameHit`, `intersectQuad`, `intersectConvexPlate`, `intersectPlatePolygon`, `intersectAABB`, `tracePlates`, `traceTank`, `queryAimArmor`)
     - `src/sim/aimPenetration.ts` (`aimPenRatio`)
  3. Ask the user whether they want to port this articulated armor tracer into their Three.js/TypeScript vehicle combat game and what penetration formula (KE/CE effective thickness, ricochet, ERA consumption) they want behind the evaluator hook, confirming before overwriting files or adding packages.
  4. Preserve critical geometric invariants: inverse-transforming world segments into each articulated frame (preserving dimensionless parameter `t ∈ [0, 1]`), front-face rejection `D·n >= -1e-9`, exact outline dispatch (legacy quad vs. open-edge convex vs. finite-stock with `excludedEdges` and finite-edge distance check `<= 1e-7`), spent-ERA filtering without mutating the snapshot, and stable tie-run sorting (`Δt < 1e-6 / max(L, 1e-9)` prioritizing ERA > external > spaced > main > other > thicker > name).
  5. Verify with unit tests: trace `(0, 1, 1) -> (1.5, 1, -1)` against a 2×2 finite-stock main plate (`KE=50 mm`, `excludedEdges=[]`) and assert `t = 0.5`, `P = (0.75, 1, 0)`, incidence angle `≈36.86989765°`, reverse-trace miss, edge-exclusion boundary hits/misses, and coplanar ERA-before-main tie resolution.
verify_note: Reviewed Kevin-Liu-01/Claude-of-Tanks src/sim/armor.ts and src/sim/aimPenetration.ts plate tracing and coplanar sorting logic.
---

> Open-source project by **[Kevin-Liu-01](https://github.com/Kevin-Liu-01)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Standard physics-engine mesh colliders are great for bouncing vehicles off rocks, but they fall apart when you want authentic **composite armor, ERA blocks, spaced skirts, articulated turrets, and sloped effective-thickness ballistics**. Triangle soups produce double hits along shared seams, struggle with coplanar reactive armor layered directly over main hull plates, and rarely report clean ordered penetration stacks.

**Claude of Tanks** implements a pure TypeScript **plate-level armor tracer** that shoots finite ballistic segments through articulated hull, turret, and gun-mantlet coordinate frames, merges closed-cell convex solids, deduplicates coplanar seam sheets, and emits a deterministically ordered contact stack ready for any penetration/damage evaluator. For Directed Games builders creating vehicular combat, mech damage models, or destructible-plating games in Three.js/WebGPU, this module provides clean, allocation-light geometry math you can adopt directly.

## Technical Architecture & Key Source Files

The ballistic query pipeline lives cleanly in `src/sim/armor.ts` with a thin aim-indicator wrapper in `src/sim/aimPenetration.ts`:

- **Articulated frame builder & contact types** ([`ArmorPlate`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L73-L99), [`ArmorPlateIntersection`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L225-L248), [`buildFrames`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L394-L448)): Constructs invertible world transforms for hull (YXZ Euler + translation + scale), turret (pivoted around turret ring or explicit matrix), and gun-follow plates (pivoted on gun elevation). Because affine transforms preserve the dimensionless segment parameter `t ∈ [0, 1]`, hits across all three frames sort directly on a single timeline.
- **Exact planar outline dispatchers** ([`intersectQuad`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L760-L795), [`intersectConvexPlate`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L798-L842), [`intersectPlatePolygon`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L845-L897), [`intersectAABB`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L919-L939)): Rejects backfacing or grazing rays (`D·n >= -1e-9`), solves `t = (v0 - F)·n / (D·n)`, and branches across legacy quads, open-edge convex polygons (`S >= -1e-7·ℓ`), and finite-stock plates with `excludedEdges`—applying a clamped finite-segment distance test (`<= 1e-7`) whenever any signed edge area is slightly negative so sharp acute plate corners never produce false hits.
- **Closed convex cell clipping** ([`intersectConvexCell`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L537-L572), [`traceCollisionShell`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L654-L713)): Clips `[0, 1]` against outward half-spaces for volumetric armor cells, merges overlapping/touching intervals within `1e-6`, and emits both entry face and merged exit parameter.
- **Coplanar tie-breaking & full vehicle trace** ([`breakCoplanarTies`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L475-L529), [`finishFrameHit`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L727-L751), [`tracePlates`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L1262-L1308), [`traceTank`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L1492-L1534), [`queryAimArmor`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/armor.ts#L1552-L1578), [`aimPenRatio` in `aimPenetration.ts`](https://github.com/Kevin-Liu-01/Claude-of-Tanks/blob/87a56ad799107d7dfd6e1bd369638502dc5ff187/src/sim/aimPenetration.ts#L9-L39)): Deduplicates coplanar `surfaceGroup` hits within `1e-6` local units, filters spent ERA read-only, groups nearly-simultaneous contacts (`Δt < 1e-6 / max(L, 1e-9)`), and stably ranks `ERA → external → spaced → main → other`, then descending physical thickness and ascending name, before passing the ordered stack to the caller's penetration evaluator.

## Integration & Implementation Playbook

1. **Author plates with consistent CCW outward winding:** Define planar, convex plate polygons in model-local meters with separate `physical`, `KE`, and `CE` millimeter ratings, plate kind (`era`, `external`, `spaced`, `main`, etc.), and optional `surfaceGroup` / `excludedEdges` metadata.
2. **Pass explicit pose matrices and read-only ERA state:** Feed your engine's exact world transforms for hull, turret, and gun frames into the tracer (don't assume upstream Euler angle units when porting), alongside a read-only set of already-detonated ERA plate names. Queries must stay pure—only your hit-resolution step spends ERA.
3. **Preserve local-vs-world distinction on every hit:** Transform world endpoints `(start, end)` into each frame once, compute intersection with unnormalized `D = localEnd - localStart` and incidence angle `acos(clamp(-normalize(D)·n, 0, 1))` in degrees, then store *both* frame-local and world-transformed points/normals so attached decals or spall cones stay glued to rotating turrets.
4. **Enforce tolerance-padded AABBs:** If adding broadphase AABBs per plate, expand bounds by the outline tolerance before slab clipping (`|D_axis| < 1e-12` treated as parallel) so valid edge hits aren't culled early.
5. **Plug in your own penetration model cleanly:** Keep the tracer decoupled from shell ballistics. For an initial prototype, evaluate single-plate effective thickness `E = T / cos(θ)` (impassable when `cos(θ) <= 0`), then layer normalization, ricochet angles, spaced-armor air gaps, and composite KE/CE degradation cleanly on top of the ordered contact stack.

## Performance Budget, Trade-offs & Verification

- **Complexity & allocation profile:** Tracing `P` plates with `V` total vertices and `H` hits runs in `O(P + V)` outline work (or `O(V·E)` with linear edge-exclusion scans), `O(P·H)` surface-group deduplication, and `O(H log H + Σr²)` tie-run sorting over small coplanar runs `r`. Per-frame scratch is constant plus `O(H)` output records.
- **Common pitfalls:** Reversed polygon winding silently failing `D·n >= -1e-9` front-face checks; omitting the finite-edge distance check causing phantom hits off acute polygon tips; mismatched `surfaceGroup` or frame IDs producing duplicate double-armor hits; and storing world hits inside a rotating turret's local space causing floating impact decals.
- **Verification checks:**
  - *Core geometry fixture:* Define a finite-stock main plate `(0,0,0), (2,0,0), (2,2,0), (0,2,0)` (`excludedEdges=[]`, `KE=50 mm`) at identity and trace `(0,1,1) -> (1.5,1,-1)`. Assert 1 hit at `t = 0.5` (`1e-12` tolerance), `P = (0.75, 1, 0)`, `cos(θ) = 0.8`, angle `≈36.86989765°` (`1e-8°`), aim distance `1.25 m`, and effective thickness `62.5 mm` (`62` fails, `62.5` passes).
  - *Direction & edge exclusion:* Reversing endpoints must return zero hits; ending at `P` must return `t = 1`. On a unit square at `z = 0`, shooting normally at `x = 1 + 5e-7, y = 0.5` must hit with `convexPolygon = false` (legacy quad tolerance) and miss with `convexPolygon = true`; at exact `x = 1`, `excludedEdges = []` hits while excluding edge `1` misses.
  - *Tie-breaking & spent ERA:* For synthetic `main` + `ERA` contacts on a `1 m` ray, assert `main` stays first at `Δt = 1e-6` while `ERA` jumps ahead at `Δt = 5e-7`; mark the front ERA spent and verify only the rear main plate remains.

## Source & Licensing

- **Repository:** [Kevin-Liu-01/Claude-of-Tanks](https://github.com/Kevin-Liu-01/Claude-of-Tanks)
- **License:** MIT — permissive for commercial and indie games with upstream attribution.
