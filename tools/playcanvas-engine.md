---
title: PlayCanvas Engine
tagline: Lightweight, MIT-licensed 3D web game engine built on WebGPU and WebGL2 with clustered lighting, entity-component architecture, and fast mobile boot.
kind: library
category: rendering-lighting
platforms:
  - webgpu
  - webgl
tags:
  - playcanvas
  - webgpu
  - webgl2
  - game-engine
  - clustered-lighting
  - gltf
  - gaussian-splatting
  - mobile-web
license: MIT
repo_url: https://github.com/playcanvas/engine
demo_url: https://playcanvas.com/
image_url: https://repository-images.githubusercontent.com/19696006/f792c200-9ae5-11ea-8193-af24596ab0c7
install_cmd: npm install playcanvas
author:
  github: playcanvas
  name: PlayCanvas
  url: https://github.com/playcanvas
verify_note: Reviewed playcanvas/engine standalone npm API, WebGPU/WebGL2 graphics device setup, clustered lighting, RenderGraph, and gsplat support.
agent_prompt: |
  You are helping a game developer build or integrate a browser 3D game with the standalone PlayCanvas Engine (https://github.com/playcanvas/engine).
  1. Read the repository README, examples, and MIT LICENSE first. Clarify that `playcanvas` works completely standalone via npm/ESM without requiring the hosted PlayCanvas cloud editor.
  2. Ask the user whether they want WebGPU-first with WebGL2 fallback (`createGraphicsDevice`), their target platform (desktop + mobile browsers, instant-load web portals), and whether they need glTF/KTX2/Draco loading, 3D Gaussian Splatting (`gsplat`), or physics (Rapier/Ammo).
  3. Ask before installing `playcanvas` or adding static WASM/asset decoder files to `public/`.
  4. Use modern ESM tree-shakable imports (`import { Application, Entity, createGraphicsDevice, ... } from 'playcanvas'`) and configure `createGraphicsDevice(canvas, { deviceTypes: ['webgpu', 'webgl2'] })` with explicit `glslangUrl` / `twgslUrl` only when WebGPU shader translation is needed for the pinned engine version.
  5. Structure gameplay cleanly using `Entity` hierarchies, components (`render`, `camera`, `light`, `anim`, `gsplat`), and explicit `app.destroy()` cleanup on teardown.
  6. Verify by checking draw calls, clustered lighting performance, canvas resize behavior (`FILLMODE_FILL_WINDOW` / `RESOLUTION_AUTO`), and WebGL2 fallback parity.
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
  - playcanvas
  - webgpu
technology:
  - WebGPU
  - WebGL
  - JavaScript
threejs_integration: ready
related:
  - babylon-js
  - brush
  - niagara
  - bgfx
---

> Open-source project by **[playcanvas](https://github.com/playcanvas)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Browser games live or die in the first three seconds of load time—especially on mobile networks and web game portals where multi-megabyte engine payloads destroy player retention. **PlayCanvas Engine** is a compact, MIT-licensed 3D web game engine engineered from day one for instant-load browser games, high mobile frame rates, and modern WebGPU + WebGL2 rendering.

Completely usable standalone as an npm ES module without the hosted PlayCanvas Editor, it packs an entity-component scene graph, clustered forward lighting for dozens of dynamic lights, a FrameGraph rendering architecture, skeletal animation state graphs, native glTF 2.0 + KTX2 + Draco loading, and industry-leading 3D Gaussian Splatting support into a remarkably lean runtime.

## Key Capabilities & Technical Architecture

- **WebGPU & WebGL2 Graphics Device (`createGraphicsDevice`)**: Automatically negotiates WebGPU with seamless WebGL2 fallback, exposing compute shaders, storage buffers, render passes, and hardware instancing through a unified `GraphicsDevice` abstraction.
- **Clustered Forward Lighting**: Evaluates dozens to hundreds of dynamic omni and spot lights (with optional cookies and shadow atlases) in a single forward pass by binning lights into 3D frustum clusters—ideal for stylized dungeons, neon cities, and multi-light indoor scenes without deferred G-buffer bandwidth penalties on mobile GPUs.
- **Entity-Component Architecture & Animation State Graph**: Ships with structured `Entity` trees, typed components (`render`, `camera`, `light`, `anim`, `sound`, `gsplat`, `element` UI), and a Unity-like state-machine animation blender (`AnimComponent`) out of the box.
- **Modern Asset & Splatting Pipeline**: Built-in support for glTF 2.0 / GLB, KTX2 Basis Universal compressed textures, Draco mesh compression, texture atlases, and production-grade 3D Gaussian Splatting (`gsplat` component with compressed `.sog`/`.ply` streaming and GPU sorting).
- **Composable Material & Shader Chunks**: `StandardMaterial` covers full PBR (metallic-roughness, clearcoat, sheen, iridescence, refraction, ambient occlusion) and supports surgical shader-chunk overrides without rewriting entire lighting pipelines from scratch.

## Integration & Implementation Playbook

1. **Install Standalone ESM Engine**:
   ```bash
   npm install playcanvas
   ```
2. **Bootstrap an Async WebGPU / WebGL2 Application**:
   ```ts
   import * as pc from 'playcanvas';

   const canvas = document.querySelector<HTMLCanvasElement>('#game-canvas')!;
   const device = await pc.createGraphicsDevice(canvas, {
     deviceTypes: [pc.DEVICETYPE_WEBGPU, pc.DEVICETYPE_WEBGL2],
     antialias: true,
   });

   const app = new pc.AppBase(canvas);
   app.init(
     new pc.AppOptions({
       graphicsDevice: device,
       componentSystems: [
         pc.RenderComponentSystem,
         pc.CameraComponentSystem,
         pc.LightComponentSystem,
       ],
       resourceHandlers: [pc.ContainerHandler, pc.TextureHandler],
     })
   );
   app.setCanvasFillMode(pc.FILLMODE_FILL_WINDOW);
   app.setCanvasResolution(pc.RESOLUTION_AUTO);
   app.start();
   ```
3. **Prefer `AppBase` + Explicit Systems Over Full `Application`**: Passing only the `componentSystems` and `resourceHandlers` your game uses enables aggressive Vite/Rollup tree-shaking so unused audio, UI, or legacy physics modules never enter your production bundle.
4. **Configure Clustered Lighting Budgets**: Tune `app.scene.lighting.cells` (e.g., `new pc.Vec3(12, 6, 12)`), `maxLightsPerCell`, and `shadowsEnabled` to match your level density—keeping cluster grid memory small while rendering dozens of dynamic point/spot lights smoothly at 60 fps.
5. **Batch Static Props & Use Hardware Instancing**: Group static meshes with `app.batcher` or supply per-instance transform buffers via `meshInstance.setInstancing(vertexBuffer)` for grass, debris, and crowds.

## Performance Budget, Trade-offs & Verification

- **Lean Boot Size**: Using `AppBase` with selective component systems keeps gzipped core engine size among the smallest of any full-featured 3D web engine—making PlayCanvas a strong fit for web portals, playable ads, and mobile-first browser games.
- **Shader-Chunk Version Drift**: Customizing `StandardMaterial.chunks` relies on internal PlayCanvas GLSL/WGSL chunk names that can shift between major engine versions. Pin your `playcanvas` version in `package.json` and review release notes before upgrading major releases.
- **Physics Is Opt-In**: PlayCanvas decouples physics from core rendering; pair it with Rapier (`@dimforge/rapier3d-compat`), Jolt WASM, or Ammo.js depending on your simulation determinism and binary size requirements.
- **Verification Checklist**:
  - Test initialization with `deviceTypes: [pc.DEVICETYPE_WEBGPU, pc.DEVICETYPE_WEBGL2]` and with WebGPU disabled to confirm identical lighting, tone mapping, and shadows across backends.
  - Verify `window` resize events call `app.resizeCanvas()` cleanly and maintain crisp `devicePixelRatio` scaling without stretching.
  - Confirm `app.destroy()` releases all `GraphicsDevice` buffers, textures, and event listeners cleanly in SPA / hot-reload environments.

## Source & Licensing

- **Repository**: [https://github.com/playcanvas/engine](https://github.com/playcanvas/engine)
- **Live Examples & Docs**: [https://playcanvas.com/](https://playcanvas.com/)
- **License**: MIT — permissive for commercial, studio, and indie games.
