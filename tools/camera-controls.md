---
title: camera-controls
tagline: Production-ready Three.js camera controller with damped smooth transitions, mesh collision, framing helpers, and state serialization.
kind: library
category: gameplay-physics
platforms:
  - threejs
  - webgl
  - webgpu
tags:
  - threejs
  - camera
  - controls
  - orbit
  - rts-camera
  - collision
  - damping
  - input
license: MIT
repo_url: https://github.com/yomotsu/camera-controls
demo_url: https://yomotsu.github.io/camera-controls/examples/basic.html
image_url: ""
install_cmd: npm install camera-controls
author:
  github: yomotsu
  name: Akihiro Oyamada (yomotsu)
  url: https://github.com/yomotsu
verify_note: Reviewed yomotsu/camera-controls API, smooth damped transitions, colliderMeshes, fitToBox, boundary clamping, and state serialization.
agent_prompt: |
  You are helping a game developer integrate camera-controls (https://github.com/yomotsu/camera-controls) into a Three.js WebGL or WebGPU game.
  1. Read the repository README and MIT LICENSE first, and check how the project currently manages its camera, animation loop, and pointer/keyboard inputs.
  2. Ask the user which camera archetype they need: tactical/RTS top-down pan & zoom, third-person orbit with wall collision (`colliderMeshes`), inspection viewer with `fitToBox`, or cinematic focus transitions (`setLookAt`).
  3. Ask before installing packages or replacing existing `OrbitControls` / custom input listeners on the renderer canvas.
  4. Call `CameraControls.install({ THREE: subsetOfTHREE })` once at startup (passing only required Three.js math classes for tree-shaking), instantiate `new CameraControls(camera, renderer.domElement)`, and drive `controls.update(delta)` every frame with real elapsed seconds.
  5. Configure angle/distance clamps, `setBoundary(box3)` for world bounds, `mouseButtons` / `touches` mappings, and `colliderMeshes` (paired with `three-mesh-bvh` for complex levels) when wall occlusion prevention is required.
  6. Verify by testing smooth `await controls.setLookAt(..., true)` transitions, camera collision against indoor walls, boundary clamping, and clean `controls.dispose()` on teardown.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - game physics
  - gameplay systems
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - threejs
  - camera
  - controls
  - orbit
technology:
  - Three.js
  - WebGL
  - WebGPU
threejs_integration: ready
related:
  - bitecs
  - limboai
  - phantom-camera
  - recastnavigation
---

> Open-source project by **[yomotsu](https://github.com/yomotsu)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Three.js's built-in `OrbitControls` is fine for spinning a single preview cube, but shipping a real strategy game, city builder, third-person adventure, or diorama puzzle quickly exposes its limits: no smooth animated focus transitions, no Promise-based camera choreography, clunky target/position synchronization, no world-boundary clamping, and no camera-vs-wall collision.

**camera-controls** is a battle-tested, frame-rate-independent camera rig built for interactive 3D apps and games. It replaces raw `OrbitControls` with exponential critically-damped motion, async transition APIs (`setLookAt`, `fitToBox`, `dollyTo`, `rotateTo`), built-in `colliderMeshes` raycast collision, configurable mouse/touch bindings, and JSON state save/restore—working seamlessly across `PerspectiveCamera` and `OrthographicCamera`.

## Key Capabilities & Technical Architecture

- **Critically Damped, Frame-Rate-Independent Transitions**: Every programmatic move (`setLookAt`, `setTarget`, `setPosition`, `truck`, `dolly`, `rotate`, `zoomTo`) accepts an `enableTransition` flag and returns a `Promise` that resolves when damping settles (`smoothTime`, `draggingSmoothTime`), making scripted camera focus and cutscene blends effortless.
- **Automatic Framing (`fitToBox` & `fitToSphere`)**: Computes exact camera distance and target offsets to frame any `THREE.Object3D`, `Box3`, or `Sphere` with configurable viewport padding—ideal for inventory inspect modes, tactical unit focus, and editor viewports.
- **Built-In Wall Collision (`colliderMeshes`)**: Raycasts from the target toward the camera against assigned level meshes so third-person and indoor cameras pull forward cleanly instead of clipping behind walls.
- **Play-Area Clamping & Input Remapping**: Enforce map limits via `setBoundary(box3)` (with optional `boundaryEnclosesCamera`), polar/azimuthal angle locks, min/max distance, and full remapping of `mouseButtons` (left/middle/right/wheel) and multi-touch gestures (`touches.one/two/three`) for RTS or CAD-style controls.
- **Tree-Shakable Three.js Subset Injection**: `CameraControls.install({ THREE })` accepts a minimal subset of Three.js math classes so bundlers avoid pulling unused core modules.

## Integration & Implementation Playbook

1. **Install Subset & Initialize Controls**:
   ```ts
   import * as THREE from 'three';
   import CameraControls from 'camera-controls';

   CameraControls.install({ THREE });

   const controls = new CameraControls(camera, renderer.domElement);
   controls.smoothTime = 0.25;
   controls.draggingSmoothTime = 0.12;
   controls.minDistance = 3;
   controls.maxDistance = 60;
   controls.maxPolarAngle = Math.PI * 0.46; // keep above ground plane
   controls.dollyToCursor = true; // RTS/map zoom toward mouse pointer

   // Clamp target inside playable map bounds
   controls.setBoundary(
     new THREE.Box3(new THREE.Vector3(-100, 0, -100), new THREE.Vector3(100, 30, 100))
   );
   ```
2. **Drive `controls.update(delta)` in Your Frame Loop**:
   ```ts
   const clock = new THREE.Clock();
   function tick() {
     const delta = clock.getDelta();
     const hasUpdated = controls.update(delta);
     // Optionally render on-demand in editor/menu screens when hasUpdated is true
     renderer.render(scene, camera);
     requestAnimationFrame(tick);
   }
   ```
3. **Choreograph Gameplay Focus Transitions**: Use `await controls.setLookAt(camX, camY, camZ, targetX, targetY, targetZ, true)` or `await controls.fitToBox(selectedUnit, true, { paddingTop: 1, paddingBottom: 1, paddingLeft: 1, paddingRight: 1 })` to smoothly glide to dialogue targets, quest landmarks, or tactical selections.
4. **Enable Camera Wall Collision**: Assign simplified level collision meshes (ideally accelerated with `three-mesh-bvh`) to `controls.colliderMeshes = [levelColliderMesh]` so the camera never pokes through ceilings or dungeon walls.
5. **Save, Restore & Clean Up**: Snapshot camera presets with `controls.toJSON()` / `controls.fromJSON(json, true)` for bookmark hotkeys, and always invoke `controls.dispose()` when tearing down a view to detach DOM pointer listeners.

## Performance Budget, Trade-offs & Verification

- **Collider Mesh Complexity**: `colliderMeshes` runs a Three.js raycast on every active camera update. Passing high-poly raw visual meshes without `three-mesh-bvh` will stall frame times; always supply either low-poly proxy colliders or BVH-indexed geometry.
- **Avoid Fighting Controls Directly**: Never mutate `camera.position` or `camera.lookAt()` directly while `CameraControls` owns the camera—the next `controls.update()` will overwrite it. Always update through `setLookAt`, `moveTo`, or `setPosition` (with `enableTransition: false` for hard cuts).
- **On-Demand Rendering Savings**: `controls.update(delta)` returns a boolean indicating whether the camera actually moved, allowing pause screens, character creators, and level editors to skip redundant renders and save laptop/mobile battery.
- **Verification Checklist**:
  - Test `dollyToCursor` on both `PerspectiveCamera` and `OrthographicCamera` across high-DPI (`devicePixelRatio > 1`) screens.
  - Trigger overlapping `setLookAt` calls rapidly (e.g., clicking multiple map pins) and confirm transitions interrupt smoothly without snapping.
  - Orbit the camera into a tight corner with `colliderMeshes` active to verify smooth pull-in and smooth recovery once unobstructed.

## Source & Licensing

- **Repository**: [https://github.com/yomotsu/camera-controls](https://github.com/yomotsu/camera-controls)
- **Live Examples & Docs**: [https://yomotsu.github.io/camera-controls/examples/basic.html](https://yomotsu.github.io/camera-controls/examples/basic.html)
- **License**: MIT — permissive for commercial and indie games.
