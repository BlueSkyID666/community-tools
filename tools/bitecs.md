---
title: bitECS
tagline: Minimal, data-oriented TypeScript ECS using Structure-of-Arrays TypedArrays for zero-GC, high-throughput browser game simulations.
kind: library
category: gameplay-physics
platforms:
  - universal
  - threejs
  - webgpu
  - webgl
tags:
  - ecs
  - data-oriented
  - typed-arrays
  - simulation
  - typescript
  - threejs
  - performance
  - gameplay
license: MPL-2.0
repo_url: https://github.com/NateTheGreatt/bitECS
demo_url: ""
image_url: ""
install_cmd: npm install bitecs
author:
  github: NateTheGreatt
  name: NateTheGreatt
  url: https://github.com/NateTheGreatt
verify_note: Reviewed NateTheGreatt/bitECS data-oriented world, TypedArray SoA stores, query/observer pipeline, and relation primitives.
agent_prompt: |
  You are helping a game developer architect a high-throughput gameplay simulation with bitECS (https://github.com/NateTheGreatt/bitECS) in a Three.js, WebGL, WebGPU, or headless Node.js game.
  1. Read the repository README, docs, and MPL-2.0 LICENSE first, and inspect the exact installed `bitecs` version in `package.json` (v0.4 uses `createWorld`, `addEntity`, `addComponent`, `query`, `observe`, and plain JS/TypedArray component stores; legacy v0.3 used `defineComponent`/`defineQuery`).
  2. Ask the user about their entity scale, fixed-timestep requirements, and rendering bridge: whether transforms feed Three.js `InstancedMesh` / `BatchedMesh`, WebGPU storage buffers, or individual `Object3D` pools, and whether they need entity relations or snapshot serialization.
  3. Ask before installing `bitecs` or restructuring existing gameplay managers into ECS systems.
  4. Design hot-path components as Structure-of-Arrays (SoA) `Float32Array` / `Int32Array` / `Uint8Array` columns indexed by integer entity ID (`eid`), keep rendering handles outside hot math arrays, and write pure deterministic system functions executed inside a fixed-timestep accumulator.
  5. Avoid allocating arrays, closures, or `THREE.Vector3` instances inside per-frame system loops; upload packed transform matrices directly to `InstancedMesh.instanceMatrix` or WebGPU buffers.
  6. Verify by spawning 10,000+ moving entities in a benchmark scene, checking stable 60+ fps frame time with flat heap usage in DevTools Memory, and testing entity creation/removal recycling and observer callbacks.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-terrain
  - hydraulic-erosion
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - game physics
  - gameplay systems
  - procedural terrain
  - erosion landscape
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
technology:
  - Three.js
  - WebGPU
  - WebGL
  - TypeScript
  - JavaScript
threejs_integration: ready
related:
  - camera-controls
  - ecctrl
  - limboai
  - phantom-camera
---

> Open-source project by **[NateTheGreatt](https://github.com/NateTheGreatt)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Object-oriented entity hierarchies (`class Enemy extends Character extends Entity`) work fine for 50 actors, then collapse when a browser game spawns 5,000 projectiles, swarming boids, RTS units, or voxel particles. Scattered heap objects defeat CPU caches, deep prototype chains stall V8 inline caches, and per-frame allocations trigger unpredictable garbage-collection pauses right in the middle of combat.

**bitECS** strips Entity Component System architecture down to its fastest possible JavaScript/TypeScript core. Entities are plain integer IDs, components are Structure-of-Arrays (SoA) `TypedArray` columns or lightweight data stores, and queries return tight contiguous integer lists that V8 JIT compiles into near-native numeric loops. Paired with Three.js `InstancedMesh`, `BatchedMesh`, or WebGPU storage buffers, bitECS lets Directed Games projects simulate tens of thousands of actors at 60–120 fps on a single browser thread—or run identically inside a Web Worker or authoritative Node.js server.

## Key Capabilities & Technical Architecture

- **Structure-of-Arrays (SoA) TypedArray Storage**: Store positions, velocities, health, and cooldowns in pre-allocated `Float32Array` / `Int32Array` / `Uint16Array` buffers indexed directly by `eid`, maximizing CPU L1/L2 cache locality and eliminating per-entity object allocation.
- **Bitmask Archetype Queries & Observers**: Fast cached queries (`query(world, [Position, Velocity])`) filter entities by component membership, while lifecycle observers (`observe(world, onAdd(Renderable), ...)` / `onRemove`) cleanly synchronize Three.js mesh pooling or physics body creation without polling.
- **First-Class Entity Relations & Prefabs**: Built-in relation primitives (`createRelation`, `ChildOf`, `Targeting`, `IsA`) express scene hierarchies, parent-child attachments, inventory ownership, and inheritance graphs using the same bitset query machinery.
- **Zero-Copy Worker & Network Serialization**: Because component state lives in contiguous `ArrayBuffer`s, syncing simulation state across Web Workers (`SharedArrayBuffer` / transferable buffers) or encoding binary multiplayer snapshots requires minimal marshaling overhead.
- **Minimal, Dependency-Free Runtime**: Tiny bundle footprint with zero framework lock-in—runs equally well with vanilla Three.js, WebGPU compute pipelines, React Three Fiber, PixiJS, or headless Node.js game servers.

## Integration & Implementation Playbook

1. **Install & Check API Version**:
   Run `npm install bitecs` and confirm whether your project targets bitECS v0.4+ (functional `createWorld` / `query` / plain SoA component objects) or legacy v0.3 (`defineComponent` / `defineQuery`).
2. **Define SoA Components & World**:
   ```ts
   import { createWorld, addEntity, addComponent, query } from 'bitecs';

   const MAX_ENTITIES = 20_000;

   export const Position = {
     x: new Float32Array(MAX_ENTITIES),
     y: new Float32Array(MAX_ENTITIES),
     z: new Float32Array(MAX_ENTITIES),
   };

   export const Velocity = {
     x: new Float32Array(MAX_ENTITIES),
     y: new Float32Array(MAX_ENTITIES),
     z: new Float32Array(MAX_ENTITIES),
   };

   const world = createWorld();
   const eid = addEntity(world);
   addComponent(world, eid, Position);
   addComponent(world, eid, Velocity);
   Position.x[eid] = 0;
   Velocity.x[eid] = 4.5;
   ```
3. **Write Pure Fixed-Timestep Systems**:
   ```ts
   export function movementSystem(world: ReturnType<typeof createWorld>, dt: number) {
     const entities = query(world, [Position, Velocity]);
     for (let i = 0; i < entities.length; i++) {
       const eid = entities[i];
       Position.x[eid] += Velocity.x[eid] * dt;
       Position.y[eid] += Velocity.y[eid] * dt;
       Position.z[eid] += Velocity.z[eid] * dt;
     }
   }
   ```
4. **Bridge to Three.js / WebGPU Without Per-Frame Allocations**:
   Use a dedicated `renderSyncSystem` that reads `Position`/`Rotation` arrays and writes directly into a `THREE.InstancedMesh`'s `instanceMatrix.array` (or a WebGPU `GPUBuffer` via `device.queue.writeBuffer`), flagging `instanceMatrix.needsUpdate = true` once per frame instead of syncing thousands of individual `THREE.Object3D` nodes.
5. **Use Observers for External Side Effects**:
   Register `onAdd` and `onRemove` observers to allocate/release physics colliders, audio emitters, or pooled meshes so gameplay systems remain pure data transformations.

## Performance Budget, Trade-offs & Verification

- **Upfront Capacity Planning**: Pre-sized TypedArray stores reserve contiguous memory up front (`MAX_ENTITIES * bytesPerField`). Size `MAX_ENTITIES` realistically for your genre (e.g., 16k–65k) and recycle removed entity IDs cleanly—always zero out component slots on `addComponent` or `onAdd` so recycled IDs never inherit stale velocities or flags.
- **Strings & Dynamic Metadata**: TypedArrays excel at numeric simulation state, not variable-length strings or nested JSON inventories. Keep string labels, dialog IDs, or UI metadata in sparse JS `Map<number, T>` stores or string-intern tables referenced by `Uint16Array` IDs.
- **No Built-In React Reactivity**: Unlike React-oriented ECS libraries, bitECS intentionally avoids UI subscriptions. Push throttled HUD snapshots (10–20 Hz) to your UI layer rather than binding React components directly to 60 Hz TypedArrays.
- **Verification Checklist**:
  - Benchmark 10,000+ entities running movement + collision queries in Chrome DevTools Performance and confirm <2 ms JS simulation time per frame with zero minor-GC spikes.
  - Spawn, remove, and respawn 5,000 entities in a loop to verify entity ID recycling resets all component fields cleanly without ghost transforms.
  - Confirm identical simulation output across two runs with the same fixed `dt` and seeded PRNG to validate determinism for replays or netcode.

## Source & Licensing

- **Repository**: [https://github.com/NateTheGreatt/bitECS](https://github.com/NateTheGreatt/bitECS)
- **License**: MPL-2.0 — weak file-level copyleft; commercial and proprietary games may import and bundle bitECS freely without open-sourcing game code, while modifications made directly to bitECS's own source files must remain under MPL-2.0.
