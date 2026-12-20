---
title: TypeGPU
tagline: TypeScript-first WebGPU toolkit with end-to-end static type inference, WGSL schema alignment, and composable TypeScript-authored shaders.
kind: library
category: shaders-vfx
platforms:
  - webgpu
  - universal
tags:
  - webgpu
  - wgsl
  - typescript
  - shaders
  - compute-shaders
  - type-safety
  - gpu-buffers
  - vfx
license: MIT
repo_url: https://github.com/software-mansion/TypeGPU
demo_url: https://docs.swmansion.com/TypeGPU/
image_url: https://repository-images.githubusercontent.com/758923102/32aa3ed6-feba-4e9f-81db-6abdf4b933a2
install_cmd: npm install typegpu
author:
  github: software-mansion
  name: Software Mansion
  url: https://github.com/software-mansion
verify_note: Reviewed software-mansion/TypeGPU core API, typed WGSL data schemas, unplugin-typegpu transpiler, and WebGPU interop patterns.
agent_prompt: |
  You are helping a game developer integrate TypeGPU (https://github.com/software-mansion/TypeGPU) into a WebGPU or TypeScript browser game project.
  1. Read the repository README, docs (https://docs.swmansion.com/TypeGPU/), and MIT LICENSE first. Check whether the project uses Vite, Rollup, Webpack, Bun, or esbuild and verify TypeScript version compatibility.
  2. Ask the user how they plan to use TypeGPU: typed GPU buffer/bind-group schemas with raw WGSL, full TypeScript-authored shaders (`'use gpu'` with `unplugin-typegpu`), or gradual interop alongside an existing `GPUDevice` / WebGPU renderer.
  3. Ask before installing `typegpu` / `unplugin-typegpu` or modifying bundler config (`vite.config.*`, `tsconfig.json`).
  4. Define shared CPU/GPU structs using `typegpu/data` (`d.struct`, `d.vec3f`, `d.arrayOf`) so uniform and storage buffer byte layouts match WGSL `std140`/`std430` alignment rules automatically without manual padding math.
  5. Keep GPU allocations (`root.createBuffer`, pipelines, bind groups) out of per-frame loops; write uniform updates via `buffer.write(...)` and release resources cleanly on scene teardown.
  6. Verify by inspecting generated WGSL via `tgpu.resolve(...)`, confirming zero WebGPU validation errors in browser DevTools, and benchmarking compute/render pass execution time.
capabilities:
  - shader-vfx
  - lighting-post-processing
  - procedural-cities
  - living-cities
search_terms:
  - real-time shaders
  - visual effects
  - procedural cities
  - urban environments
  - webgpu
  - wgsl
  - typescript
  - shaders
  - compute shaders
  - type safety
technology:
  - WebGPU
  - WGSL
  - TypeScript
  - JavaScript
threejs_integration: ready
related:
  - slang
  - slime-sim-webgpu
  - three-quarks
  - unityurptoonlitshaderexample
---

> Open-source project by **[software-mansion](https://github.com/software-mansion)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Building custom WebGPU rendering passes, GPU particle simulations, or compute-driven gameplay systems in plain JavaScript/TypeScript typically hits the same wall: duplicating every struct layout across TypeScript `Float32Array` packing code and string-concatenated WGSL shaders, debugging silent 16-byte uniform alignment mismatches, and wiring fragile bind-group index numbers by hand.

**TypeGPU** bridges the CPU/GPU boundary with full TypeScript type safety while remaining strictly modular and opt-in. You can adopt just its typed data schemas and buffer management to eliminate byte-offset bugs on an existing `GPUDevice`, or add its build plugin (`unplugin-typegpu`) to author composable WGSL vertex, fragment, and compute shaders directly in TypeScript with IDE autocomplete, refactoring, and static validation before a single frame ever reaches the driver.

## Key Capabilities & Technical Architecture

- **WGSL-Exact Data Schemas (`typegpu/data`)**: Declare scalars, vectors, matrices, structs, and fixed/runtime-sized arrays (`d.struct`, `d.vec4f`, `d.mat4x4f`, `d.arrayOf`). TypeGPU computes exact WGSL uniform and storage alignment, stride, and padding automatically, serializing typed JS objects directly into `ArrayBuffer` views without hand-rolled offset math.
- **TypeScript-Authored Shaders (`'use gpu'`)**: Mark functions with `'use gpu'` and wrap them in `tgpu.fn`, `tgpu.vertexFn`, `tgpu.fragmentFn`, or `tgpu.computeFn`. Via `unplugin-typegpu`, TypeScript ASTs compile to clean, human-readable WGSL while preserving type checking across helper functions, math stdlib (`typegpu/std`), and external resource accesses.
- **Composable Slots & Modular Shader Wiring**: Use `tgpu.slot` and `tgpu.derived` to inject material behavior, lighting models, or noise functions into reusable shader graphs without fragile `#ifdef` macro spaghetti or string replacement hacks.
- **Typed Buffers, Textures & Bind Group Layouts**: Create typed GPU resources (`root.createBuffer(Schema).$usage('uniform', 'storage')`) and declarative bind group layouts (`tgpu.bindGroupLayout`). TypeScript catches binding type mismatches, read/write access violations, and missing entries at compile time.
- **Zero Lock-In Raw WebGPU Interop**: Initialize via `tgpu.init()` or wrap an existing `GPUDevice` with `tgpu.initFromDevice({ device })` so TypeGPU compute passes or shaders drop straight into custom WebGPU engines or Three.js/Babylon/PlayCanvas WebGPU pipelines.

## Integration & Implementation Playbook

1. **Install Core & Optional Shader Transpiler**:
   ```bash
   npm install typegpu
   # Optional: required if writing shaders in TypeScript with 'use gpu'
   npm install -D unplugin-typegpu
   ```
2. **Share a Single Struct Definition Across CPU and GPU**:
   ```ts
   import tgpu from 'typegpu';
   import * as d from 'typegpu/data';
   import * as std from 'typegpu/std';

   const Particle = d.struct({
     position: d.vec3f,
     velocity: d.vec3f,
     life: d.f32,
   });

   const SimParams = d.struct({
     dt: d.f32,
     gravity: d.vec3f,
   });

   const root = await tgpu.init();
   const paramsBuffer = root
     .createBuffer(SimParams, { dt: 0.016, gravity: d.vec3f(0, -9.81, 0) })
     .$usage('uniform');
   ```
3. **Wire `unplugin-typegpu` in Vite (for `'use gpu'` Shaders)**: Add `typegpuPlugin()` to `vite.config.ts` so TypeScript shader bodies emit AST metadata at build time. Use `tgpu.resolve({ externals: { ... } })` whenever you want to inspect or feed generated WGSL into a raw `GPUDevice.createShaderModule()` call.
4. **Integrate with an Existing Engine's `GPUDevice`**: Instead of creating a second device, pass your renderer's active `GPUDevice` to `tgpu.initFromDevice({ device })` so storage buffers and textures can be shared directly between TypeGPU compute dispatches and your scene's render passes without CPU readbacks.
5. **Update Per-Frame Uniforms Without Allocation**: Reuse a single uniform object or write directly through `paramsBuffer.writePartial({ dt })` inside your game loop, and call `root.destroy()` (or `.destroy()` on individual buffers) when unloading levels.

## Performance Budget, Trade-offs & Verification

- **Runtime Overhead**: TypeGPU resolves WGSL and validates layouts during setup/pipeline creation, not inside GPU execution. Once pipelines are compiled, GPU runtime performance is identical to hand-written WGSL.
- **CPU Packing Cost**: Writing huge arrays via high-level JS object serialization every frame can add CPU overhead. For large dynamic buffers (10k+ particles or instance matrices), keep simulation state GPU-resident in storage buffers or upload raw `Float32Array` chunks directly via `device.queue.writeBuffer(root.unwrap(buffer), ...)`.
- **Build Plugin Dependency**: Pure schema/buffer usage works with zero bundler plugins, whereas `'use gpu'` TypeScript-to-WGSL compilation requires `unplugin-typegpu` (or Babel plugin) configured in your bundler pipeline.
- **Verification Checklist**:
  - Log `tgpu.resolve(...)` output during development to verify emitted WGSL struct alignments, workgroup sizes (`@workgroup_size`), and storage access modes (`read`, `read_write`).
  - Run with Chrome/Edge DevTools and WebGPU Inspector to verify zero WebGPU validation errors and inspect exact uniform/storage buffer values on the GPU.
  - Confirm `buffer.destroy()` is invoked on hot-reload and scene transitions to prevent VRAM leaks.

## Source & Licensing

- **Repository**: [https://github.com/software-mansion/TypeGPU](https://github.com/software-mansion/TypeGPU)
- **Live Examples & Docs**: [https://docs.swmansion.com/TypeGPU/](https://docs.swmansion.com/TypeGPU/)
- **License**: MIT — permissive for commercial, studio, and indie game development.
