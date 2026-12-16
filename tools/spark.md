---
title: Spark (Three.js Gaussian Splatting)
tagline: World Labs' MIT-licensed 3D Gaussian Splatting renderer for Three.js fusing splats and PBR meshes with compressed formats, dynamic edits, and mobile speed.
kind: library
category: rendering-lighting
platforms:
  - threejs
  - webgl
  - webgpu
tags:
  - threejs
  - gaussian-splatting
  - 3dgs
  - spz
  - webgl
  - webgpu
  - rendering
  - photogrammetry
license: MIT
repo_url: https://github.com/sparkjsdev/spark
demo_url: ""
image_url: ""
install_cmd: npm install @sparkjsdev/spark
author:
  github: sparkjsdev
  name: SparkJS / World Labs
  url: https://github.com/sparkjsdev
verify_note: Reviewed sparkjsdev/spark SparkRenderer/SplatMesh API, multi-format (.SPZ/.PLY/.SOG/.KSPLAT/.SPLAT) support, dynamic editing, and MIT license.
agent_prompt: |
  You are helping a game developer integrate Spark (`@sparkjsdev/spark`, https://github.com/sparkjsdev/spark) into a Three.js game or interactive 3D Gaussian Splatting scene.
  1. Read the repository README, docs (https://sparkjs.dev/), and MIT LICENSE first, and verify `three` version compatibility in `package.json`.
  2. Ask the user which splat file format they are loading (prefer compressed `.spz`, `.sog`, or compressed `.ply` over bloated raw `.ply` for web delivery) and whether splats must depth-compose cleanly with standard Three.js PBR meshes, characters, or shadows.
  3. Ask before adding `@sparkjsdev/spark` to `package.json` or modifying the existing Three.js render loop.
  4. Wire `new SparkRenderer({ renderer })` into the scene alongside `SplatMesh({ url })` objects, set proper coordinate/quaternion orientation (many 3DGS captures are inverted Y/Z relative to Three.js), and ensure `SplatMesh` / `SparkRenderer` resources are disposed cleanly on level unmount.
  5. Note that 3DGS splats have no triangle collision mesh by default—guide the user to pair an invisible proxy collider mesh (with `three-mesh-bvh` or Rapier) for player walking, physics, and shadow-catcher planes.
  6. Verify by rendering a `.spz` or `.ply` splat together with an occluding Three.js `Mesh`, confirming accurate depth occlusion, smooth sorting during rapid camera rotation, and stable mobile/desktop frame rate.
capabilities:
  - lighting-post-processing
  - global-illumination
  - foliage-vegetation
  - wind-simulation
  - reflections
  - gaussian-splatting
  - photorealistic-environments
  - character-realism
search_terms:
  - photorealistic lighting
  - real-time rendering
  - realistic vegetation
  - procedural foliage
  - cinematic lighting
  - post-processing
  - photorealistic 3D scenes
  - Gaussian splatting
  - realistic characters
  - 3D avatars
technology:
  - Three.js
  - WebGL
  - WebGPU
threejs_integration: ready
related:
  - instanced-mesh
  - tinybvh
  - 3dgrut
  - brush
---
> Open-source project by **[sparkjsdev](https://github.com/sparkjsdev)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

3D Gaussian Splatting (3DGS) lets tiny indie teams drop photorealistic real-world scans, neural world captures, and TRELLIS-generated volumetric props straight into browser games—complete with view-dependent reflections, foliage depth, and lighting detail that traditional low-poly meshes can't match. Historically, however, web 3DGS viewers lived in isolated canvases that couldn't properly depth-compose multiple dynamic splat objects alongside standard Three.js characters, UI, and PBR props.

**Spark (`@sparkjsdev/spark`)**, built by **World Labs**, is a production-grade, MIT-licensed 3D Gaussian Splatting renderer designed natively for **Three.js**. It seamlessly fuses multiple `SplatMesh` objects with standard Three.js meshes (with accurate depth occlusion and global multi-splat sorting), reads every major compressed splat format (`.spz`, `.sog`, compressed `.ply`, `.splat`, `.ksplat`), supports real-time GPU splat animation/deformation, and runs smoothly across 98%+ of WebGL2 desktop and mobile devices.

## Key Capabilities & Technical Architecture

- **Native Three.js Scene-Graph Fusion**: Add `SparkRenderer` and any number of `SplatMesh` objects straight into your existing `THREE.Scene`. Splats sort accurately *across* multiple independent `SplatMesh` instances and depth-test cleanly against standard Three.js PBR characters, props, and transparent effects.
- **Broad Compressed Format Support**: Loads standard and compressed `.PLY`, Niantic's tiny `.SPZ`, PlayCanvas `.SOG`, `.SPLAT`, and `.KSPLAT` out of the box—slashing multi-hundred-megabyte raw splat captures down to web-streamable megabytes.
- **Dynamic & Editable Splats**: Unlike static point-cloud viewers, Spark supports transforming `SplatMesh` objects in real time, multi-viewpoint rendering (e.g., XR/VR, split-screen, portals), real-time color grading, displacement, skeletal deformation, and a GPU shader-graph system for procedural splat generation and VFX.
- **Rust/WASM + Portable WebGL2 Core**: Combines a fast Rust/WASM helper core with portable GPU rendering tuned for 98%+ device compatibility, including low-power mobile GPUs.

## Integration & Implementation Playbook

1. **Install & Mount in Three.js**:
   ```ts
   import * as THREE from 'three';
   import { SparkRenderer, SplatMesh } from '@sparkjsdev/spark';

   const spark = new SparkRenderer({ renderer });
   scene.add(spark);

   const environmentSplat = new SplatMesh({ url: '/splats/courtyard.spz' });
   // Align capture coordinate system with Three.js (+Y up) as needed
   environmentSplat.quaternion.set(1, 0, 0, 0);
   scene.add(environmentSplat);
   ```
2. **Always Compress Splats Before Shipping**: Never ship raw 150 MB uncompressed `.ply` files to players. Convert captures offline to **`.spz`** or **`.sog`** (typically 10×–20× smaller with negligible visual loss) so levels stream over standard broadband/mobile connections.
3. **Pair with Invisible Collision & Shadow Proxies**: Because Gaussian splats are volumetric clouds rather than triangle meshes, players and physics bullets pass straight through them unless backed by geometry. Export a decimated proxy mesh from your photogrammetry/world-gen pipeline, attach `three-mesh-bvh` or Rapier colliders to it, and place invisible Three.js `ShadowMaterial` receiver planes on floors so animated Three.js characters cast grounded shadows onto splat environments.
4. **Mix Hero PBR Meshes with Splat Environments**: Use Spark splats for atmospheric, high-detail worlds and distant vistas while keeping interactive doors, weapons, pickups, and animated characters as crisp Three.js GLB meshes.

## Performance Budget, Trade-offs & Verification

- **Overdraw & Splat Count Budgets**: Gaussian splats are alpha-blended, so fill-rate scales with both splat count and screen-space overlap. For 60 fps browser games on mid-range laptops and mobile devices, target **100k–500k splats** for active gameplay arenas (pruning near-transparent or tiny splats during capture export) and cap `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5–2))`.
- **Relighting Constraints**: Standard 3DGS captures bake capture-time illumination into spherical harmonics. Match your Three.js directional/environment lights to the splat's baked sun direction and tone so PBR characters blend convincingly into the scene.
- **Verification Checklist**:
  - Walk a Three.js PBR character in front of and behind foreground splat pillars/walls to confirm accurate Z-buffer occlusion with no sorting pops.
  - Rotate the camera rapidly 360° and move between multiple overlapping `SplatMesh` props to verify global depth sorting remains flicker-free.
  - Measure compressed `.spz`/`.sog` transfer size, load-to-first-frame time, and GPU memory cleanup after disposing a `SplatMesh` across level transitions.

## Source & Licensing

- **Repository**: [https://github.com/sparkjsdev/spark](https://github.com/sparkjsdev/spark)
- **Docs & Examples**: [https://sparkjs.dev/](https://sparkjs.dev/)
- **License**: MIT — permissive for commercial and indie games.
