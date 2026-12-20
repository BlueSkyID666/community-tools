---
title: Recast Navigation
tagline: Industry-standard C++ navmesh toolkit featuring DetourPathCorridor for incremental polygon path repair, funnel corner steering, and off-mesh link handling.
kind: library
category: gameplay-physics
platforms:
  - universal
  - cpp
tags:
  - navmesh
  - pathfinding
  - crowd-ai
  - cpp
  - detour
  - steering
  - game-ai
license: Zlib
repo_url: https://github.com/recastnavigation/recastnavigation
demo_url: ""
image_url: https://raw.githubusercontent.com/recastnavigation/recastnavigation/main/Docs/Images/screenshot.png
install_cmd: git clone https://github.com/recastnavigation/recastnavigation.git
author:
  github: recastnavigation
  name: Recast Navigation
  url: https://github.com/recastnavigation
agent_prompt: |
  Study `recastnavigation/recastnavigation` before modifying the user's project.
  1. Read the repository README and verify the Zlib license terms.
  2. Inspect Detour's incremental navigation corridor implementation in `DetourCrowd/Source/DetourPathCorridor.cpp`:
     - `furthestPath` (lines 27–69) — backward shared-polygon corridor merge
     - `findStraightPath` (lines 251–285) — funnel corner extraction, near-point pruning, and off-mesh link truncation
     - `moveAlongSurface` (lines 439–462) — constrained local surface walk and up-to-16 visited polygon splicing
  3. Ask the user whether they are integrating Recast/Detour natively (C++ or WASM bindings for Three.js) or porting `DetourPathCorridor`'s corridor splicing and funnel-corner solver into TypeScript/Rust, and confirm before installing packages or overwriting files.
  4. Preserve key navigation invariants: stable tile-generation polygon references, first polygon always containing current constrained position, separating navigation legality from steering velocity, preserving off-mesh traversal links past the 0.01 horizontal pruning radius, truncating tails (never the new head) on capacity overflow, and triggering explicit replans when no shared polygon exists or tile generations invalidate.
  5. Verify with unit tests: splice old corridor `[A, B, C, D]` with visited `[A, B, X, Y]` → expect `[Y, X, B, C, D]`; at capacity `4`, expect `[Y, X, B, C]` with partial-route flag; confirm an off-mesh portal within `0.01` units of the start survives near-point pruning; and test replan recovery after moving the target or invalidating a tile.
verify_note: Reviewed recastnavigation/recastnavigation DetourPathCorridor.cpp corridor merge, straight-path funnel, and surface walk logic.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
  - crowd-npcs
  - navmesh-pathfinding
search_terms:
  - game physics
  - gameplay systems
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - ambient NPCs
  - crowd simulation
  - navmesh
  - pathfinding
technology:
  - C++
  - TypeScript
  - WebAssembly
threejs_integration: ready
related:
  - behaviortree-cpp
  - bitecs
  - camera-controls
  - goap
---

> Open-source project by **[recastnavigation](https://github.com/recastnavigation)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Running full A* pathfinding across a navigation mesh for dozens of NPCs every frame quickly destroys CPU budgets—especially when local collision avoidance, knockback, or moving targets push characters off their original centerline.

**Recast Navigation** (specifically its `DetourCrowd` **`DetourPathCorridor`** module) is the industry-standard solution used across AAA and indie engines alike. Instead of replanning from scratch every tick, each agent maintains a lightweight ordered **polygon corridor** that incrementally repairs itself as the character slides across the navmesh, extracts crisp lookahead turn corners via a portal funnel, and hands off jumps, ladders, or portals cleanly to special traversal states. For Directed Games builders working in C++, Rust, or browser Three.js via WASM bindings (or porting the corridor logic directly into TypeScript), this is the essential blueprint for smooth, scalable AI movement.

## Technical Architecture & Key Source Files

`DetourPathCorridor` separates continuous local surface constraints from global path searches using three tight routines:

- **Backward shared-polygon corridor splicing** ([`furthestPath` in `DetourPathCorridor.cpp`](https://github.com/recastnavigation/recastnavigation/blob/9f4ce64458dfae86e1239c525ddc219c4e9e06f1/DetourCrowd/Source/DetourPathCorridor.cpp#L27-L69)): Scans the existing corridor *backward* to find the furthest polygon shared with the recently visited sequence, reverses the visited suffix back to that shared polygon, and prepends it ahead of the untouched old tail. When the merged path exceeds buffer capacity, it preserves the fresh beginning and truncates the far tail so the agent always stays anchored on valid ground.
- **Lookahead funnel & off-mesh preservation** ([`findStraightPath` in `DetourPathCorridor.cpp`](https://github.com/recastnavigation/recastnavigation/blob/9f4ce64458dfae86e1239c525ddc219c4e9e06f1/DetourCrowd/Source/DetourPathCorridor.cpp#L251-L285)): Runs string-pulling through consecutive polygon portals to produce immediate steering corners, strips ordinary redundant corners within `0.01` horizontal world units of the agent, and stops cleanly right after the first special off-mesh traversal link so steering never tries to cut straight across a gap or ladder.
- **Constrained surface walk** ([`moveAlongSurface` in `DetourPathCorridor.cpp`](https://github.com/recastnavigation/recastnavigation/blob/9f4ce64458dfae86e1239c525ddc219c4e9e06f1/DetourCrowd/Source/DetourPathCorridor.cpp#L439-L462)): Advances desired horizontal displacement across connected walkable polygons, records up to `16` visited polygon references, merges them into the corridor, and clamps the agent's vertical height to the new leading polygon.

## Integration & Implementation Playbook

1. **Separate navigation legality from steering velocity:** Let your steering or crowd-avoidance layer propose a desired velocity vector, then feed that displacement into `moveAlongSurface` so the navmesh remains the single authority for legal 3D positions and ground elevation.
2. **Track stable polygon references & invariants:** Store bounded parallel buffers for polygon references (with tile-generation stamps for dynamic tile streaming/rebuilding), current constrained position, destination, traversal filter, and lookahead corners/flags. Enforce that `corridor[0]` always contains the agent's current position and that truncated corridors explicitly mark a partial-route flag.
3. **Implement a clean oriented portal funnel when porting:** Orient every shared polygon portal consistently `(left, right)`, track an `apex` plus left and right boundary rays, and tighten boundaries using signed horizontal triangle area. Whenever a new portal vertex crosses the opposite ray, emit that opposite vertex as a turn corner, move `apex` there, and restart scanning from its portal.
4. **Handle target motion and off-mesh links explicitly:** Repair target-side movement separately from agent-side movement. When `findStraightPath` surfaces an off-mesh connection flag, transition the character controller into an explicit traversal state (jump/climb/teleport) rather than letting normal steering shortcut past it.
5. **Detect disconnected corridors & stale tiles eagerly:** Note that upstream `furthestPath` leaves the old corridor intact when zero shared polygons exist; in your integration or port, detect that zero-intersection case (plus invalid tile generations or truncated partial tails) and schedule an asynchronous replan before trusting a disconnected route.

## Performance Budget, Trade-offs & Verification

- **CPU & memory profile:** Corridor merging runs in fixed pre-allocated buffers (zero per-frame heap allocations) with at most `corridorLength × visitedCount` (≤16) polygon-ID comparisons plus one overlapping `memmove`. Periodic visibility/topology optimization keeps corridors tight without triggering frame-spiking A* searches every tick.
- **Common pitfalls:** Over-aggressive path shortcutting skipping required off-mesh links; forgetting to sample ground height on `corridor[0]` after surface motion (floating or sinking agents); and runaway A* replan storms during dense crowd jostling if replan cooldowns aren't budgeted per frame.
- **Verification checks:**
  - *Corridor splice fixture:* Given old corridor `[A, B, C, D]` and visited `[A, B, X, Y]`, assert merged corridor equals `[Y, X, B, C, D]`. Repeat with capacity `4` and assert `[Y, X, B, C]` plus the partial-route flag.
  - *Off-mesh & near-point pruning:* Place an off-mesh portal right at the agent start (`< 0.01` horizontal units) and verify it survives near-point pruning instead of being stripped like an ordinary corner.
  - *Dynamic resilience:* Shove an agent sideways off its centerline, shift its target, and invalidate a mid-path navmesh tile; verify legal polygon transitions, exact ground height snap on the new leading polygon, and bounded replans per second.

## Source & Licensing

- **Repository:** [recastnavigation/recastnavigation](https://github.com/recastnavigation/recastnavigation)
- **License:** Zlib — very permissive for commercial, indie, and open-source games without requiring attribution in binary distributions (only source notice retention).
