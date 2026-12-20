---
title: WebGPU Inspector
tagline: Browser DevTools extension and frame debugger for inspecting WebGPU command buffers, WGSL shaders, GPU buffers, textures, and pass timings.
kind: tool
category: cli-pipeline
platforms:
  - webgpu
  - threejs
tags:
  - webgpu
  - debugger
  - devtools
  - frame-capture
  - wgsl
  - profiling
  - threejs
  - gpu-inspection
license: MIT
repo_url: https://github.com/brendan-duncan/webgpu_inspector
demo_url: ""
image_url: https://raw.githubusercontent.com/brendan-duncan/webgpu_inspector/main/docs/images/webgpu_inspector_screen.png
install_cmd: git clone https://github.com/brendan-duncan/webgpu_inspector.git && cd webgpu_inspector && npm install && npm run build
author:
  github: brendan-duncan
  name: Brendan Duncan
  url: https://github.com/brendan-duncan
verify_note: Reviewed brendan-duncan/webgpu_inspector DevTools extension architecture, WebGPU API interception, and buffer/texture/pass inspection workflow.
agent_prompt: |
  You are helping a game developer set up and use WebGPU Inspector (https://github.com/brendan-duncan/webgpu_inspector) to debug a WebGPU game or Three.js WebGPURenderer scene.
  1. Read the repository README and MIT LICENSE first. Note that WebGPU Inspector runs as a Chrome/Edge DevTools extension (from the Chrome Web Store or loaded unpacked from a local build) and is not a production bundle dependency.
  2. Ask the user what GPU bug or bottleneck they are investigating: blank screen / bad matrix uniforms, broken compute buffer output, wrong texture mip/format, excessive draw calls, or GPU object memory leaks.
  3. Ask before modifying the game's WebGPU initialization code, adding debug labels, or installing/building the extension locally.
  4. Help the user add descriptive `.label` strings to `GPUDevice` resources (`createBuffer`, `createTexture`, `createRenderPipeline`, `createComputePipeline`, `beginRenderPass`, `beginComputePass`) and `pushDebugGroup` / `popDebugGroup` markers so captured frames in WebGPU Inspector are immediately readable.
  5. Do not leave verbose debug readbacks or heavy inspector hooks enabled in production builds; gate optional debug labels or hooks behind `import.meta.env.DEV`.
  6. Verify by capturing a live frame in the WebGPU Inspector DevTools panel and confirming labeled passes, shader WGSL source, bind groups, and buffer contents match expected game state.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - procedural-cities
  - living-cities
  - lod-impostors
search_terms:
  - game engine architecture
  - profiling pipeline
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
  - webgpu
  - debugger
  - devtools
  - frame capture
technology:
  - WebGPU
  - Three.js
  - WGSL
  - JavaScript
threejs_integration: ready
related:
  - gltfjsx
  - imguizmo
  - offsetallocator
  - comfyui-3d-pack
---

> Open-source project by **[brendan-duncan](https://github.com/brendan-duncan)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

When a Three.js `WebGPURenderer` material, Babylon.js WebGPU scene, or custom WGSL compute shader renders pure black or explodes vertices to NaN, standard browser JavaScript DevTools cannot see inside `GPUBuffer` bytes, render-pass color/depth targets, or bound WGSL pipelines.

**WebGPU Inspector** fills the RenderDoc gap directly inside Chromium DevTools. By intercepting the browser's `navigator.gpu` API before your game initializes, it records full frame command streams, lets you step through every render and compute pass, visualizes intermediate textures and depth buffers, decodes structured GPU buffer contents, and tracks live GPU memory allocations—turning opaque WebGPU failures into concrete, inspectable evidence.

## Key Capabilities & Technical Architecture

- **Frame-by-Frame Command Stream Capture**: Records all `GPUCommandEncoder`, `GPURenderPassEncoder`, and `GPUComputePassEncoder` calls across a captured frame, displaying draw/dispatch counts, vertex/instance counts, pipeline switches, and debug groups in execution order.
- **Live GPU Buffer & Struct Inspection**: Reads back `GPUBuffer` contents for uniform, storage, vertex, and index buffers and formats raw bytes as typed scalars, vectors, matrices, or WGSL-aligned structs so you can spot padding mismatches and NaN explosions immediately.
- **Texture & Render-Target Visualization**: Previews 2D textures, depth attachments, shadow maps, G-buffer MRT outputs, cubemap faces, and individual mip levels—with channel isolation and range remapping for HDR/depth buffers.
- **WGSL Shader & Pipeline Auditing**: Displays bound vertex, fragment, and compute WGSL source code, bind group layouts, vertex buffer layouts, blend states, and depth/stencil settings for every draw or dispatch call.
- **GPU Object Lifecycle & Leak Tracking**: Tracks active `GPUBuffer`, `GPUTexture`, `GPUSampler`, `GPUBindGroup`, and pipeline object counts over time—surfacing unreleased resources during level reloads or hot-module replacement.

## Integration & Implementation Playbook

1. **Install the Extension (Chrome Web Store or Local Build)**:
   ```bash
   git clone https://github.com/brendan-duncan/webgpu_inspector.git
   cd webgpu_inspector
   npm install
   npm run build
   # Load the generated extension directory via chrome://extensions (Developer Mode -> Load unpacked)
   ```
2. **Label Every WebGPU Resource & Pass in Your Game**: WebGPU Inspector becomes dramatically faster to read when resources carry human-readable `.label` metadata:
   ```ts
   const pass = encoder.beginRenderPass({
     label: 'MainOpaquePass',
     colorAttachments: [/* ... */],
     depthStencilAttachment: {/* ... */},
   });
   pass.pushDebugGroup('TerrainChunks');
   // draw calls...
   pass.popDebugGroup();
   pass.end();
   ```
3. **Enable Inspection Before Page Load**: Open Chrome/Edge DevTools, select the **WebGPU Inspector** tab, enable inspection, and reload the game page so the inspector hooks `navigator.gpu` before your engine creates its `GPUAdapter` and `GPUDevice`.
4. **Capture & Inspect a Single Frame**: Click **Capture** while the bug or frame-rate dip is visible. Step through each `beginComputePass` and `beginRenderPass`, checking:
   - Whether the output attachment updates after a specific draw call.
   - Whether uniform/storage buffer values match your CPU camera/transform matrices.
   - Whether any unexpected pipeline re-binds or redundant full-screen passes are firing.
5. **Audit Resource Counts Across Level Transitions**: Load a level, unload it, and return to the menu while watching the **Inspect / Objects** tab—any monotonically climbing buffer or texture count flags a missing `.destroy()` call.

## Performance Budget, Trade-offs & Verification

- **Interception Overhead**: WebGPU Inspector proxies WebGPU API calls and maintains shadow metadata while active, which adds measurable CPU overhead and memory usage. Only keep the extension enabled during active debugging; disable it when recording final frame-time benchmarks.
- **Large Frame & Compute Captures**: Capturing frames with thousands of draw calls or multi-hundred-megabyte storage buffers can briefly stall the browser tab during GPU-to-CPU readback. Narrow the scene or reduce particle counts when inspecting raw storage buffer contents.
- **Initialization Order Requirement**: Because the inspector wraps `navigator.gpu`, opening DevTools *after* your engine has already created its `GPUDevice` will miss existing objects—always reload once the panel is active.
- **Verification Checklist**:
  - Verify that the WebGPU Inspector tab detects your active `GPUDevice` and displays your custom pass/buffer `.label` strings.
  - Confirm that after fixing a shader or resource bug, zero WebGPU validation errors appear in DevTools and live buffer/texture counts remain flat across repeated scene loads.
  - Disable the inspector extension before taking final FPS / `stats-gl` GPU timing baselines.

## Source & Licensing

- **Repository**: [https://github.com/brendan-duncan/webgpu_inspector](https://github.com/brendan-duncan/webgpu_inspector)
- **License**: MIT — permissive for commercial, studio, and indie game debugging workflows.
