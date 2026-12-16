---
title: JoltPhysics.js
tagline: WebAssembly port of JoltPhysics C++ bringing AAA rigid bodies, vehicles, ragdolls, soft bodies, and virtual characters to the browser.
kind: library
category: gameplay-physics
platforms:
  - threejs
  - webgpu
  - webgl
  - universal
tags:
  - physics
  - wasm
  - jolt-physics
  - threejs
  - rigid-body
  - character-controller
  - vehicles
  - ragdoll
license: MIT
repo_url: https://github.com/jrouwe/JoltPhysics.js
demo_url: https://jrouwe.github.io/JoltPhysics.js/
image_url: ""
install_cmd: npm install jolt-physics
author:
  github: jrouwe
  name: Jorrit Rouwe
  url: https://github.com/jrouwe
verify_note: Reviewed jrouwe/JoltPhysics.js Emscripten WASM flavors, BodyInterface, CharacterVirtual, VehicleConstraint, and manual destroy() lifecycle.
agent_prompt: |
  You are helping a game developer integrate JoltPhysics.js (https://github.com/jrouwe/JoltPhysics.js) into a Three.js, WebGL, or WebGPU browser game.
  1. Read the repository README, distribution flavors guide, and MIT LICENSE first.
  2. Ask the user which bundle flavor fits their hosting and scale: standard `jolt-physics` (separate `.wasm` asset), `jolt-physics/wasm-compat` (base64-inlined WASM for easy bundling), multi-threaded pthreads build (requires COOP/COEP headers for `SharedArrayBuffer`), or double-precision builds for large open worlds.
  3. Ask before installing `jolt-physics` or modifying bundler config (Vite `optimizeDeps.exclude`, WASM asset copying, or server COOP/COEP headers).
  4. Initialize `Jolt` asynchronously once, configure `ObjectLayerPairFilterTable`, `BroadPhaseLayerInterfaceTable`, and `JoltInterface`, and step physics inside a clamped fixed-timestep accumulator (`joltInterface.Step(dt, subSteps)`) before copying rigid-body transforms (`GetPosition()`, `GetRotation()`) into Three.js meshes.
  5. Enforce strict Emscripten heap hygiene: wrap temporary `Jolt.Vec3`, `Jolt.Quat`, `Jolt.RVec3`, and `BodyCreationSettings` objects with `Jolt.destroy(obj)` immediately after use—or reuse pre-allocated scratch instances—so WASM memory never leaks.
  6. Verify with a stress test (100+ stacked rigid bodies + static `MeshShape` terrain + `CharacterVirtual` or vehicle) checking stable 60 fps, accurate Three.js visual-to-collider alignment, and flat WASM heap usage over 5 minutes of spawning/despawning bodies.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - weather-precipitation
  - wind-simulation
  - ocean-water
  - fluid-simulation
  - cloth-simulation
  - character-realism
search_terms:
  - game physics
  - gameplay systems
  - realistic weather
  - dynamic weather
  - realistic water
  - ocean waves
  - realistic cloth
  - garment simulation
  - realistic characters
  - 3D avatars
technology:
  - Three.js
  - WebGPU
  - WebGL
  - WebAssembly
threejs_integration: ready
related:
  - newton
  - ecctrl
  - fluid-hierarchical-task-network
  - phy
---

> Open-source project by **[jrouwe](https://github.com/jrouwe)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Browser 3D games often hit a ceiling when moving beyond simple rolling spheres: lightweight JS physics engines tunnel at high speeds, jitter on dense rigid-body stacks, or lack production-grade vehicle suspensions, articulated ragdolls, and stair-climbing character controllers.

**JoltPhysics.js** compiles Jorrit Rouwe's battle-tested C++ **JoltPhysics** engine (proven in AAA titles like *Horizon Forbidden West* and adopted as Godot's modern 3D physics backend) to WebAssembly via Emscripten. It brings rock-solid rigid-body dynamics, `CharacterVirtual` kinematic controllers, wheeled/tracked/motorcycle `VehicleConstraint` simulations, buoyancy, soft-body cloth, and deterministic fixed-step simulation directly into Three.js and WebGPU games—complete with optional WebAssembly SIMD, multi-threading, and double-precision coordinates.

## Key Capabilities & Technical Architecture

- **Production-Grade Rigid Body & Constraint Solver**: Supports boxes, spheres, capsules, tapered capsules, cylinders, convex hulls, compound shapes, heightfields, and static triangle `MeshShape`s, plus 6-DOF, hinge, slider, cone, distance, swing-twist, and gear/pulley constraints with reliable sleeping and continuous collision detection (CCD).
- **Best-in-Class `CharacterVirtual` Controller**: Purpose-built kinematic character physics with stick-to-floor, stair step-up (`ExtendedUpdate`), slope angle clamping, inner-body push interaction, and moving-platform inheritance without rigid-body bounce artifacts.
- **Full Vehicle, Ragdoll & Soft-Body Suites**: Includes realistic raycast/cylinder-cast wheeled cars, tracked tanks, and motorcycles (`VehicleConstraint`), multi-joint skeletal ragdolls (`RagdollSettings`) with motor-driven animation blending, water buoyancy impulses, and XPBD soft bodies.
- **Flexible WASM Distribution Flavors**: Ships modular npm entry points—standard external `.wasm`, single-file inline `wasm-compat` (zero bundler config), multi-threaded `SharedArrayBuffer` builds, and double-precision (`RVec3`) builds for kilometer-scale worlds.
- **Direct Collision Queries**: Exposes narrow-phase raycasts, shape casts (swept spheres/capsules), and broad-phase overlap queries through `PhysicsSystem.GetNarrowPhaseQuery()` for weapon ballistics, AI line-of-sight, and ground probes.

## Integration & Implementation Playbook

1. **Install & Choose Your Bundle Flavor**:
   Run `npm install jolt-physics`. For Vite/Webpack prototyping without custom WASM asset rules, start with `import initJolt from 'jolt-physics/wasm-compat'`; for production caching and smallest transfer size, load the external `.wasm` binary from `jolt-physics`.
2. **Initialize Jolt & Configure Collision Layers**:
   ```ts
   import initJolt from 'jolt-physics/wasm-compat';

   const Jolt = await initJolt();
   const LAYER_NON_MOVING = 0;
   const LAYER_MOVING = 1;
   const NUM_LAYERS = 2;

   const objectFilter = new Jolt.ObjectLayerPairFilterTable(NUM_LAYERS);
   objectFilter.EnableCollision(LAYER_NON_MOVING, LAYER_MOVING);
   objectFilter.EnableCollision(LAYER_MOVING, LAYER_MOVING);

   const bpInterface = new Jolt.BroadPhaseLayerInterfaceTable(NUM_LAYERS, 2);
   bpInterface.MapObjectToBroadPhaseLayer(LAYER_NON_MOVING, new Jolt.BroadPhaseLayer(0));
   bpInterface.MapObjectToBroadPhaseLayer(LAYER_MOVING, new Jolt.BroadPhaseLayer(1));

   const settings = new Jolt.JoltSettings();
   settings.mObjectLayerPairFilter = objectFilter;
   settings.mBroadPhaseLayerInterface = bpInterface;
   settings.mObjectVsBroadPhaseLayerFilter =
     new Jolt.ObjectVsBroadPhaseLayerFilterTable(bpInterface, 2, objectFilter, NUM_LAYERS);

   const joltInterface = new Jolt.JoltInterface(settings);
   Jolt.destroy(settings);

   const physicsSystem = joltInterface.GetPhysicsSystem();
   const bodyInterface = physicsSystem.GetBodyInterface();
   ```
3. **Sync Bodies to Three.js in a Fixed-Timestep Loop**:
   Accumulate frame `delta` (clamped to `<= 0.05s`), step at `1 / 60` (`joltInterface.Step(fixedDt, 1)`), and copy `body.GetPosition()` and `body.GetRotation()` into each linked `THREE.Mesh`'s `position` and `quaternion`. Call `physicsSystem.OptimizeBroadPhase()` once after spawning your static level geometry.
4. **Enforce `Jolt.destroy()` Hygiene**:
   Emscripten C++ bindings are **not** garbage-collected automatically. Immediately call `Jolt.destroy(tmpVec)` on every temporary `Jolt.Vec3`, `Jolt.RVec3`, `Jolt.Quat`, `BodyCreationSettings`, or `ShapeSettings` you allocate, or maintain module-level reusable scratch vectors.

## Performance Budget, Trade-offs & Verification

- **WASM Payload & Threading Headers**: The standard WASM binary is larger than pure-JS engines (~500 KB–1 MB gzipped depending on flavor). Multi-threaded builds unlock parallel island solving across Web Workers but require `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp` HTTP headers on your host.
- **Manual Memory Discipline**: Forgetting `Jolt.destroy()` inside a 60 Hz gameplay loop (e.g., allocating `new Jolt.Vec3()` every frame for raycasts) will silently grow the WASM linear heap until the browser tab crashes. Wrap raycast/impulse helpers with pre-allocated scratch vectors.
- **Static Mesh Baking**: Build level colliders from simplified, low-poly collision geometry (`MeshShapeSettings` + `TriangleList`) rather than high-poly render meshes, and call `OptimizeBroadPhase()` after loading a level to keep broad-phase queries fast.
- **Verification Checklist**:
  - Render wireframe debug colliders (or Jolt's `DebugRenderer` callbacks) over your Three.js scene to confirm scale, handedness, and quaternion alignment match visuals exactly.
  - Drop 150 dynamic boxes onto a static `MeshShape` floor and verify they settle cleanly to sleep (`body.IsActive() === false`) without jitter or tunneling.
  - Spawn and destroy 500 bodies (calling `bodyInterface.RemoveBody` + `DestroyBody`) while inspecting `Jolt.HEAPU8.byteLength` to confirm zero WASM memory leaks.

## Source & Licensing

- **Repository**: [https://github.com/jrouwe/JoltPhysics.js](https://github.com/jrouwe/JoltPhysics.js)
- **Live Interactive Demos**: [https://jrouwe.github.io/JoltPhysics.js/](https://jrouwe.github.io/JoltPhysics.js/)
- **License**: MIT — permissive for commercial and indie games.
