---
title: Babylon.js
tagline: Full-featured TypeScript 3D web game and rendering engine with dual WebGPU/WebGL2 backends, PBR materials, Havok physics, and visual shader tools.
kind: library
category: rendering-lighting
platforms:
  - webgpu
  - webgl
tags:
  - babylonjs
  - webgpu
  - webgl2
  - game-engine
  - pbr
  - gltf
  - physics
  - typescript
license: Apache-2.0
repo_url: https://github.com/BabylonJS/Babylon.js
demo_url: https://www.babylonjs.com/
image_url: ""
install_cmd: npm install @babylonjs/core
author:
  github: BabylonJS
  name: Babylon.js Team
  url: https://github.com/BabylonJS
verify_note: Reviewed BabylonJS/Babylon.js modular @babylonjs/* ES6 packages, WebGPUEngine, Snapshot Rendering, glTF/KTX2/Draco loaders, and Havok integration.
agent_prompt: |
  You are helping a game developer build or extend a browser 3D game using Babylon.js (https://github.com/BabylonJS/Babylon.js).
  1. Read the repository README, docs (https://doc.babylonjs.com/), and Apache-2.0 LICENSE first, and check installed `@babylonjs/*` versions so all sibling packages (`@babylonjs/core`, `@babylonjs/loaders`, `@babylonjs/gui`, `@babylonjs/inspector`) stay version-locked.
  2. Ask the user whether they want a WebGPU-first setup with automatic WebGL2 fallback (`WebGPUEngine` -> `Engine`), which optional subsystems they need (glTF/KTX2 loaders, Havok WASM physics, 2D/3D GUI, WebXR), and their target bundle size budget.
  3. Ask before installing packages or modifying bundler config (especially WASM asset copying for `@babylonjs/havok` or local Draco/KTX2 decoders).
  4. Always import from granular `@babylonjs/core/...` ES6 subpaths (e.g., `@babylonjs/core/Engines/webgpuEngine`, `@babylonjs/core/Meshes/meshBuilder`) instead of barrel-importing the entire library so Vite/Rollup tree-shaking strips unused features.
  5. Register side-effect modules explicitly when needed (e.g., `@babylonjs/loaders/glTF`, `@babylonjs/core/Loading/sceneLoader`) and keep `@babylonjs/inspector` dynamically imported behind `import.meta.env.DEV`.
  6. Verify by testing clean engine/scene disposal, resize handling (`engine.resize()`), WebGPU-to-WebGL2 fallback behavior, and production bundle size.
capabilities:
  - lighting-post-processing
  - global-illumination
  - gaussian-splatting
  - photorealistic-environments
  - procedural-cities
  - living-cities
  - webgpu-optimization
  - lod-impostors
search_terms:
  - photorealistic lighting
  - real-time rendering
  - photorealistic 3D scenes
  - Gaussian splatting
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
  - multiplayer netcode
  - rollback sync
technology:
  - WebGPU
  - WebGL
  - WGSL
  - TypeScript
  - WebAssembly
threejs_integration: ready
related:
  - playcanvas-engine
  - brush
  - niagara
  - bgfx
---

> Open-source project by **[BabylonJS](https://github.com/BabylonJS)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Unlike minimal rendering libraries that leave you assembling your own asset pipeline, physics integration, GUI system, camera rigs, and scene inspector from disparate packages, **Babylon.js** ships as a cohesive, batteries-included TypeScript 3D game engine designed specifically for the web—backed by strict backwards-compatibility guarantees and dual WebGPU/WebGL2 support.

For teams building rich browser RPGs, multiplayer sandboxes, WebXR experiences, or interactive 3D worlds, Babylon.js provides production PBR rendering, Snapshot Rendering for WebGPU draw-call throughput, Havok WASM physics, a full glTF 2.0 + KTX2 + Draco + Meshopt + Gaussian Splatting loader stack, and an in-browser visual Inspector and Node Material Editor out of the box.

## Key Capabilities & Technical Architecture

- **Production WebGPU & WebGL2 Dual Backends**: Run `WebGPUEngine` with automatic fallback to WebGL2 `Engine` using the same scene graph and materials. WebGPU mode unlocks WGSL compute shaders, storage buffers, and **Snapshot Rendering** (pre-recorded `GPURenderBundle` command replay that dramatically slashes per-frame CPU overhead).
- **Physically Based Rendering & Node Tools**: Full PBR metallic-roughness pipeline with clearcoat, sheen, anisotropy, iridescence, subsurface scattering, transmission, prefiltered IBL environments, cascaded shadow maps (CSM), and Screen-Space Reflections—plus visual **Node Material Editor (NME)** and **Node Geometry Editor (NGE)** graphs exportable as JSON or TypeScript.
- **Modular Tree-Shakable ES6 Packages**: Split into `@babylonjs/core`, `@babylonjs/loaders`, `@babylonjs/materials`, `@babylonjs/gui`, `@babylonjs/procedural-textures`, `@babylonjs/inspector`, and `@babylonjs/havok` so games bundle only the exact subsystems they import.
- **Complete Game Subsystems**: Built-in animation state blending, skeletal retargeting, morph targets, spatial WebAudio, GPU/CPU particle systems, Havok Physics v2 plugin, thin instances (`thinInstanceSetBuffer`) for massive foliage/prop counts, WebXR camera/controller helpers, and 3D Gaussian Splatting (`GaussianSplattingMesh`).
- **Built-In Live Scene Inspector**: Dynamically load `@babylonjs/inspector` in dev builds to inspect scene hierarchies, tweak PBR parameters live, view bounding boxes/skeletons, profile draw calls, and export scene snapshots.

## Integration & Implementation Playbook

1. **Install Modular Packages (Keep Versions Aligned)**:
   ```bash
   npm install @babylonjs/core @babylonjs/loaders
   # Optional: npm install @babylonjs/havok @babylonjs/gui
   ```
2. **Initialize WebGPU with Clean WebGL2 Fallback**:
   ```ts
   import { Engine } from '@babylonjs/core/Engines/engine';
   import { WebGPUEngine } from '@babylonjs/core/Engines/webgpuEngine';
   import { Scene } from '@babylonjs/core/scene';
   import '@babylonjs/loaders/glTF';

   async function createEngine(canvas: HTMLCanvasElement) {
     if (await WebGPUEngine.IsSupportedAsync) {
       const webgpu = new WebGPUEngine(canvas, { antialias: true });
       await webgpu.initAsync();
       return webgpu;
     }
     return new Engine(canvas, true);
   }

   const engine = await createEngine(canvas);
   const scene = new Scene(engine);
   window.addEventListener('resize', () => engine.resize());
   engine.runRenderLoop(() => scene.render());
   ```
3. **Prefer Granular Subpath Imports**: Import directly from `@babylonjs/core/Materials/PBR/pbrMaterial` and `@babylonjs/core/Cameras/arcRotateCamera` rather than top-level `@babylonjs/core`. This routinely trims hundreds of kilobytes off production JS payloads.
4. **Use Thin Instances & Frozen Materials for Static Worlds**: For repeated props, trees, or architectural tiles, batch transforms with `mesh.thinInstanceSetBuffer('matrix', matrices)` and call `material.freeze()` / `mesh.freezeWorldMatrix()` on static level geometry to eliminate redundant per-frame matrix and uniform checks.
5. **Self-Host Decoder Binaries for Offline/Low-Latency Loads**: By default, Babylon's Draco and KTX2 loaders pull WASM decoders from Babylon's CDN; override `DracoCompression.Configuration` and `KhronosTextureContainer2.URLConfig` to serve pinned decoders from your own `public/` directory.

## Performance Budget, Trade-offs & Verification

- **Bundle Footprint vs. Engine Completeness**: Babylon.js is heavier than a bare-bones WebGL wrapper if imported naively from the root barrel. Strict subpath imports + lazy-loading `@babylonjs/inspector` and `@babylonjs/havok` keep initial boot payloads lean while preserving full engine capability.
- **Snapshot Rendering Constraints**: Enabling `engine.snapshotRendering = true` in WebGPU delivers massive CPU gains for complex scenes, but requires switching to `SNAPSHOTRENDERING_STANDARD` or `SNAPSHOTRENDERING_FAST` thoughtfully whenever meshes, materials, or shadow casters are dynamically added/removed.
- **Version Locking**: Never mix minor/patch versions across `@babylonjs/core`, `@babylonjs/loaders`, and `@babylonjs/gui`—mismatched builds cause subtle runtime prototype errors.
- **Verification Checklist**:
  - Test both WebGPU and forced-WebGL2 paths to confirm materials, shadows, and post-processing look identical across backends.
  - Open the Scene Inspector statistics panel to audit active meshes, active indices, draw calls, and shader compilation stalls during gameplay.
  - Inspect the production Vite/Rollup bundle report to verify `@babylonjs/inspector` and unused loaders are excluded from release chunks.

## Source & Licensing

- **Repository**: [https://github.com/BabylonJS/Babylon.js](https://github.com/BabylonJS/Babylon.js)
- **Live Examples & Docs**: [https://www.babylonjs.com/](https://www.babylonjs.com/)
- **License**: Apache-2.0 — permissive for commercial, studio, and indie games.
