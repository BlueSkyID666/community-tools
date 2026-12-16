---
title: postprocessing
tagline: High-performance Three.js post-processing pipeline that automatically merges fullscreen shader effects into minimal render passes for WebGL games.
kind: library
category: shaders-vfx
platforms:
  - threejs
  - webgl
tags:
  - threejs
  - postprocessing
  - bloom
  - tone-mapping
  - shaders
  - webgl
  - vfx
  - graphics
license: Zlib
repo_url: https://github.com/pmndrs/postprocessing
demo_url: ""
image_url: ""
install_cmd: npm install postprocessing
author:
  github: pmndrs
  name: Poimandres (vanruesc / pmndrs)
  url: https://github.com/pmndrs
verify_note: Reviewed pmndrs/postprocessing EffectComposer, EffectPass shader merging, HalfFloatType HDR buffers, and ToneMappingEffect guidance.
agent_prompt: |
  You are helping a game developer integrate pmndrs/postprocessing (https://github.com/pmndrs/postprocessing) into a Three.js WebGL project.
  1. Read the repository README and Zlib LICENSE first, and check the project's `three` version and whether React Three Fiber (`@react-three/postprocessing`) or vanilla Three.js is used.
  2. Note that `pmndrs/postprocessing` targets Three.js `WebGLRenderer`; if the project uses `THREE.WebGPURenderer`, advise using Three.js native TSL `PostProcessing` nodes instead.
  3. Ask before installing packages or modifying the existing render loop and `WebGLRenderer` constructor options.
  4. Configure `WebGLRenderer` cleanly (`powerPreference: "high-performance"`, `antialias: false`, `stencil: false`, `depth: false`, `toneMapping: THREE.NoToneMapping`), initialize `EffectComposer` with `frameBufferType: THREE.HalfFloatType` for HDR workflows, and bundle compatible effects (e.g., `BloomEffect`, `SMAAEffect` or MSAA, `ToneMappingEffect`, `VignetteEffect`) into minimal `EffectPass` instances.
  5. Wire window resize handlers (`composer.setSize(width, height)`) and explicit disposal (`composer.dispose()`) on unmount or scene teardown.
  6. Verify by checking emissive bloom threshold response (no dark-scene 8-bit banding), uniform tone mapping across clear color + scene geometry, and frame-time delta against the un-composed render loop.
capabilities:
  - lighting-post-processing
  - bloom-tonemapping
  - ambient-occlusion
  - anti-aliasing
search_terms:
  - cinematic post-processing
  - Three.js bloom SSAO
  - color grading LUT
  - tone mapping DOF
technology:
  - Three.js
  - WebGL
  - TypeScript
threejs_integration: adaptation
feature_compat:
  threejs-webgl: native
  webgpu: unsupported
related:
  - directed-lighting
  - threejs-skills
  - three-gpu-pathtracer
---

> Open-source project by **[pmndrs](https://github.com/pmndrs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Raw Three.js WebGL scenes often look flat until polished with mipmap bloom, cinematic tone mapping, ambient occlusion, depth of field, outlines, or subtle chromatic aberration and vignette. However, Three.js's built-in `examples/jsm/postprocessing` runs each shader in a separate fullscreen pass—burning mobile fill-rate and memory bandwidth with redundant render-target ping-pongs.

**`pmndrs/postprocessing`** solves this with a compiler-style **`EffectPass`** that automatically merges multiple image effects into a single optimized uber-shader pass. Built for high-framerate Three.js WebGL games (and powering `@react-three/postprocessing` in React Three Fiber), it delivers HDR-correct mipmap bloom, WebGL2 multisampled framebuffers, SMAA, SSAO/N8AO compatibility, and clean custom `Effect` authoring at a fraction of the GPU bandwidth cost.

## Key Capabilities & Technical Architecture

- **Automatic Shader Merging (`EffectPass`)**: Combines multiple independent `Effect` instances (e.g., bloom composite + vignette + chromatic aberration + tone mapping) into one fragment shader, eliminating intermediate full-screen texture reads/writes and dramatically cutting bandwidth on integrated and mobile GPUs.
- **HDR Pipeline & Correct Tone Mapping**: Supports `THREE.HalfFloatType` render targets so linear HDR values above `1.0` survive into `BloomEffect` without 8-bit dark-band artifacts, followed by a dedicated `ToneMappingEffect` (ACES Filmic, AgX, Neutral, Reinhard) at the end of the stack—tone-mapping clear colors and scene pixels uniformly.
- **Rich Built-In Effect Catalog**: Includes `BloomEffect` (with luminance threshold + mipmap blur), `ToneMappingEffect`, `SMAAEffect`, `DepthOfFieldEffect`, `OutlineEffect`, `GodRaysEffect`, `SSAOEffect`, `ChromaticAberrationEffect`, `VignetteEffect`, `NoiseEffect`, `HueSaturationEffect`, `BrightnessContrastEffect`, and `SelectiveBloomEffect`.
- **WebGL2 MSAA & Custom `Effect` API**: Supports hardware multisampling directly on `EffectComposer` (`multisampling: 4`) without needing a separate antialiasing pass, and provides a clean `Effect` base class with custom GLSL `mainImage`, uniforms, blend modes, and `EffectAttribute` flags (`DEPTH`, `CONVOLUTION`).

## Integration & Implementation Playbook

1. **Configure `WebGLRenderer` for Post-Processing**:
   ```js
   import * as THREE from 'three';
   import {
     BloomEffect,
     EffectComposer,
     EffectPass,
     RenderPass,
     ToneMappingEffect,
     ToneMappingMode,
   } from 'postprocessing';

   const renderer = new THREE.WebGLRenderer({
     powerPreference: 'high-performance',
     antialias: false,
     stencil: false,
     depth: false,
   });
   renderer.toneMapping = THREE.NoToneMapping;

   const composer = new EffectComposer(renderer, {
     frameBufferType: THREE.HalfFloatType,
     multisampling: 4,
   });
   composer.addPass(new RenderPass(scene, camera));
   composer.addPass(
     new EffectPass(
       camera,
       new BloomEffect({ mipmapBlur: true, luminanceThreshold: 1.0, intensity: 0.6 }),
       new ToneMappingEffect({ mode: ToneMappingMode.ACES_FILMIC })
     )
   );
   ```
2. **Drive Emissive Bloom Properly**: Because `HalfFloatType` preserves HDR values `> 1.0`, set `luminanceThreshold: 1.0` on `BloomEffect` and push glowing materials above `1.0` (`emissiveIntensity: 2.0`, `toneMapped: false` on unlit VFX sprites/lasers). Only truly bright emissives will bloom, keeping UI and white walls crisp.
3. **Pack Compatible Effects Together**: Place non-convolution effects into a single `EffectPass` (with `ToneMappingEffect` last) so the library merges them into one fullscreen draw. Only split into a second `EffectPass` when two effects both declare `EffectAttribute.CONVOLUTION` (e.g., DoF + SMAA).
4. **Know the WebGPU Boundary**: `pmndrs/postprocessing` is built for `THREE.WebGLRenderer`. If your game targets `THREE.WebGPURenderer`, use Three.js's built-in TSL `THREE.PostProcessing` node graph instead.

## Performance Budget, Trade-offs & Verification

- **Fill-Rate & DPR Discipline**: Cap `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))` (or `1.5` on mobile) and set `multisampling: 0` + `SMAAEffect` (or lower MSAA) on mobile devices where 4× MSAA on `HalfFloatType` buffers stalls tile-based GPUs.
- **Double Tone-Mapping Pitfall**: Leaving `renderer.toneMapping = THREE.ACESFilmicToneMapping` enabled alongside `ToneMappingEffect` clamps HDR before bloom and double-compresses contrast. Always keep `renderer.toneMapping = THREE.NoToneMapping` when `EffectComposer` owns tone mapping.
- **Color Banding on Dark Games**: Default `UnsignedByteType` framebuffers clamp linear values to `[0, 1]` and introduce visible banding in dark corridors—always enable `frameBufferType: THREE.HalfFloatType` on desktop/capable WebGL2 hardware.
- **Verification Checklist**:
  - Test a scene with a dark gradient background, a diffuse white mesh (`1.0`), and an HDR emissive mesh (`emissiveIntensity: 3.0`): verify only the emissive blooms and no dark banding appears.
  - Resize the browser window dynamically and confirm `composer.setSize(w, h)` keeps aspect ratio and depth-based effects (SSAO/DoF) crisp without stretching.
  - Profile GPU frame time in Spector.js or Chrome DevTools to confirm your merged `EffectPass` executes in a single fullscreen draw call.

## Source & Licensing

- **Repository**: [https://github.com/pmndrs/postprocessing](https://github.com/pmndrs/postprocessing)
- **License**: Zlib — permissive for commercial and indie games with minimal attribution requirements.
