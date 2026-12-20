---
title: recast-navigation-js
tagline: WebAssembly port of Recast & Detour for 3D navmesh generation, pathfinding, temporary dynamic obstacles, and crowd simulation in Three.js and Node.js.
kind: library
category: gameplay-physics
platforms:
  - threejs
  - universal
  - webgpu
  - webgl
tags:
  - navmesh
  - pathfinding
  - crowd-simulation
  - recast
  - detour
  - wasm
  - threejs
  - game-ai
license: MIT
repo_url: https://github.com/isaac-mason/recast-navigation-js
demo_url: https://isaac-mason.github.io/recast-navigation-js/
image_url: https://raw.githubusercontent.com/isaac-mason/recast-navigation-js/main/packages/recast-navigation/cover.png
install_cmd: npm install recast-navigation @recast-navigation/three
author:
  github: isaac-mason
  name: Isaac Mason
  url: https://github.com/isaac-mason
verify_note: Reviewed isaac-mason/recast-navigation-js WASM Recast/Detour API, @recast-navigation/three integration, offline TileCache workflow, and navcat note.
agent_prompt: |
  You are helping a game developer integrate recast-navigation-js (https://github.com/isaac-mason/recast-navigation-js) into a Three.js, WebGL/WebGPU, or Node.js game.
  1. Read the repository README and MIT LICENSE first; also note upstream's mention of `navcat` if the user wants a pure-JS zero-WASM alternative.
  2. Ask the user which architecture fits their game best:
     - Runtime navmesh generation + Detour queries/crowds (procedural/changing levels)
     - Offline navmesh baking (Recast binary or TileCache) + Detour runtime queries & temporary obstacles
     - Offline navmesh generation exported to glTF for a lightweight external query library
  3. Ask before adding npm dependencies (`recast-navigation`, `@recast-navigation/three`), adding WASM bundler config, or overwriting level loading scripts.
  4. Ensure `await init()` is called before constructing any Recast/Detour objects, tune voxel parameters (`cs`, `ch`, `walkableSlopeAngle`, `walkableHeight`, `walkableClimb`, `walkableRadius`) strictly to the game's meter scale, and dispose WASM-backed `NavMesh` / `TileCache` / `Crowd` objects when unloading levels.
  5. Wire `NavMeshHelper` (from `@recast-navigation/three`) behind a debug toggle so walkable surfaces and off-mesh links are visually verifiable.
  6. Verify by generating a navmesh from a level mesh, running `NavMeshQuery.computePath(start, end)`, and asserting a valid non-empty waypoint path that respects slopes and obstacle cutouts.
capabilities:
  - navmesh-pathfinding
  - crowd-npcs
  - living-cities
  - gameplay-physics
search_terms:
  - Three.js navmesh
  - NPC pathfinding
  - crowd navigation
  - AI agents in cities
technology:
  - TypeScript
  - WebAssembly
  - Three.js
threejs_integration: ready
feature_compat:
  navmesh-gen: native
  crowd-steering: native
  threejs: native
related:
  - rvo2
  - recastnavigation
  - ai-town
  - three-mesh-bvh
---

> Open-source project by **[isaac-mason](https://github.com/isaac-mason)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Multi-level 3D environments—with stairs, ramps, bridges, doorways, and destructible barricades—cannot rely on 2D grid A* or hand-modeled collision planes. In AAA and indie native engines (Unity, Unreal, Godot), **Recast & Detour** is the universal standard for turning arbitrary level triangle soup into walkable navigation meshes, shortest paths, and collision-avoiding agent crowds.

**recast-navigation-js** brings the complete C++ Recast & Detour stack to browsers and Node.js via WebAssembly, paired with first-class TypeScript types and `@recast-navigation/three` helpers. Whether your Directed Games project needs runtime navmesh generation for procedural dungeons, offline-baked tiled navmeshes with temporary obstacles (doors, crates, barricades), or authoritative server-side crowd simulation in Node.js, it provides AAA navigation fidelity directly in JS/TS.

## Key Capabilities & Technical Architecture

- **Voxel-Based NavMesh Generation (Solo & Tiled)**: Converts raw Three.js `Mesh` arrays (`threeToSoloNavMesh`, `threeToTiledNavMesh`, `threeToTileCache`) into clean convex polygon navmeshes—automatically filtering walkable slopes, step heights, ceiling clearances, and agent radii.
- **Detour Spatial Queries (`NavMeshQuery`)**: Fast `findClosestPoint`, `computePath`, `raycast`, and `findRandomPointAroundCircle` operations directly on the navmesh polygons.
- **Dynamic Temporary Obstacles (`TileCache`)**: Carve and restore cylinder or oriented-box obstacles at runtime (spawned turrets, closed blast doors, fallen debris) by rebuilding only affected tiles rather than the whole level.
- **Local-Avoidance Crowd Simulation (`Crowd`)**: Manages dozens to hundreds of agents with velocity obstacles (RVO-style separation), path following, acceleration limits, and off-mesh connections (ladders, jump pads, teleporters).
- **Flexible Deployment Modes**: Run fully at runtime in browser/Web Worker, bake Recast binary navmeshes offline in Node.js CI (zero runtime build stall), or use the hosted [NavMesh Generator](https://navmesh.isaacmason.com/) to export glTF navmeshes. *(Note: the same author also maintains [navcat](https://github.com/isaac-mason/navcat), a newer pure-JS Recast-algorithm library worth evaluating if WASM memory lifecycle or bundle size is a hard constraint.)*

## Integration & Implementation Playbook

1. **Initialize WASM Once at Boot**:
   ```ts
   import { init, NavMeshQuery } from 'recast-navigation';
   import { threeToSoloNavMesh, NavMeshHelper } from '@recast-navigation/three';

   await init();
   const { success, navMesh } = threeToSoloNavMesh(walkableMeshes, {
     cs: 0.2,
     ch: 0.2,
     walkableSlopeAngle: 45,
     walkableHeight: 10,   // in voxel ch units (2.0m)
     walkableClimb: 2,     // in voxel ch units (0.4m)
     walkableRadius: 3,    // in voxel cs units (0.6m)
   });
   ```
2. **Filter Input Meshes Deliberately**: Pass only static floor, ramp, wall, and obstacle meshes—never pass foliage billboards, skyboxes, particle emitters, or dynamic player meshes into the navmesh baker.
3. **Scale Voxel Parameters to Real World Units**: Remember that `walkableHeight`, `walkableClimb`, and `walkableRadius` are specified in **voxel multiples** of `ch` and `cs`. Setting `cs` too small (e.g., `0.02` on a 500 m map) explodes voxel memory and build time; `0.15–0.3` m is the sweet spot for human-scale levels.
4. **Bake Offline for Large Static Maps**: For big worlds, run `threeToTileCache` or `threeToTiledNavMesh` in a Node.js build script, serialize with `exportNavMesh(navMesh)` / `exportTileCache(navMesh, tileCache)`, and load the tiny binary `.bin` at runtime via `importNavMesh()`.
5. **Pair Debug Visualization**: Add `new NavMeshHelper(navMesh)` behind a dev hotkey so level designers and coding agents can immediately spot disconnected islands, blocked doorways, or missing ramp links.

## Performance Budget, Trade-offs & Verification

- **WASM Memory Management**: Objects allocated in Emscripten/WASM (`NavMesh`, `TileCache`, `Crowd`, `NavMeshQuery`) are not automatically reclaimed by JS GC. Always call `.destroy()` when switching levels or tearing down rooms to prevent WASM heap growth.
- **Bundle Size vs. Capability**: The WASM runtime adds noticeable kilobytes compared to a minimal pure-JS A* library. If your map is static and needs only point-to-point pathing without crowds or dynamic obstacles, bake the navmesh offline with `recast-navigation-js` and query a lightweight exported graph—or evaluate pure-JS `navcat`.
- **Main-Thread Stalls**: Runtime solo/tiled generation on large meshes should run inside a Web Worker so loading animations and UI stay responsive.
- **Verification Checklist**:
  - Toggle `NavMeshHelper` across every doorway, staircase, and bridge to verify uninterrupted polygon connectivity.
  - Test `NavMeshQuery.computePath` across elevation changes, narrow corridors, and temporary `TileCache` box obstacles, confirming paths reroute cleanly when an obstacle blocks a choke point.
  - Stress-test `Crowd.update(dt)` with your target peak NPC count and confirm zero WASM heap leaks across 5 consecutive level reload cycles.

## Source & Licensing

- **Repository**: [https://github.com/isaac-mason/recast-navigation-js](https://github.com/isaac-mason/recast-navigation-js)
- **Live Examples**: [https://isaac-mason.github.io/recast-navigation-js/](https://isaac-mason.github.io/recast-navigation-js/)
- **License**: MIT — permissive for commercial and indie games (upstream Recast & Detour is Zlib-licensed).
