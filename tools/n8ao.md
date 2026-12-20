---
title: N8AO
tagline: Fast Three.js screen-space ambient occlusion pass with golden-angle hemisphere probes, depth-mip atlas, bilateral denoise, and stationary accumulation.
kind: library
category: rendering-lighting
platforms:
  - threejs
  - webgl
tags:
  - ssao
  - ambient-occlusion
  - threejs
  - webgl
  - post-processing
  - shaders
  - rendering
  - lighting
license: CC0-1.0
repo_url: https://github.com/N8python/n8ao
demo_url: ""
image_url: https://raw.githubusercontent.com/N8python/n8ao/master/example/tutorial/example.jpeg
install_cmd: npm install n8ao
author:
  github: N8python
  name: N8python
  url: https://github.com/N8python
agent_prompt: |
  Study `N8python/n8ao` before editing files in the user's project.
  1. Read the repository README and confirm its CC0-1.0 public-domain license.
  2. Inspect the SSAO shader, Three.js pass lifecycle, and depth-mip atlas:
     - `src/EffectShader.js` (`getWorldPosLog`, `offset`, `screenDelta`, `totalWeight`)
     - `src/N8AOPass.js` (`accumulate`, `accumulationQuad`, `generateHemisphereSamples`, `autoRenderBeauty`, `beautyRenderTarget`, `writeTargetInternal`, `effectCompositerQuad`, `mode`)
     - `src/DepthMipAtlas.js` (`DEPTH_MIP_BIAS`, `atlasWidth`)
  3. Ask the user whether they want to install the `n8ao` npm package directly into their Three.js `EffectComposer` pipeline or port its hemisphere SSAO + depth-mip atlas + stationary accumulation technique to WebGPU/TSL or another renderer, confirming before installing packages or overwriting files.
  4. Preserve key rendering contracts: view-space reconstruction from `[0, 1]` depth (`2d - 1` clip Z for conventional depth, reversed-Z support), minimum-curvature normal reconstruction (`|2d1 - d2 - d0|`), golden-angle spiral probes (`2.399963k`), strict `(0, 1)` UV/depth acceptance + `>= 1` texel squared self-hit guard, explicit `old*(1 - a) + new*a` history blending with `a = 1 / (f + 1)` capped at `f < 1024 / N`, and history invalidation on camera matrix change, resize, *and* dynamic scene edits.
  5. Verify with an orthographic 100×100 fixture (`near=1, far=11, centerDepth=0.5, F=1, bias=0`): inject probe `(0.60, 0.505, 0.60)` with sampled depth `0.40` plus out-of-bounds `U=1` and assert `denominator=1`, `visibility=0.5`, and frame-1 history blend (`prior=0.75` → `0.625`); verify `N=16` runs AO/denoise/history on frames `0..63` and skips straight to composition on frame `64`.
verify_note: Reviewed N8python/n8ao EffectShader.js, N8AOPass.js, and DepthMipAtlas.js SSAO and accumulation pipeline.
capabilities:
  - lighting-post-processing
  - global-illumination
  - reflections
  - procedural-cities
  - living-cities
search_terms:
  - photorealistic lighting
  - real-time rendering
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
  - ssao
  - ambient occlusion
  - threejs
  - webgl
technology:
  - Three.js
  - WebGL
threejs_integration: adaptation
related:
  - bgfx
  - brush
  - drei
  - falcor
---

> Open-source project by **[N8python](https://github.com/N8python)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Flat ambient lighting makes even detailed 3D geometry look like floating plastic, while naive screen-space ambient occlusion either flickers noisily at low sample counts or tanks frame rates in WebGL/WebGPU browsers.

**N8AO** is a fast, public-domain (`CC0-1.0`) **screen-space ambient occlusion pass for Three.js** that hits an exceptional visual-to-cost ratio. It pairs low-discrepancy golden-angle hemisphere probing with curvature-aware depth normal reconstruction, an optional packed depth-mip atlas for cache-friendly wide radii, bilateral denoising, and progressive stationary-camera accumulation that converges to reference-grade AO whenever the viewport stops moving. It is a natural fit for **Directed Lighting** presets, **Directed Workbench** beauty previews, and production Three.js games.

## Technical Architecture & Key Source Files

N8AO orchestrates probe sampling, mip-accelerated depth reads, denoising, and progressive history blending across three core files:

- **View-space reconstruction & golden-angle hemisphere probing** ([`getWorldPosLog`](https://github.com/N8python/n8ao/blob/d86b3e5c3ebc9f00a6b6613f22b391bb0915c579/src/EffectShader.js#L69-L107), [`offset`](https://github.com/N8python/n8ao/blob/d86b3e5c3ebc9f00a6b6613f22b391bb0915c579/src/EffectShader.js#L179-L238), [`screenDelta`](https://github.com/N8python/n8ao/blob/d86b3e5c3ebc9f00a6b6613f22b391bb0915c579/src/EffectShader.js#L242-L263), [`totalWeight` in `EffectShader.js`](https://github.com/N8python/n8ao/blob/d86b3e5c3ebc9f00a6b6613f22b391bb0915c579/src/EffectShader.js#L274-L309)): Recovers view-space coordinates via inverse projection, reconstructs crisp edge-preserving normals at full resolution by selecting the depth-stencil side minimizing `|2d₁ - d₂ - d₀|` (skipping sky/background immediately), and projects `N` hemisphere probes rotated per pixel by a repeating 128×128 2-channel noise tile shifted each frame by golden/plastic constants `(1.6180339887..., 1.3247179572...)`. Probes strictly inside `(0, 1)` UV/depth count toward the denominator and register occlusion only when sampled axial depth plus bias is `<=` probe depth, depths aren't equal, and squared texel displacement from the fragment center is `>= 1`.
- **Stationary accumulation & render pass lifecycle** ([`accumulate`](https://github.com/N8python/n8ao/blob/d86b3e5c3ebc9f00a6b6613f22b391bb0915c579/src/N8AOPass.js#L94-L147), [`accumulationQuad`](https://github.com/N8python/n8ao/blob/d86b3e5c3ebc9f00a6b6613f22b391bb0915c579/src/N8AOPass.js#L226-L285), [`generateHemisphereSamples`](https://github.com/N8python/n8ao/blob/d86b3e5c3ebc9f00a6b6613f22b391bb0915c579/src/N8AOPass.js#L583-L637), [`autoRenderBeauty`](https://github.com/N8python/n8ao/blob/d86b3e5c3ebc9f00a6b6613f22b391bb0915c579/src/N8AOPass.js#L656-L710), [`beautyRenderTarget`](https://github.com/N8python/n8ao/blob/d86b3e5c3ebc9f00a6b6613f22b391bb0915c579/src/N8AOPass.js#L711-L756), [`effectCompositerQuad` in `N8AOPass.js`](https://github.com/N8python/n8ao/blob/d86b3e5c3ebc9f00a6b6613f22b391bb0915c579/src/N8AOPass.js#L816-L862)): Compares current view/projection matrices against saved copies; when stationary and `frame < 1024 / N`, runs AO + bilateral denoise and blends into persistent float history with alpha `1 / (frame + 1)`. Once `1024` total samples accrue, AO and denoise stop completely while composition keeps reusing the converged history buffer.
- **Packed depth-mip atlas** ([`DEPTH_MIP_BIAS`](https://github.com/N8python/n8ao/blob/d86b3e5c3ebc9f00a6b6613f22b391bb0915c579/src/DepthMipAtlas.js#L10-L49), [`atlasWidth` in `DepthMipAtlas.js`](https://github.com/N8python/n8ao/blob/d86b3e5c3ebc9f00a6b6613f22b391bb0915c579/src/DepthMipAtlas.js#L61-L102)): Packs downsampled depth mips (levels 1–6) into a single float atlas using interleaved parity subsampling `(2x + 1 - y%2, 2y + 1 - x%2)` and picks `clamp(floor(log2(max(pixelDisp, 1))) - 4, 0, 6)` to eliminate texture-cache thrashing on wide occlusion radii.

## Integration & Implementation Playbook

1. **Drop into Three.js or mirror the pass graph in WebGPU:** In Three.js, add `N8AOPass` to `EffectComposer` (disable `autoRenderBeauty` if you already supply synchronized beauty/depth targets, noting upstream still binds its internal beauty target unless adapted). When porting to WebGPU/custom engines, allocate matched-size depth, two ping-pong AO scratch buffers (storing `R = visibility`, `GBA = encoded normal`), and one persistent `RGBA16F` history target.
2. **Match projection & falloff conventions:** Start with `N = 16` samples (`High` uses `64`), geometric radius `5` scene units (or screen-space pixel radius converted at center depth), falloff factor `1` (effective falloff `F = 0.2 * radius * factor` in geometric mode), and `smoothstep(0, 1, F / |z_sample - z_probe|)`. Use `far*near / (far - d*(far - near))` for conventional perspective depth or `near + d*(far - near)` for orthographic depth; explicitly clamp border neighbor indices when reconstructing normals.
3. **Wire bilateral denoising cleanly:** Ping-pong two iterations of an 8-tap depth-aware filter (rejecting neighbors whose axial depth diverges beyond effective falloff `F`) while preserving the center normal.
4. **Invalidate stationary history on *scene* edits, not only camera motion:** Camera matrix comparison catches orbits and zooms, but moving meshes or opening doors while the camera is still will ghost unless you trigger a manual history reset whenever dynamic geometry moves inside the viewport.
5. **Composite in linear space:** Multiply linear beauty RGB by filtered/accumulated visibility (preserving beauty alpha) before tonemapping; fall back to full-resolution base depth if float atlas support is unavailable.

## Performance Budget, Trade-offs & Verification

- **Bandwidth & VRAM cost:** At `1920×1080` and `N = 16`, a full-screen foreground frame performs ~54M logical depth reads (1 center + 9 normal-stencil + 16 probes per pixel) plus 18 reads per pixel across two 8-tap denoise passes. Two `RGBA8` scratch targets and one `RGBA16F` history buffer take **16 bytes/pixel (~31.6 MiB at 1080p)** excluding scene targets and the depth atlas. Once stationary accumulation hits `1024 / N` frames (64 frames at `N = 16`), per-frame AO cost drops to a single fullscreen composite!
- **Common pitfalls:** Frozen shadows ghosting over moving characters when the camera is parked; frame counter stuck at zero from subtle floating-point camera matrix jitter; border halos from unclamped depth normal fetches; and incorrect history brightness if blend equations don't strictly compute `old * (1 - a) + new * a`.
- **Verification checks:**
  - *Probe & history fixture:* On a `100×100` orthographic setup (`near = 1, far = 11, centerDepth = 0.5, F = 1, bias = 0`) at fragment `(50.5, 50.5)`, inject probe `(0.60, 0.505, 0.60)` with sampled depth `0.40` (axial depths `7` vs. `5`, squared texel dist `90.5`, smoothstep `0.5`) and a second probe at `U = 1` (excluded): assert `denominator = 1`, `visibility = 0.5`, and frame-1 history blend with prior `0.75` yields `0.625`.
  - *Cutoff & invalidation checks:* Assert cleared depth returns white without probing; with `N = 16` and stationary matrices, verify AO/denoise/history execute on frames `0..63` and skip on frame `64` while composition still runs; mutate one projection matrix entry or resize and assert `frame` resets to `0`.

## Source & Licensing

- **Repository:** [N8python/n8ao](https://github.com/N8python/n8ao)
- **License:** CC0-1.0 (Public Domain Dedication) — unrestricted for any commercial, indie, or open-source engine or shader port.
