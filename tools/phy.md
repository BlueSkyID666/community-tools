---
title: Phy (Multi-Engine Three.js Physics)
tagline: Unified Three.js physics facade abstracting Jolt, Rapier, Ammo, and PhysX behind a Web Worker command batch and segmented Float32Array snapshot protocol.
kind: library
category: gameplay-physics
platforms:
  - threejs
  - webgpu
  - webgl
tags:
  - physics
  - threejs
  - web-worker
  - jolt
  - rapier
  - ammo
  - javascript
  - wasm
license: MIT
repo_url: https://github.com/lo-th/phy
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/lo-th/phy.git
author:
  github: lo-th
  name: lo-th
  url: https://github.com/lo-th
agent_prompt: |
  Study `lo-th/phy` before modifying the user's project.
  1. Read the repository README and confirm MIT license compliance.
  2. Inspect the layout config, main-thread motor, and backend worker adapters:
     - `src/core/Config.js` (`initArray`, `getArray`)
     - `src/motor/Engine.js` (`noBuffer`, `settings`, `outsideStep`, `reflow`, `addToFlow`, `isBuffer`, `stepItems`)
     - `src/_jolt/engine.js`, `src/_ammo/engine.js`, `src/_rapier/engine.js` (`returnMessage`, `ArPos`, `tmpStep`, `dispatch`, `stepSimulation`/`timestep`/`deltaTime`)
  3. Ask the user whether they want to integrate `phy` directly into their Three.js scene or adopt its segmented `Float32Array` + command-batch worker protocol for their own Rapier/Jolt/Ammo setup, and confirm before adding packages or overwriting files.
  4. Preserve key transport invariants: prefix-sum float-element segment bases (`ArPos`), strict `remove -> add -> change` command batch ordering, single in-flight ping-pong buffer ownership (returning transferred `ArrayBuffer`s in `poststep` without touching them while detached), world-generation counters on reset to discard stale replies, and explicit solver substep parity across backends.
  5. Verify with deterministic checks: assert compact total lengths `54,700` (base/Jolt/Rapier), `58,300` (Ammo), `60,860` (PhysX) and joint base `32,000`; run an 8 Hz, 2-substep gravity `(0, -8, 0)` fixture from `(1, 0, 0)` velocity `(2, 0, 0)` across direct, worker-copy, and transfer modes and confirm identical `Ar[0..7] = [1.25, -0.09375, 0, 0, 0, 0, 1, 0]`; and test remove+re-add+change in one batch plus stale-world reply rejection.
verify_note: Reviewed lo-th/phy Config.js, motor Engine.js, and Jolt/Ammo/Rapier worker engine adapters.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - ocean-water
  - fluid-simulation
  - character-realism
  - skeletal-rigging
search_terms:
  - game physics
  - gameplay systems
  - realistic water
  - ocean waves
  - realistic characters
  - 3D avatars
  - physics
  - threejs
  - web worker
  - jolt
technology:
  - Three.js
  - WebGPU
  - WebGL
  - JavaScript
  - WebAssembly
threejs_integration: ready
related:
  - joltphysics-js
  - bitecs
  - camera-controls
  - ecctrl
---

> Open-source project by **[lo-th](https://github.com/lo-th)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Picking a WASM physics engine for a browser 3D game—Jolt, Rapier, Ammo (Bullet), PhysX, or Havok—usually locks your entire codebase into that solver's idioms, coordinate helpers, and main-thread stall behavior. Moving simulation off the main thread into a Web Worker helps frame pacing, but naive JSON-per-body `postMessage` serialization burns milliseconds in garbage collection every tick.

**Phy** solves both problems with a clean **multi-engine Three.js facade** powered by a **segmented `Float32Array` snapshot protocol**. Whether your game runs synchronously in-process or asynchronously in a Web Worker with transferable `ArrayBuffer` ping-ponging, the renderer reads bodies, joints, raycasts, contacts, characters, and vehicles from fixed numeric offsets without knowing which WASM solver produced them. For Directed Games projects—like vehicle simulations in **Directed Desert** or buoyancy/rigging tests in **Directed Workbench**—Phy is both a ready-to-drop library and a practical blueprint for zero-GC worker physics transport.

## Technical Architecture & Key Source Files

Phy decouples main-thread Three.js scene management from solver-specific worker backends through three layers:

- **Prefix-sum segmented layout** ([`initArray`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/core/Config.js#L4-L39), [`getArray` in `Config.js`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/core/Config.js#L44-L81)): Computes element-offset bases (`ArPos`) as prefix sums over fixed capacity×stride blocks: `body` (4,000×8 compact or ×14 full), `joint` (1,000×16), `ray` (100×11), `contact` (4,000×1), and `character` (100×16), with Ammo/PhysX appending `vehicle` (50×72) and PhysX appending `solver` (20×128).
- **Main-thread motor & command batching** ([`noBuffer`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/motor/Engine.js#L70-L86), [`settings`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/motor/Engine.js#L174-L207), [`outsideStep`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/motor/Engine.js#L277-L318), [`reflow`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/motor/Engine.js#L370-L384), [`addToFlow`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/motor/Engine.js#L416-L444), [`isBuffer`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/motor/Engine.js#L609-L631), [`stepItems` in `Engine.js`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/motor/Engine.js#L1135-L1149)): Defaults to 60 Hz fixed stepping, gravity `(0, -9.81, 0)`, compact body strides, and copy/direct transport (`noBuffer = true`, optional transferable `ArrayBuffer` ping-pong). Queues mutations into `flow`, consumes incoming `Ar` arrays per segment base via `stepItems`, and acknowledges with `poststep` carrying the next command batch.
- **Swappable solver adapters** ([Jolt `returnMessage`/`ArPos`/`tmpStep`/`deltaTime`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/_jolt/engine.js#L69-L168), [Jolt `tmpStep`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/_jolt/engine.js#L309-L366), [Ammo `dispatch`/`stepSimulation`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/_ammo/engine.js#L226-L328), [Rapier `dispatch`/`timestep`](https://github.com/lo-th/phy/blob/7fe6ca802f581bfdeb3835147bb1923f372cc622/src/_rapier/engine.js#L203-L271)): Every backend allocates the matching `Float32Array`, dispatches queued commands in strict `remove → add → change` order, guards re-entrant steps via `tmpStep >= 2`, steps its solver, and writes packed floats back into `Ar`. Note subtle adapter differences: Ammo and Rapier drain `flow` immediately on `poststep`, whereas Jolt defers dispatch until the next accepted `step`; Rapier executes `n` substeps at `T / n` even when fixed-step is off.

## Integration & Implementation Playbook

1. **Lock the snapshot layout at world creation:** Generate `ArPos` prefix sums in *float elements* (not bytes) and validate identical layout parameters on both main thread and worker. Keep layout fixed for the lifetime of a world; rebuild cleanly on mode switch (`compact` vs. `full`) or reset.
2. **Track active slots explicitly alongside the float buffer:** In a custom port, pair each packed snapshot with a lightweight `name -> slotIndex` map (or active bitmap), sequence number, and `worldGeneration` ID so unlisted spare slots are never misread and late messages from a destroyed world are discarded immediately.
3. **Order batched mutations deterministically:** Apply every `flow` batch strictly as `removals → additions → changes` while preserving arrival order inside each bucket. That guarantees removing and re-creating a named body followed by a transform update in the same frame targets the fresh body cleanly.
4. **Enforce single-owner buffer ping-pong:** Keep at most one snapshot in flight. In transfer mode, hand the `ArrayBuffer` back inside `poststep` and never read it again until the next `step` reply arrives; fall back transparently to structured clone or direct synchronous callbacks when transfers are off. Keep rendering the last copied pose while awaiting the next reply.
5. **Normalize solver substep semantics:** Start at 60 Hz with 1 substep (testing 2 substeps against trajectory logs if needed) and verify exact units (seconds vs. milliseconds) across backends—for instance, Jolt caps its internal accumulator at `10/60 s`, whereas outside-step stamps arrive in milliseconds.

## Performance Budget, Trade-offs & Verification

- **Memory & bandwidth footprint:** Compact base layouts (Jolt/Rapier) allocate **54,700 floats (~218.8 KiB)**; full velocity mode adds **96 KiB** (`+6` floats × 4,000 bodies). Compact Ammo and PhysX reserve **233.2 KiB** (58,300 floats) and **243.4 KiB** (60,860 floats). In copy mode at 60 Hz, cloning the compact base array moves **~13.1 MB/s** of raw floats—switching to transferable `ArrayBuffer` ping-pong drops copy bandwidth to near zero.
- **Common pitfalls:** Mixing byte offsets with float-element bases corrupting joint/vehicle reads; deadlocking transfer mode by forgetting to hand the buffer back on `poststep` or double-posting; stale deleted bodies flashing back on screen if world generation IDs aren't checked; and unexpected speed mismatches across engines when switching `fixe` or `substep` settings.
- **Verification checks:**
  - *Layout math:* Assert compact total lengths equal `54,700` (base), `58,300` (Ammo), and `60,860` (PhysX), joint base equals `32,000`, slot `3999` ends at element `31,999`, and slot `4000` is rejected.
  - *Cross-transport physics fixture:* Step a compact base layout at `8 Hz`, `2` substeps, gravity `(0, -8, 0)` with one body at `(1, 0, 0)`, velocity `(2, 0, 0)`, identity quaternion under semi-implicit Euler (`h = 1/16 s`): assert identical decoded `Ar[0..7] = [1.25, -0.09375, 0, 0, 0, 0, 1, 0]` across direct, worker-copy, and transfer modes.
  - *Batching & reset isolation:* Remove, re-add, and mutate the same body name in one batch and verify the mutation hits the replacement; increment world generation on reset and confirm delayed packets from the prior world are dropped.

## Source & Licensing

- **Repository:** [lo-th/phy](https://github.com/lo-th/phy)
- **License:** MIT — permissive for commercial and open-source Three.js/WebGPU projects (also verify individual third-party WASM physics engine licenses such as Jolt, Rapier, Ammo, or PhysX when bundling).
