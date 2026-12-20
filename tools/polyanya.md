---
title: Polyanya
tagline: Exact any-angle planar navmesh pathfinding library in Rust using visibility-cone portal interval search with zero post-smoothing pass required.
kind: library
category: gameplay-physics
platforms:
  - rust
  - universal
tags:
  - pathfinding
  - navmesh
  - any-angle
  - polyanya
  - rust
  - wasm
  - game-ai
license: Apache-2.0
repo_url: https://github.com/vleue/polyanya
demo_url: ""
image_url: https://raw.githubusercontent.com/vleue/polyanya/main/example-mesh.png
install_cmd: cargo add polyanya
author:
  github: vleue
  name: François Mockers (vleue)
  url: https://github.com/vleue
verify_note: Reviewed vleue/polyanya visibility-cone interval search, reflected-goal heuristic, corner-turning promotion, and stall-guard cycle detection.
agent_prompt: |
  You are helping a game developer integrate vleue/polyanya (https://github.com/vleue/polyanya) or port its exact any-angle Polyanya interval search into a Rust, WASM/TypeScript/Three.js, or C++ navigation stack.
  1. Read the repository README and Apache-2.0 LICENSE before reusing or porting code.
  2. Inspect the key Rust source files:
     - Public search API & priority ordering: src/lib.rs (path_on_layers, candidate_polygons, SearchInstance, InstanceStep, SearchNode, total_cmp, mesh_u_grid)
     - Geometry & turning helpers: src/helpers.rs (Vec2Helper, turning_point, intersection_time)
     - Visibility-cone expansion & stall detection: src/instance.rs (STALL_LIMIT, lands_on, clip_to_cone, setup, path_arena, stalled_pops, reconstruct_path, RightNonObservable, LeftNonObservable, add_node, root_history, MAX_CHAINED_EXPANSIONS)
  3. Ask whether the user wants to depend on the `polyanya` Rust crate (native or compiled to WASM for browser games) or port the single-layer planar interval search directly into TypeScript/C#.
  4. Ask before adding dependencies or overwriting existing AI/navigation files.
  5. Preserve key contracts: immutable CCW convex cells with reciprocal full-edge portals and corner flags, right-then-left interval endpoint ordering entering the next cell, reflected-goal heuristic and final-turn test, cone clipping tolerances (+0.01), exact-root lowest-g dominance pruning, and stall-triggered duplicate recording.
  6. Verify with the 5-square U-shaped fixture ((0.1, 1.9) -> (2.1, 1.9) yielding waypoints [(1,1), (2,1), (2.1,1.9)], cells [3,0,1,2,4], length sqrt(1.62)+1+sqrt(0.82)), straight 3-square shortcut, gap rejection at (1.5, 1.5), collinear heuristic check, and stall-limit activation sequence [10, 9, 9.5, 10].
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-cities
  - living-cities
  - crowd-npcs
  - navmesh-pathfinding
search_terms:
  - game physics
  - gameplay systems
  - procedural cities
  - urban environments
  - ambient NPCs
  - crowd simulation
  - pathfinding
  - navmesh
  - any angle
  - polyanya
technology:
  - Rust
  - TypeScript
  - WebAssembly
threejs_integration: ready
related:
  - behaviortree-cpp
  - goap
  - godot-steering-ai-framework
  - mirror
---

> Open-source project by **[vleue](https://github.com/vleue)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Grid A\* and naive polygon-center navmesh search produce robotic, zig-zagging paths that force game engineers to bolt on funnel/string-pulling post-passes—and even string-pulling only optimizes within the *already suboptimal* polygon corridor A\* chose. **Polyanya** implements the fast, exact **Polyanya any-angle navmesh search algorithm** in Rust: instead of searching discrete edge midpoints, it searches contiguous **visibility intervals across convex portals**, introducing new roots strictly at obstacle corners so the very first path popped at the goal is already globally shortest and taut.

For Directed Games studios building RTS units, tactical RPG movement, stealth guards, or crowd navigation in Rust, Bevy, or browser WASM/Three.js, `vleue/polyanya` drops straight in via Cargo—or serves as a remarkably clean blueprint for porting exact any-angle pathfinding to TypeScript or C#.

## Technical Architecture & Key Source Files

Polyanya represents each search node as `(root, portal_interval [right, left], cell, g, h, parent_arena_idx)` and expands visibility cones through convex navmesh cells inside `src/lib.rs`, `src/helpers.rs`, and `src/instance.rs`.

- **Query entry, priority ordering & tests** ([lib.rs#L477-L755](https://github.com/vleue/polyanya/blob/a297e0476c17dc4f00ea96387c43b568b79e3c96/src/lib.rs#L477-L755), [lib.rs#L1191-L1477](https://github.com/vleue/polyanya/blob/a297e0476c17dc4f00ea96387c43b568b79e3c96/src/lib.rs#L1191-L1477)): `path_on_layers` and `candidate_polygons` locate start/goal cells (returning an immediate straight line if they share a cell), drive `SearchInstance` / `InstanceStep`, and order `SearchNode` priority pops by lowest `f = g + h` with ties broken toward larger `g` (`total_cmp`).
- **Reflected-goal heuristic & ray intersections** ([helpers.rs#L8-L200](https://github.com/vleue/polyanya/blob/a297e0476c17dc4f00ea96387c43b568b79e3c96/src/helpers.rs#L8-L200)): When root `R` and goal `G` lie on the same side of a portal line, reflects `G` across the portal so straight-line unfolding measures shortest portal crossing distance. Evaluates `t = cross(R - A, R - G) / cross(R - G, A - B)`—routing through `A` if `t < 0`, `B` if `t > 1`, or straight otherwise—and shares the exact same reflected-goal predicate in `turning_point` for final goal turns.
- **Boundary walk, corner promotion, cone clipping & stall guard** ([instance.rs#L18-L564](https://github.com/vleue/polyanya/blob/a297e0476c17dc4f00ea96387c43b568b79e3c96/src/instance.rs#L18-L564), [instance.rs#L809-L1456](https://github.com/vleue/polyanya/blob/a297e0476c17dc4f00ea96387c43b568b79e3c96/src/instance.rs#L809-L1456)):
  - Walks each destination cell's boundary from the entry edge's right vertex to its left vertex across three phases (`RightNonObservable` → observable → `LeftNonObservable`), splitting edges at ray crossings (`|cross| < 1e-4` on-line, `t ∈ [-1e-4, 1 + 1e-4]` clamped to `[0, 1]`).
  - Observable pieces keep the parent root; non-observable pieces promote the incoming interval endpoint to a *new root* only when it lands on an eligible obstacle corner (`lands_on` tolerance `max(0.002, 5e-5 * dist)`) and add Euclidean `dist(oldRoot, newRoot)` to `g`.
  - `clip_to_cone` trims same-root successors against parent cone rays (`+0.01` margin), `root_history` prunes strictly worse `g` arrivals per exact root, and `stalled_pops` (`STALL_LIMIT = min(512, totalCells)`) activates exact duplicate-state recording if `f`'s high-water mark stops advancing, preventing degenerate equal-cost cycles.

## Integration & Implementation Playbook

1. **Supply clean CCW convex navmesh data**: Ensure every polygon is finite, strictly counterclockwise, convex, with nonzero edges, reciprocal full-edge portal indices, and accurate boolean corner flags on obstacle vertices. Keep start/goal queries in the same planar coordinate space as the mesh.
2. **Start with the generic boundary walk and queued expansion**: When porting to TypeScript or C#, implement only the generic convex-polygon boundary walk first (skipping upstream's optional `edges_between_triangle` fast path and `MAX_CHAINED_EXPANSIONS = 64` inline chaining until tests pass).
3. **Preserve exact endpoint ordering and reconstructed length**: Always store portal intervals in `(right, left)` order as viewed *entering* the next cell—distinct from underlying mesh edge vertex IDs. When reconstructing waypoints (`reconstruct_path`), walk the arena chain, emit changed roots plus the reflected-goal final turn if needed, append the exact goal, and compute path length by summing emitted Euclidean segments rather than trusting priority `f`.
4. **Distinguish budget exhaustion from unreachable goals**: Upstream caps queries at `10 * totalCells` steps; expose a distinct `BudgetExhausted` status alongside `NoPath` so gameplay AI can distinguish pathological meshes from disconnected islands.

## Performance Budget, Trade-offs & Verification

- **Per-expansion & memory profile**: For a `d`-edge convex cell and priority queue size `Q`, each expansion performs `O(d)` boundary splitting/clipping and `O(log Q)` heap ops. A compact packed layout takes ~`48` bytes per queued state, `20` bytes per arena node, and `40` bytes per stall-recorded duplicate key (~`168 KB` for 1,000 queued states, 5,000 arena entries, and 500 stall keys, excluding the static navmesh).
- **Common pitfalls**:
  - *Agents clipping through walls*: Reversed `(left, right)` interval ordering or overly loose cone-clipping margins widen the visibility cone past portal walls.
  - *Missing corner turns*: Wrong obstacle-corner boolean flags on mesh vertices or using stored vertex coordinates instead of the incoming interval endpoint as the new root.
  - *Equal-cost spinouts on zero-area/sliver portals*: Triggering `BudgetExhausted` on tiny meshes indicates stall recording failed to engage; log high-water `f` and repeated `(dest, src, edge, coords)` keys.
  - *Collinear heuristic edge case*: When `R, G, A, B` are collinear beyond the same endpoint, `0/0` produces `NaN` for `t`, intentionally falling through to straight distance `|R - G|` rather than routing through the interval.
- **Verification checklist**:
  - **5-square U-corridor fixture**: Five unit squares at `(0,0), (1,0), (2,0), (0,1), (2,1)` (IDs `0..4`) with eligible corners at `(1,1)` and `(2,1)`. Query `(0.1, 1.9) → (2.1, 1.9)` and its reverse: assert waypoints `[(1,1), (2,1), (2.1,1.9)]`, cell chain `[3, 0, 1, 2, 4]`, and length `√1.62 + 1 + √0.82` within `1e-5`.
  - **Shortcut, containment & stall checks**: Query `(0.1, 0.1) → (2.9, 0.9)` across bottom squares `[0, 1, 2]` (expect goal-only waypoint); assert `(1.5, 1.5)` inside the gap returns no path; verify collinear `A=(0,0), B=(1,0), R=(2,0), G=(3,0)` yields `h = 1`; with stall limit `2`, feed pop scores `10, 9, 9.5, 10` and verify duplicate recording engages strictly on the 4th pop.

## Source & Licensing

- **Repository**: [https://github.com/vleue/polyanya](https://github.com/vleue/polyanya)
- **License**: Apache-2.0 — permissive for commercial, indie, Rust, and browser WASM games.
