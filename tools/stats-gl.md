---
title: stats-gl
tagline: Lightweight FPS, CPU frame time, JS heap, and asynchronous WebGL2/WebGPU GPU timing HUD built for Three.js and modern browser games.
kind: library
category: ui-hud
platforms:
  - threejs
  - webgpu
  - webgl
tags:
  - threejs
  - webgpu
  - webgl2
  - profiling
  - fps-counter
  - gpu-timing
  - performance-hud
  - devtools
license: MIT
repo_url: https://github.com/RenaudRohlinger/stats-gl
demo_url: https://stats-gl.vercel.app/
image_url: ""
install_cmd: npm install stats-gl
author:
  github: RenaudRohlinger
  name: Renaud Rohlinger
  url: https://github.com/RenaudRohlinger
verify_note: Reviewed RenaudRohlinger/stats-gl WebGL2 EXT_disjoint_timer_query_webgl2 and WebGPU timestamp-query integration with Three.js.
agent_prompt: |
  You are helping a game developer integrate stats-gl (https://github.com/RenaudRohlinger/stats-gl) into a Three.js WebGL2, Three.js WebGPURenderer, or React Three Fiber game.
  1. Read the repository README and MIT LICENSE first, and check the installed `three` version and renderer type (`WebGLRenderer` vs. `WebGPURenderer`) in the project.
  2. Ask the user whether they want the HUD enabled unconditionally in dev builds, toggled via a hotkey/URL query (`?stats=1`), or integrated with React Three Fiber (`useFrame`).
  3. Ask before installing `stats-gl` or modifying the main animation loop or renderer constructor options.
  4. Wire `stats.init(renderer)` cleanly: for Three.js `WebGPURenderer`, ensure `{ trackTimestamp: true }` (or the version-appropriate timestamp-query option) is enabled when `trackGPU: true` is desired, and call `renderer.resolveTimestampsAsync()` + `stats.update()` on the render loop without blocking the main thread.
  5. Cleanly remove `stats.dom` and detach listeners on unmount / scene disposal so hot-module reload does not stack duplicate HUD overlays.
  6. Verify that FPS, CPU ms, and GPU ms panels all populate live values (with graceful fallback on browsers lacking `EXT_disjoint_timer_query_webgl2` or WebGPU `timestamp-query`).
capabilities:
  - ui-hud
  - ui-text
  - lighting-post-processing
  - reflections
  - procedural-cities
  - living-cities
  - destruction-fracture
  - environmental-interaction
search_terms:
  - game UI
  - HUD rendering
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - threejs
  - webgpu
technology:
  - Three.js
  - WebGPU
  - WebGL
  - JavaScript
threejs_integration: ready
related:
  - lil-gui
  - msdfgen
  - bgfx
  - rtxpt
---

> Open-source project by **[RenaudRohlinger](https://github.com/RenaudRohlinger)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Classic `stats.js` only measures JavaScript CPU frame intervals—leaving you completely blind when a browser game is GPU-bound at 30 fps because of heavy fragment shaders, post-processing bloom, or overdraw while CPU time looks comfortably under 4 ms.

**stats-gl** is a modern, drop-in performance monitor built specifically for Three.js, WebGL2, and WebGPU workflows. Alongside FPS, CPU frame time, and JS memory, it reads real asynchronous GPU execution timings directly from `EXT_disjoint_timer_query_webgl2` (WebGL2) and WebGPU `timestamp-query` passes—instantly telling you whether your latest optimization bottleneck lives on the CPU or the GPU.

## Key Capabilities & Technical Architecture

- **True Asynchronous GPU Frame Timing**: Hooks into WebGL2's `EXT_disjoint_timer_query_webgl2` extension and Three.js `WebGPURenderer` timestamp queries (`trackGPU: true`) to report real GPU pass duration in milliseconds without calling `gl.finish()` or stalling the rendering pipeline.
- **CPU, FPS & Memory Telemetry in One Compact Strip**: Displays FPS, CPU frame time (`ms`), GPU frame time (`ms`), and optional JS heap memory (`MB`) in a crisp horizontal or vertical HUD (`horizontal: true`, `minimal: false`) with rolling averages and graph history.
- **Zero-Boilerplate Three.js & WebGPU Wiring**: `stats.init(renderer)` automatically detects `THREE.WebGLRenderer`, `THREE.WebGPURenderer`, or raw `WebGL2RenderingContext` / `GPUDevice` setups and patches query hooks cleanly.
- **Custom Metric Panels**: Add game-specific telemetry graphs (e.g., draw calls, active physics bodies, raycasts/frame, or audio voices) alongside the built-in FPS/CPU/GPU panels using the standard panel API.
- **Graceful Hardware Fallback**: When running on browsers or GPUs that restrict timer queries (such as certain Safari/Firefox privacy settings or headless drivers), `stats-gl` degrades cleanly to FPS/CPU/memory tracking without throwing runtime errors.

## Integration & Implementation Playbook

1. **Install `stats-gl`**:
   ```bash
   npm install stats-gl
   ```
2. **Wire into a Three.js `WebGLRenderer` Loop**:
   ```ts
   import * as THREE from 'three';
   import Stats from 'stats-gl';

   const renderer = new THREE.WebGLRenderer({ antialias: true });
   const stats = new Stats({
     trackGPU: true,
     trackHz: false,
     trackCPT: false,
     logsPerSecond: 4,
     graphsPerSecond: 30,
     horizontal: true,
     minimal: false,
   });

   stats.init(renderer);
   document.body.appendChild(stats.dom);

   function animate() {
     requestAnimationFrame(animate);
     renderer.render(scene, camera);
     stats.update();
   }
   ```
3. **Wire into Three.js `WebGPURenderer` (with Timestamp Queries)**:
   ```ts
   import { WebGPURenderer } from 'three/webgpu';
   import Stats from 'stats-gl';

   const renderer = new WebGPURenderer({ antialias: true });
   await renderer.init();

   const stats = new Stats({ trackGPU: true, horizontal: true });
   stats.init(renderer);
   document.body.appendChild(stats.dom);

   renderer.setAnimationLoop(async () => {
     await renderer.renderAsync(scene, camera);
     renderer.resolveTimestampsAsync();
     stats.update();
   });
   ```
4. **Gate Behind a Dev Toggle or Keyboard Shortcut**: Dynamically import `stats-gl` when `import.meta.env.DEV` or `?perf=1` is present, and bind a key (e.g., `F3` or backtick) to toggle `stats.dom.style.display` during playtests.
5. **Diagnose CPU vs. GPU Bottlenecks Immediately**: Compare the CPU and GPU panels side-by-side—high CPU + low GPU means draw-call overhead, physics, GC pauses, or JS logic; low CPU + high GPU means fill-rate, shadow resolution, shader ALU cost, or overdraw.

## Performance Budget, Trade-offs & Verification

- **Minimal HUD Overhead**: Rendering the 2D canvas sparklines at `graphsPerSecond: 30` (or `15` on mobile) keeps canvas redraw cost negligible compared to 3D scene rendering. Use `minimal: true` to display numeric readouts only when profiling micro-optimizations.
- **Disjoint & Privacy-Clamped Timers**: On some browsers/OS drivers, GPU timer queries are disabled or quantized to mitigate side-channel attacks, or report `disjoint` frames during thermal throttling / tab switches. Always treat GPU ms as a relative profiling signal on representative target devices.
- **Single Render-Call Assumption**: If your frame invokes multiple `renderer.render(...)` calls (e.g., shadow pass + main pass + post-processing composer), verify that `stats.init(renderer)` captures the composite pass or wrap `stats.begin()` / `stats.end()` around your full render block according to the README's multi-pass instructions.
- **Verification Checklist**:
  - Confirm FPS, CPU ms, and GPU ms update smoothly without console warnings in Chrome/Edge on both WebGL2 and WebGPU paths.
  - Trigger Vite HMR or route unmount and verify no duplicate `stats.dom` elements accumulate in `document.body`.
  - Temporarily double `renderer.setPixelRatio` or shadow-map size and verify the GPU ms reading climbs proportionally while CPU ms stays roughly flat.

## Source & Licensing

- **Repository**: [https://github.com/RenaudRohlinger/stats-gl](https://github.com/RenaudRohlinger/stats-gl)
- **Live Examples & Docs**: [https://stats-gl.vercel.app/](https://stats-gl.vercel.app/)
- **License**: MIT — permissive for commercial and indie games.
