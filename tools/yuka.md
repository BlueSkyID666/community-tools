---
title: Yuka
tagline: Engine-agnostic JavaScript Game AI library featuring steering behaviors, finite state machines, goal-driven agents, navmeshes, perception, and fuzzy logic.
kind: library
category: gameplay-physics
platforms:
  - threejs
  - universal
  - webgl
  - webgpu
tags:
  - game-ai
  - steering-behaviors
  - state-machine
  - pathfinding
  - navmesh
  - fuzzy-logic
  - threejs
  - javascript
license: MIT
repo_url: https://github.com/Mugen87/yuka
demo_url: https://mugen87.github.io/yuka/
image_url: ""
install_cmd: npm install yuka
author:
  github: Mugen87
  name: Michael Herzog (Mugen87)
  url: https://github.com/Mugen87
verify_note: Reviewed Mugen87/yuka autonomous agent architecture, steering, navmesh, vision/memory, fuzzy logic, and JSON serialization.
agent_prompt: |
  You are helping a game developer integrate Yuka (https://github.com/Mugen87/yuka) for autonomous NPC AI, steering, or state/goal management in a Three.js or JS/TS game.
  1. Read the repository README and MIT LICENSE first.
  2. Ask the user which Yuka subsystems they want to wire: `EntityManager` + `Vehicle` steering behaviors (seek, arrive, flee, pursuit, wander, flocking, obstacle/path following), `StateMachine`, `Goal`/`Think` planners, `Vision`/`MemorySystem`, `NavMesh` pathfinding, `Trigger` zones, or `FuzzyModule`.
  3. Ask before adding npm dependencies or restructuring the existing game loop.
  4. Keep Yuka cleanly decoupled from the renderer: attach each Three.js `Object3D` via `entity.setRenderComponent(mesh, sync)` where `sync` copies `entity.worldMatrix` to `mesh.matrix` (with `mesh.matrixAutoUpdate = false`), and step `entityManager.update(delta)` with a clamped fixed/variable timestep.
  5. If the game needs dynamic runtime navmesh baking from arbitrary levels, consider pairing `recast-navigation-js` for navmesh generation with Yuka's steering/FSM/perception layers.
  6. Verify with a deterministic headless simulation test (stepping `EntityManager` without a WebGL context) confirming agents reach waypoints, transition states cleanly, and serialize/deserialize via `toJSON()` / `fromJSON()` without NaN transforms.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-cities
  - living-cities
  - crowd-npcs
  - navmesh-pathfinding
  - netcode-multiplayer
search_terms:
  - game physics
  - gameplay systems
  - procedural cities
  - urban environments
  - ambient NPCs
  - crowd simulation
  - multiplayer netcode
  - rollback sync
  - game ai
  - steering behaviors
technology:
  - Three.js
  - WebGL
  - WebGPU
  - JavaScript
threejs_integration: ready
related:
  - behaviortree-cpp
  - goap
  - godot-steering-ai-framework
  - mirror
---

> Open-source project by **[Mugen87](https://github.com/Mugen87)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Convincing NPCs, squad tactics, patrolling guards, racing opponents, and flocking creatures make or break game feel—yet many browser games end up with brittle `if/else` movement loops glued directly to Three.js meshes.

**Yuka** (authored by Three.js core maintainer Michael Herzog) is a clean, standalone, zero-dependency JavaScript Game AI library inspired by Mat Buckland's *Programming Game AI by Example*. Because it is completely decoupled from any 3D renderer, it works identically with Three.js (WebGL or WebGPU), PlayCanvas, Babylon.js, or headless Node.js multiplayer servers (like Colyseus), giving Directed Games teams battle-tested steering behaviors, finite state machines, hierarchical goal planners, sensory perception, fuzzy logic, and full JSON save/load out of the box.

## Key Capabilities & Technical Architecture

- **Autonomous Agent & `EntityManager` Loop**: Base `GameEntity`, `MovingEntity`, and `Vehicle` classes decouple AI simulation math (`Vector3`, `Quaternion`, `Matrix4`) from visual meshes via a `setRenderComponent(renderComponent, callback)` bridge.
- **Steering Behaviors**: Ready-made weighted/prioritized behaviors including `SeekBehavior`, `FleeBehavior`, `ArriveBehavior`, `PursuitBehavior`, `EvadeBehavior`, `WanderBehavior`, `FollowPathBehavior`, `ObstacleAvoidanceBehavior`, `AlignmentBehavior`, `CohesionBehavior`, `SeparationBehavior`, `InterposeBehavior`, and `OffsetPursuitBehavior`.
- **Decision Making (FSM, Goals & Fuzzy Logic)**:
  - `StateMachine` for reactive patrol/chase/attack loops with telegram messaging (`MessageDispatcher`).
  - `Think`, `CompositeGoal`, and `GoalEvaluator` for utility-scored hierarchical goal planning.
  - `FuzzyModule` with triangular, shoulder, and singleton sets plus `FuzzyRule` inference for smooth weapon desirability, aggression, or difficulty tuning.
- **Navigation & Spatial Partitioning**: Built-in `NavMesh`, `Graph`, `AStar`, `Dijkstra`, `CellSpacePartitioning`, and `Trigger` regions (`RectangularTriggerRegion`, `SphericalTriggerRegion`).
- **Sensory Perception & Serialization**: `Vision` cone + line-of-sight obstacle checks paired with `MemorySystem` (short-term attention span and last-known target position), plus full `toJSON()` / `fromJSON()` state persistence.

## Integration & Implementation Playbook

1. **Sync Yuka Entities to Three.js Cleanly**:
   ```js
   import * as YUKA from 'yuka';

   const entityManager = new YUKA.EntityManager();
   const vehicle = new YUKA.Vehicle();
   vehicle.maxSpeed = 6;
   vehicle.maxForce = 12;

   mesh.matrixAutoUpdate = false;
   vehicle.setRenderComponent(mesh, (entity, renderComponent) => {
     renderComponent.matrix.copy(entity.worldMatrix);
   });
   entityManager.add(vehicle);
   ```
   Step `entityManager.update(Math.min(delta, 0.05))` every frame (clamping `delta` so backgrounded browser tabs don't teleport agents through walls).
2. **Compose Steering Safely**: Set `vehicle.smoother = new YUKA.Smoother(10)` to eliminate heading jitter on tight corners, and tune behavior weights (`ObstacleAvoidanceBehavior` weight > `FollowPathBehavior` weight) so agents deflect smoothly around props.
3. **Pair with `CellSpacePartitioning` for Flocks**: When running 50+ flocking enemies or boids, attach `CellSpacePartitioning` to `EntityManager` and enable `vehicle.updateNeighborhood = true` so separation/alignment queries stay `O(k)` instead of `O(N²)`.
4. **Combine with Authoritative Servers**: Because Yuka has no DOM or WebGL dependencies, you can run the exact same `EntityManager`, `StateMachine`, and `NavMesh` inside a Node.js Colyseus room and stream positions/orientations to Three.js clients.
5. **Pair with Recast for Complex Level NavMeshes**: Yuka loads convex-polygon navmeshes (e.g., authored in Blender or exported from `recast-navigation-js`); for procedural levels with dynamic obstacles, generate the navmesh with Recast and feed waypoints into Yuka's `FollowPathBehavior` + `Vision` + `StateMachine`.

## Performance Budget, Trade-offs & Verification

- **Bundle & Runtime Cost**: Pure JS with zero external dependencies and low allocation pressure when scratch vectors are reused. Hundreds of steering vehicles run comfortably under 1–2 ms/frame when neighborhood partitioning is enabled.
- **TypeScript Typings**: Yuka is written in vanilla ES modules; check community `@types/yuka` or add targeted declarations for custom `Goal`/`State` subclasses in strict TypeScript projects.
- **NavMesh Authoring Scope**: Yuka queries pre-built convex navmeshes (`NavMeshLoader`) rather than voxelizing raw triangle soup at runtime—use `recast-navigation-js` if you need automated runtime navmesh construction.
- **Verification Checklist**:
  - Run a headless Node.js simulation test stepping `entityManager.update(1 / 60)` for 600 ticks and verify zero `NaN` positions/orientations and successful goal completion.
  - Render debug overlays for `FollowPathBehavior` waypoints, `Vision` field-of-view cones, and `Trigger` bounds during playtesting.
  - Test `entityManager.toJSON()` → `fromJSON()` round-trips if your game supports save slots or checkpoint reloads.

## Source & Licensing

- **Repository**: [https://github.com/Mugen87/yuka](https://github.com/Mugen87/yuka)
- **Docs & Live Examples**: [https://mugen87.github.io/yuka/](https://mugen87.github.io/yuka/)
- **License**: MIT — permissive for commercial and indie games on client and server.
