---
title: three.quarks
tagline: High-performance batched particle system and VFX engine for Three.js with visual authoring, trails, mesh emitters, and sub-emitters.
kind: library
category: shaders-vfx
platforms:
  - threejs
  - webgl
  - webgpu
tags:
  - threejs
  - particles
  - vfx
  - shaders
  - webgl
  - webgpu
  - instancing
  - trails
license: MIT
repo_url: https://github.com/Alchemist0823/three.quarks
demo_url: https://quarks.art/
image_url: https://raw.githubusercontent.com/Alchemist0823/three.quarks/master/landing.png
install_cmd: npm install three.quarks
author:
  github: Alchemist0823
  name: Alchemist0823
  url: https://github.com/Alchemist0823
verify_note: Reviewed Alchemist0823/three.quarks BatchedRenderer, ParticleSystem behaviors, QuarksLoader JSON pipeline, and trail/mesh emitters.
agent_prompt: |
  You are helping a game developer integrate three.quarks (https://github.com/Alchemist0823/three.quarks) into a Three.js WebGL or WebGPU game.
  1. Read the repository README and MIT LICENSE first, and verify the installed `three` version in `package.json` matches the peer dependency range of `three.quarks`.
  2. Ask the user whether they are authoring VFX programmatically in TypeScript/JavaScript or loading exported JSON presets from quarks.art via `QuarksLoader`.
  3. Ask before installing packages or adding a persistent `BatchedRenderer` to the active Three.js scene and main render loop.
  4. Wire a single shared `BatchedRenderer` per scene, attach `ParticleSystem` emitters via `batchedRenderer.addSystem(system)` and `scene.add(system.emitter)`, and drive simulation with clamped frame deltas (`Math.min(delta, 0.05)`) inside `batchedRenderer.update(dt)`.
  5. Reuse pooled particle systems for recurring gameplay bursts (weapon muzzle flashes, impacts, footsteps) using `restart()` or `pause()` rather than allocating and disposing geometries per hit.
  6. Verify by inspecting `renderer.info.render.calls` while spawning 20+ simultaneous effects to confirm draw-call batching, and confirm `dispose()` frees buffers and removes systems cleanly on level unload.
capabilities:
  - shader-vfx
  - lighting-post-processing
  - volumetric-clouds
  - cloud-shadows
  - weather-precipitation
  - wind-simulation
  - procedural-cities
  - living-cities
search_terms:
  - real-time shaders
  - visual effects
  - realistic weather
  - moving cloud cover
  - dynamic weather
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
  - threejs
technology:
  - Three.js
  - WebGL
  - WebGPU
threejs_integration: ready
related:
  - hunyuan3d-2-1
  - lygia
  - rtxns
  - slang
---

> Open-source project by **[Alchemist0823](https://github.com/Alchemist0823)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Building combat feedback, magic spells, explosions, weather, and environmental ambience in raw Three.js usually stalls out between two poor extremes: naive `THREE.Points` clouds that lack rotation, ribbons, and mesh particles, or dozens of individual meshes that explode draw calls and choke mobile WebGL/WebGPU frame budgets.

**three.quarks** brings a Unity Shuriken-style modular VFX architecture straight to Three.js. It combines a single-pass instanced `BatchedRenderer` with composable emission shapes, life-cycle curves, turbulence noise, stretched billboards, ribbons/trails, and sub-emitters—plus a browser-based visual editor (`quarks.art`) that exports compact JSON presets so technical artists and solo devs can iterate on game feel without recompiling shaders.

## Key Capabilities & Technical Architecture

- **Instanced `BatchedRenderer` Draw-Call Merging**: Groups compatible particle systems that share a material, blending mode, and render mode into minimal instanced draw calls, maintaining 60 fps even when dozens of spell hits and debris bursts fire simultaneously.
- **Versatile Render Modes**: Supports camera-facing `BillBoard`, velocity-aligned `StretchedBillBoard`, oriented `HorizontalBillBoard` / `VerticalBillBoard`, arbitrary 3D `Mesh` particles (sparks, shards, coins), and continuous GPU-friendly `Trail` ribbons for sword slashes and projectiles.
- **Composable Shape Emitters & Life Behaviors**: Ships with `PointEmitter`, `SphereEmitter`, `ConeEmitter`, `DonutEmitter`, `GridEmitter`, and `MeshSurfaceEmitter`, paired with stackable behaviors including `SizeOverLife`, `ColorOverLife`, `SpeedOverLife`, `RotationOverLife`, `ForceOverLife`, `Noise`, `FrameOverLife` (flipbook spritesheets), `ApplyCollision`, and `EmitSubParticleSystem`.
- **Bezier Curves & Random Intervals**: Parameters accept `ConstantValue`, `IntervalValue`, `PiecewiseBezier`, `ColorRange`, and `Gradient` generators for nuanced motion easing and color ramps over normalized particle age.
- **Data-Driven `QuarksLoader` Pipeline**: Load authored multi-emitter prefabs from JSON directly into a scene graph (`QuarksUtil.addToBatchRenderer`), decoupling VFX iteration from gameplay code.

## Integration & Implementation Playbook

1. **Create a Scene-Wide `BatchedRenderer`**:
   ```ts
   import * as THREE from 'three';
   import {
     BatchedRenderer,
     ParticleSystem,
     ConeEmitter,
     IntervalValue,
     ConstantValue,
     ColorRange,
     RenderMode,
     SizeOverLife,
     PiecewiseBezier,
     Bezier,
   } from 'three.quarks';

   const batchRenderer = new BatchedRenderer();
   scene.add(batchRenderer);

   const impactVfx = new ParticleSystem({
     duration: 1.0,
     looping: false,
     startLife: new IntervalValue(0.3, 0.7),
     startSpeed: new IntervalValue(3, 8),
     startSize: new IntervalValue(0.2, 0.5),
     startColor: new ColorRange(
       new THREE.Vector4(1, 0.85, 0.3, 1),
       new THREE.Vector4(1, 0.3, 0.05, 1)
     ),
     worldSpace: true,
     emissionOverTime: new ConstantValue(0),
     emissionBursts: [{ time: 0, count: new ConstantValue(32), cycle: 1, interval: 0.01, probability: 1 }],
     shape: new ConeEmitter({ radius: 0.15, angle: 0.6 }),
     material: new THREE.MeshBasicMaterial({
       map: sparkTexture,
       blending: THREE.AdditiveBlending,
       transparent: true,
       depthWrite: false,
     }),
     renderMode: RenderMode.StretchedBillBoard,
     behaviors: [
       new SizeOverLife(new PiecewiseBezier([[new Bezier(1, 0.7, 0.2, 0), 0]])),
     ],
   });

   batchRenderer.addSystem(impactVfx);
   scene.add(impactVfx.emitter);
   ```
2. **Drive Simulation in the Game Loop**: Call `batchRenderer.update(Math.min(delta, 0.05))` once per animation frame before `renderer.render(scene, camera)` so tab-switch stalls do not trigger massive burst catches.
3. **Load Visual Editor Presets**: Use `QuarksLoader` to import `.json` bundles exported from `quarks.art`, attach them to character sockets or weapon bones with `worldSpace: true` for trailing smoke, and trigger bursts via `QuarksUtil.restartAllParticleSystems(effectGroup)`.
4. **Pool High-Frequency Effects**: Pre-warm fixed pools for bullets, footsteps, and hit sparks; move `system.emitter.position` and call `system.restart()` instead of constructing new `ParticleSystem` instances mid-combat.
5. **Teardown on Scene Switch**: Remove systems via `batchRenderer.deleteSystem(system)` and call `system.dispose()` so internal instanced buffers and cloned materials are released.

## Performance Budget, Trade-offs & Verification

- **Overdraw & Fill-Rate Budget**: Additive and alpha-blended particles with large screen-space sizes quickly become fragment-bound on integrated GPUs and mobile devices. Keep `depthWrite: false`, cap `maxParticle` counts tightly per emitter, and trim empty alpha margins on spritesheets.
- **Material Batch Splits**: Every unique material configuration (different texture atlas, blending mode, or `renderOrder`) creates a separate batch inside `BatchedRenderer`. Pack related VFX flipbooks into shared texture atlases to keep draw calls in single digits.
- **CPU Simulation Overhead**: Particle updates run on the CPU per active particle; for 100,000+ ambient particles (rain, starfields, GPU dust), a dedicated WebGPU compute or custom vertex-shader particle system is more suitable than CPU-stepped emitters.
- **Verification Checklist**:
  - Check `renderer.info.render.calls` during a heavy combat stress test to confirm multiple emitters share batches.
  - Test `worldSpace: true` emitters attached to fast-moving projectiles to verify trails detach cleanly rather than rigidly following the parent transform.
  - Switch browser tabs for 5 seconds and return to verify clamped `dt` prevents particle explosion spikes.

## Source & Licensing

- **Repository**: [https://github.com/Alchemist0823/three.quarks](https://github.com/Alchemist0823/three.quarks)
- **Live Editor & Demos**: [https://quarks.art/](https://quarks.art/)
- **License**: MIT — permissive for commercial and indie games.
