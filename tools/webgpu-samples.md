---
title: WebGPU Samples
tagline: Official W3C WebGPU and WGSL reference collection covering compute shaders, deferred lighting, shadows, indirect draw, and post-processing.
kind: other
category: rendering-lighting
platforms:
  - webgpu
tags:
  - webgpu
  - wgsl
  - compute-shaders
  - rendering-samples
  - deferred-rendering
  - shadow-mapping
  - indirect-draw
  - reference
license: BSD-3-Clause
repo_url: https://github.com/webgpu/webgpu-samples
demo_url: https://webgpu.github.io/webgpu-samples/
image_url: ""
install_cmd: git clone https://github.com/webgpu/webgpu-samples.git && cd webgpu-samples && npm install
author:
  github: webgpu
  name: W3C WebGPU Working Group
  url: https://github.com/webgpu
verify_note: Reviewed webgpu/webgpu-samples TypeScript + WGSL implementations across compute, rendering, shadow, and performance techniques.
agent_prompt: |
  You are helping a game developer study or port reference WebGPU and WGSL techniques from webgpu/webgpu-samples (https://github.com/webgpu/webgpu-samples) into their browser game or engine.
  1. Read the repository README, BSD-3-Clause LICENSE, and the specific sample directory under `sample/<sample-name>/` (`main.ts` and `*.wgsl`) before copying or adapting any code.
  2. Remember this repository is a reference collection, not an npm runtime dependency—help the user extract clean, minimal TypeScript/WGSL patterns tailored to their engine rather than pulling the whole sample harness into their game repo.
  3. Ask the user which technique they need (e.g., compute boids/particles, shadow mapping, deferred rendering, render bundles, reverse-Z depth, skinned meshes, timestamp queries, or bitonic sort) and whether they are targeting raw WebGPU or Three.js `WebGPURenderer`.
  4. Preserve spec-compliant WebGPU practices from the samples: explicit `depth24plus` / `depth32float` formats, `navigator.gpu.getPreferredCanvasFormat()`, proper uniform buffer alignment, and graceful feature checks (`adapter.features.has(...)`) for optional extensions like `timestamp-query` or `subgroups`.
  5. Keep BSD-3-Clause attribution notices intact when porting substantial sample shaders or utilities directly.
  6. Verify the ported pass in a WebGPU-capable browser with zero console/validation warnings, checking visual output, resize handling, and GPU frame time.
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
  - webgpu
  - wgsl
  - compute shaders
  - rendering samples
technology:
  - WebGPU
  - WGSL
  - TypeScript
threejs_integration: ready
related:
  - bgfx
  - brush
  - drei
  - falcor
---

> Open-source project by **[webgpu](https://github.com/webgpu)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Because WebGPU and WGSL matured rapidly across browser releases, blog posts and older snippets routinely contain deprecated WGSL syntax, invalid bind-group layouts, or broken depth-range assumptions. **WebGPU Samples** is the canonical, continuously maintained reference repository maintained alongside the WebGPU specification itself.

For browser game developers and coding agents building custom WebGPU renderers, GPU particle systems, or compute-accelerated post-processing, it serves as the gold-standard blueprint library—offering minimal, self-contained TypeScript + WGSL implementations of real game-rendering building blocks with zero framework abstraction hiding the GPU API calls.

## Key Capabilities & Technical Architecture

- **Production Rendering Techniques**: Self-contained samples for shadow mapping (`shadowMapping`), deferred shading with G-buffer MRTs (`deferredRendering`), MSAA, reverse-Z depth buffers (`reversedZ`) for large-world precision, cubemaps, normal mapping, procedural PBR, and skeletal mesh skinning (`skinnedMesh`).
- **GPU Compute & Simulation Patterns**: Reference WGSL compute pipelines for boids flocking (`computeBoids`), GPU particle emitters (`particles`), Conway's Game of Life, image blur with workgroup shared memory (`imageBlur`), GPU bitonic sorting (`bitonicSort`), and 3D volume/voxel rendering (`volumeRenderingTexture3D`).
- **CPU Overhead & Scaling Benchmarks**: Demonstrates `GPURenderBundle` recording (`renderBundles`) for thousands of static meshes, instanced drawing (`instancedCube`), occlusion queries (`occlusionQuery`), and `timestamp-query` profiling to measure true GPU pass latency.
- **Modern WebGPU Feature Coverage**: Actively tracks newer specification additions including `subgroups`, `dualSourceBlending`, `float32-filterable`, `bgra8unorm-storage`, `importExternalTexture` for zero-copy video textures, and Web Worker `OffscreenCanvas` rendering (`worker`).
- **Clean, Isolated Sample Architecture**: Every sample lives under `sample/<name>/` with plain TypeScript, standalone `.wgsl` files, and `wgpu-matrix` math helpers, making it straightforward to diff, benchmark, and port into any game codebase.

## Integration & Implementation Playbook

1. **Clone & Run Locally as a Reference Harness**:
   ```bash
   git clone https://github.com/webgpu/webgpu-samples.git
   cd webgpu-samples
   npm install
   npm start
   ```
2. **Locate the Exact Technique Under `sample/`**: Inspect `sample/<technique>/main.ts` alongside its `.wgsl` shader files. Pay close attention to pipeline descriptors (`primitive.cullMode`, `depthStencil.depthCompare`, `vertex.buffers` strides) and bind-group layouts—these are kept in lockstep with the live W3C WebGPU spec.
3. **Adapt Optional Feature Requests Safely**: Samples like `timestamp-query` or `deferredRendering` check `adapter.features.has(...)` before passing `requiredFeatures` to `adapter.requestDevice(...)`. Always mirror this pattern in production games so unsupported GPUs fall back cleanly instead of throwing `TypeError`.
4. **Port WGSL Shaders with Explicit Coordinate Conventions**: Remember that WebGPU uses a `[0, 1]` NDC depth range (unlike WebGL's `[-1, 1]`) and top-left `(0, 0)` UV origin for textures. If porting a sample shader into a Three.js or custom camera stack, verify your projection matrix maps near/far planes to `[0, 1]` (or `[1, 0]` for reverse-Z).
5. **Benchmark Before Abstracting**: Run the target sample in Chrome/Firefox/Safari Tech Preview with WebGPU Inspector attached to inspect exact workgroup dispatch counts, render-pass attachments, and buffer layouts before generalizing the code for your game engine.

## Performance Budget, Trade-offs & Verification

- **Reference Clarity vs. Engine Batching**: Samples prioritize readability over full engine-level optimization—many allocate dedicated uniform buffers per demo object or re-encode passes without culling. In production games, combine these patterns with dynamic uniform offsets, storage-buffer instancing, and `GPURenderBundle` caching.
- **Browser & Feature Variance**: Certain cutting-edge samples (e.g., `subgroups`, `timestamp-query`, or `read-only` depth/stencil quirks) vary across Chrome, Firefox, and Safari WebGPU builds. Always feature-detect at runtime rather than assuming universal availability.
- **Not an Installable Library**: Do not add `webgpu-samples` as a runtime `dependencies` package in your game; treat it as a reference codebase and maintain BSD-3-Clause copyright attribution if copying verbatim shader/utility files.
- **Verification Checklist**:
  - Confirm `navigator.gpu` availability and graceful fallback messaging on non-WebGPU browsers.
  - Validate that ported WGSL compiles with zero browser console warnings across Dawn (Chrome/Edge), wgpu (Firefox), and WebKit (Safari).
  - Test dynamic `<canvas>` resizing (`devicePixelRatio` changes) and ensure depth/MSAA attachments are destroyed and recreated at matching dimensions.

## Source & Licensing

- **Repository**: [https://github.com/webgpu/webgpu-samples](https://github.com/webgpu/webgpu-samples)
- **Live Examples & Docs**: [https://webgpu.github.io/webgpu-samples/](https://webgpu.github.io/webgpu-samples/)
- **License**: BSD-3-Clause — permissive for commercial and indie games with copyright notice retention on copied portions.
