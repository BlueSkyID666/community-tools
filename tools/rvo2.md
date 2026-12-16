---
title: RVO2 (ORCA Crowd Avoidance)
tagline: Reference C++ ORCA (Optimal Reciprocal Collision Avoidance) library computing oscillation-free 2D crowd velocities around agents and static obstacles.
kind: library
category: gameplay-physics
platforms:
  - universal
  - cpp
tags:
  - crowd-simulation
  - orca
  - steering
  - pathfinding
  - game-ai
  - cpp
  - collision-avoidance
license: Apache-2.0
repo_url: https://github.com/snape/RVO2
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/snape/RVO2.git
author:
  github: snape
  name: Jur van den Berg & Jamie Snape
  url: https://github.com/snape
agent_prompt: |
  Study `snape/RVO2` before modifying files in the user's repository.
  1. Read the repository README and verify the Apache-2.0 license terms.
  2. Inspect the ORCA velocity-obstacle generator and 2D linear program solver:
     - `src/Agent.cc` (`linearProgram1`, `directionOpt`, `linearProgram2`, `linearProgram3`, `computeNeighbors`, `computeNewVelocity`, `distSqLine`, `leftLegDirection`, `isLeftLegForeign`, `leftCutoff`, `distSqCutoff`, `combinedRadius`, `invTimeStep`, `insertAgentNeighbor`, `insertObstacleNeighbor`)
     - `src/RVOSimulator.cc` (`defaultAgent_`, `agents_`, `addObstacle`, `doStep`, `processObstacles`, `setAgentPrefVelocity`)
  3. Ask the user whether they want to link RVO2 natively (C++/WASM) or port its pure 2D ORCA constraint generator + `linearProgram1/2/3` solver into TypeScript/Rust/C# alongside their navigation corridor, and confirm before editing files or adding packages.
  4. Preserve exact mathematical invariants: double-buffered snapshot reads vs. `newVelocity` commits (`x += v * dt`), half-plane satisfaction `det(d, b - v) <= 0` with `det(a, b) = a.x*b.y - a.y*b.x`, obstacle lines ordered strictly before agent lines (full avoidance share for static edges, 50/50 reciprocal share `u / 2` for moving peers), strict distance exclusion at neighbor range equality, and infeasible fallback projection (`linearProgram3`) minimizing maximum violation.
  5. Verify with deterministic checks (`1e-6` tolerance): two head-on agents at `(0,0)` and `(4,0)` (`r=0.5, pref=(±1,0), T=2, S=2, dt=0.25`) must output `(±0.75, 0)` and positions `(0.1875, 0)` / `(3.8125, 0)`; wall edge `(0,0)->(4,0)` with agent at `(2,-2)` (`pref=(0,1), r=0.5, H=2, S=2`) must output `(0, 0.75)`; contradictory lines `x <= -0.5` and `x >= 0.5` must repair to `(0, 0)` with residual `0.5`.
verify_note: Reviewed snape/RVO2 Agent.cc and RVOSimulator.cc ORCA half-plane construction and 2D/3D linear programming solvers.
capabilities:
  - crowd-npcs
  - living-cities
  - crowd-steering
  - navmesh-pathfinding
search_terms:
  - crowd simulation
  - ambient pedestrian NPCs
  - collision avoidance steering
  - living city crowds
technology:
  - C++
  - WebAssembly
threejs_integration: adaptation
related:
  - recast-navigation-js
  - recastnavigation
  - ai-town
  - godot-steering-ai-framework
---

> Open-source project by **[snape](https://github.com/snape)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Boids-style repulsion forces make dense game crowds jitter, get stuck oscillating in doorways, or crush units through walls. **RVO2** is the canonical C++ implementation of **ORCA (Optimal Reciprocal Collision Avoidance)**—the mathematical gold standard for smooth, oscillation-free local crowd steering.

Given each agent's preferred velocity (typically supplied by a navmesh corridor like Recast/Detour), RVO2 builds linear velocity half-planes from nearby moving discs and static polygon obstacles, then solves a tiny 2D linear program inside the agent's speed disc to pick the closest collision-free velocity—with an automatic least-violation fallback when crowds pack tightly. For Directed Games builders making RTS games, city crowds, or horde action titles in C++, Rust, or TypeScript/Three.js, RVO2 is compact, self-contained, and straightforward to embed or port.

## Technical Architecture & Key Source Files

RVO2 structures crowd simulation into synchronous snapshot stepping (`RVOSimulator.cc`) and per-agent ORCA half-plane construction + linear programming (`Agent.cc`):

- **Synchronous two-phase simulator** ([`defaultAgent_`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/RVOSimulator.cc#L57-L76), [`addObstacle`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/RVOSimulator.cc#L155-L194), [`doStep`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/RVOSimulator.cc#L196-L215), [`processObstacles`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/RVOSimulator.cc#L281-L294)): Rebuilds the agent KD-tree each tick, computes every agent's new velocity purely from the frozen snapshot of current positions/velocities (embarrassingly parallel), then commits `v = newVelocity` and `x += v * dt` in a separate pass.
- **Neighbor discovery & static obstacle half-planes** ([`computeNeighbors`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L245-L267), [`computeNewVelocity`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L270-L304), [`leftLegDirection`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L352-L398), [`isLeftLegForeign`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L399-L447), [`leftCutoff`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L448-L484), [`insertObstacleNeighbor`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L644-L678)): Gathers nearest directed obstacle edges inside `(obstacleHorizon * maxSpeed + radius)²` first, classifies convex/concave vertices, handles direct contact vs. non-contact cutoff-circle/leg projections, and emits hard non-reciprocal obstacle constraints.
- **Reciprocal agent half-planes** ([`combinedRadius`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L539-L592), [`invTimeStep`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L593-L617), [`insertAgentNeighbor`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L619-L642)): For each peer inside `neighborDist`, builds the truncated velocity obstacle using time horizon `T` (or immediate `dt` when already touching/overlapping), computes minimum escape vector `u`, and anchors the half-plane at `selfVelocity + 0.5 * u` so both agents split avoidance work 50/50 without jitter.
- **Incremental 2D LP & infeasible crowd repair** ([`linearProgram1`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L63-L107), [`directionOpt`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L108-L132), [`linearProgram2`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L146-L177), [`linearProgram3` in `Agent.cc`](https://github.com/snape/RVO2/blob/81ed250fb4a853a9c140ae94ce92a3a1dcab15af/src/Agent.cc#L189-L242)): Clamps preferred velocity to speed disc `S`, enforces each half-plane `det(d, b - v) <= 0` incrementally (`linearProgram2` calling 1D interval clipper `linearProgram1`), and whenever constraints become mutually infeasible, runs `linearProgram3` preserving the obstacle prefix while projecting agent-line pairs into a minimax least-violation optimization.

## Integration & Implementation Playbook

1. **Standardize 2D plane winding & determinant conventions:** Operate on one flat world-aligned plane (e.g., XZ in Three.js) with `det(a, b) = a.x * b.y - a.y * b.x` and `J(x, y) = (-y, x)`. Velocity `v` satisfies ORCA line `(b, d)` iff `det(d, b - v) <= 0`. Link closed static obstacle polygons cyclically so interior/blocked space lies consistently on the left of each directed edge, and reject zero-length edges up front.
2. **Start with clean baseline agent parameters:** Begin with `dt = 0.05 s`, both agent and obstacle horizons `T = H = 2.0 s`, `radius = 0.5 m`, `maxSpeed = 2.0 m/s`, `neighborDist = 10.0 m`, and `maxNeighbors = 16`. Document your local `RVO_EPSILON` (e.g., `1e-5`) and add an explicit deterministic antisymmetric fallback direction for exactly coincident agent pairs to prevent division-by-zero NaNs.
3. **Always place obstacle lines ahead of agent lines:** `linearProgram3` keeps the obstacle prefix untouched while softening agent-vs-agent constraints during crowd crush—mixing the order lets crowds shove agents straight through walls.
4. **Integrate velocity once:** Feed your navmesh funnel direction × desired speed into `setAgentPrefVelocity`, run `doStep` (or read `newVelocity` and pass it to a navmesh surface walker like `DetourPathCorridor::moveAlongSurface`), and never double-integrate positions in both RVO2 and your character controller.
5. **Pair with a spatial index as counts grow:** A simple brute-force scan works great for unit tests and `<100` agents; above that, back neighbor queries with a uniform spatial hash grid or KD-tree using stable agent IDs to break distance ties deterministically.

## Performance Budget, Trade-offs & Verification

- **Scaling & complexity:** Without spatial indexing, neighbor discovery checks `N(N - 1) + N·E` candidates per step; with a spatial hash or KD-tree and `maxNeighbors = 16`, discovery drops to near-linear `O(N)`. Per agent with `M` retained ORCA lines, `linearProgram2` is `O(M²)` in worst-case updates and infeasible `linearProgram3` repair can reach `O(M³)` using O(M) reusable scratch arrays—so keep `maxNeighbors` tight (8–16) and monitor repair frequency in dense chokepoints.
- **Common pitfalls:** Mirrored/inverted wall suction caused by reversed polygon winding; NaNs from degenerate zero-length obstacle edges or perfectly overlapping agent centers; and expecting `linearProgram3` to guarantee zero overlap under impossible speed bounds (it minimizes violation rather than teleporting agents).
- **Verification checks:**
  - *Head-on reciprocal pair fixture:* Two agents at `(0, 0)` and `(4, 0)`, zero current velocity, preferred `(1, 0)` and `(-1, 0)`, `r = 0.5`, `S = 2`, `T = H = 2`, `neighborDist = 10`, `cap = 1`, `dt = 0.25`: assert computed velocities `(0.75, 0)` and `(-0.75, 0)` and committed positions `(0.1875, 0)` and `(3.8125, 0)` within `1e-6`.
  - *Speed clamp & static wall checks:* With no lines, preferred `(3, 4)` at `S = 2` clamps to `(1.2, 1.6)`; for wall edge `(0, 0) -> (4, 0)` and agent at `(2, -2)` with preferred `(0, 1)`, `r = 0.5, H = 2, S = 2`, assert velocity `(0, 0.75)`.
  - *Range boundary & infeasible repair:* Confirm exact `neighborDist` equality excludes the neighbor, exact disc contact takes the `invTimeStep` branch, and contradictory lines `x <= -0.5` and `x >= 0.5` (no obstacles, preferred `(0, 0)`, `S = 1`) fail `linearProgram2` and repair via `linearProgram3` to `(0, 0)` with residual `0.5` on both lines.

## Source & Licensing

- **Repository:** [snape/RVO2](https://github.com/snape/RVO2)
- **License:** Apache-2.0 — free for commercial, indie, and open-source games and simulations under Apache-2.0 terms.
