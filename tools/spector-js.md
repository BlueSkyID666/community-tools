---
title: Spector.js
tagline: WebGL1 and WebGL2 frame capture, GLSL shader live-editor, and GPU state diff debugger available as both a browser extension and embeddable library.
kind: tool
category: cli-pipeline
platforms:
  - webgl
  - threejs
tags:
  - webgl
  - webgl2
  - debugger
  - frame-capture
  - glsl
  - threejs
  - profiling
  - devtools
license: MIT
repo_url: https://github.com/BabylonJS/Spector.js
demo_url: https://spector.babylonjs.com/
image_url: https://spectordoc.babylonjs.com/pictures/title.png
install_cmd: npm install spectorjs
author:
  github: BabylonJS
  name: Babylon.js Team
  url: https://github.com/BabylonJS
verify_note: Reviewed BabylonJS/Spector.js browser extension, embeddable spectorjs npm package, WebGL2 state diffing, and live shader editing workflow.
agent_prompt: |
  You are helping a game developer integrate or debug with Spector.js (https://github.com/BabylonJS/Spector.js) in a WebGL / Three.js / Babylon.js / PixiJS browser game.
  1. Read the repository README and MIT LICENSE first. Note that Spector.js can be used as a zero-code browser extension OR embedded programmatically via `spectorjs` for headless/mobile/WebView debugging.
  2. Ask the user whether they want to debug locally via the browser extension or wire an embedded dev-only `Spector` capture helper (e.g., for mobile Safari, Electron, or automated frame captures).
  3. Ask before adding `spectorjs` to `package.json` or modifying the renderer initialization flow.
  4. Always gate programmatic `spectorjs` imports behind a dev flag (`import.meta.env.DEV` or URL query `?spector=1`) using dynamic `import('spectorjs')` so zero debugger bytes ship in production bundles.
  5. Note that Spector.js targets WebGL1/WebGL2 contexts only—if the project uses WebGPU (`WebGPURenderer`), recommend WebGPU Inspector instead.
  6. Verify by triggering a single-frame capture, inspecting draw-call count, redundant WebGL state changes, bound framebuffer textures, and active GLSL uniform values.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - lighting-post-processing
  - reflections
  - procedural-cities
  - living-cities
  - destruction-fracture
  - environmental-interaction
search_terms:
  - game engine architecture
  - profiling pipeline
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - webgl
  - webgl2
technology:
  - WebGL
  - Three.js
  - GLSL
  - JavaScript
threejs_integration: ready
related:
  - bgfx
  - comfyui-trellis2
  - luau
  - sokol
---

> Open-source project by **[BabylonJS](https://github.com/BabylonJS)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

WebGL draw-call budgets die by a thousand invisible cuts: an accidental `gl.getError()` stall, a material toggling depth-write or blending states every mesh, an uncompressed 4K shadow map bound three times per frame, or a subtle GLSL uniform typo producing a black screen.

**Spector.js** is the battle-tested WebGL1 and WebGL2 frame debugger maintained by the Babylon.js team—and fully engine-agnostic across Three.js, PixiJS, PlayCanvas, Unity WebGL, and custom engines. Available as both a one-click Chrome/Firefox extension and an embeddable `spectorjs` npm library, it captures every WebGL command in a single frame, visualizes the rendered canvas after each draw call, diffs WebGL state transitions, and lets you live-edit compiled GLSL shaders right inside the running game.

## Key Capabilities & Technical Architecture

- **Complete Frame Command Stream & Visual Scrubbing**: Records every WebGL1/WebGL2 API call in a captured frame (`bindFramebuffer`, `useProgram`, `uniformMatrix4fv`, `drawElements`, `drawArraysInstanced`) and generates intermediate render-target snapshots so you can scrub draw-by-draw to see exactly when an object appears or gets overwritten.
- **State Diffing & Redundant Call Detection**: Highlights exact WebGL state changes between consecutive draw calls (blend equations, cull modes, scissor tests, VAO/VBO bindings, active texture units) and summarizes total draw calls, vertices, primitives, and context switches.
- **Live GLSL Shader Editing**: Inspects the final preprocessed vertex and fragment GLSL source (after Three.js/engine `#include` expansion) and lets you tweak shader math in place and recompile immediately without reloading your game scene.
- **Resource & Memory Viewer**: Inspects bound 2D/cube/3D textures, renderbuffer/framebuffer attachments, uniform buffer objects (UBOs), transform feedback buffers, and WebGL extensions.
- **Embeddable Library for Mobile, WebView & CI (`spectorjs`)**: When browser extensions aren't available (iOS WebKit remote debugging, Capacitor/Electron builds, or automated capture scripts), the npm package injects the exact same capture engine and floating UI directly into the page.

## Integration & Implementation Playbook

1. **Use the Browser Extension for Desktop Debugging**: Install the Spector.js extension in Chrome or Firefox, click its toolbar icon to reload with hooks active, and hit the red record button to capture the next WebGL frame.
2. **Or Embed Programmatically Behind a Dev Flag**:
   ```bash
   npm install -D spectorjs
   ```
   ```ts
   if (import.meta.env.DEV && new URLSearchParams(location.search).has('spector')) {
     const { Spector } = await import('spectorjs');
     const spector = new Spector();
     spector.displayUI();
     // Optional: capture a specific canvas programmatically
     // spector.captureCanvas(renderer.domElement);
   }
   ```
3. **Add Meaningful Debug Markers**: In WebGL2 / Three.js, keep `material.name` and `mesh.name` descriptive and use `spector.setMarker('ShadowPass')` / `spector.clearMarker()` around render passes so captured command lists group cleanly by pass (Shadow, G-Buffer, Opaque, Transparent, Post-Processing).
4. **Hunt Draw-Call & State-Change Waste**: Open the capture's **Information** tab first:
   - Check total `drawElements` / `drawArrays` calls against your target budget (e.g., <100–200 draws for mobile WebGL).
   - Check for `getError`, `readPixels`, `finish`, or `texImage2D` firing mid-frame—each forces costly CPU/GPU pipeline flushes.
5. **Debug Shader Bugs via Preprocessed GLSL**: When a custom `ShaderMaterial` or `THREE-CustomShaderMaterial` patch renders unexpectedly, open the failing draw call's program in Spector.js to inspect the exact expanded GLSL and live-bound uniform values.

## Performance Budget, Trade-offs & Verification

- **Capture-Time Stall & Memory**: Because Spector.js intercepts every WebGL call and captures framebuffer thumbnails on draw calls, recording a frame with 1,500+ draw calls can take several seconds and consume significant RAM. Pass `captureCanvas(canvas, commandCount, quickCapture)` with `quickCapture = true` to skip intermediate thumbnails when debugging massive scenes.
- **WebGL Only**: Spector.js instruments `WebGLRenderingContext` and `WebGL2RenderingContext`. It will not intercept WebGPU frames—pair it with WebGPU Inspector for dual-backend engines.
- **Never Ship to Production**: Monkey-patching WebGL context prototypes imposes per-call overhead even when idle. Ensure `spectorjs` is dynamically imported only in dev/staging builds and excluded from production tree-shaking graphs.
- **Verification Checklist**:
  - Verify `spectorjs` is absent from the production bundle (`vite build` bundle analyzer / `dist/` grep).
  - Confirm a single frame capture shows expected render passes, zero `GL_INVALID_*` errors, and no unintended per-frame texture uploads or shader recompilations.
  - Use the state diff view to verify instanced or merged geometry actually reduced draw calls and `useProgram` switches as intended.

## Source & Licensing

- **Repository**: [https://github.com/BabylonJS/Spector.js](https://github.com/BabylonJS/Spector.js)
- **Live Examples & Docs**: [https://spector.babylonjs.com/](https://spector.babylonjs.com/)
- **License**: MIT — permissive for commercial and indie WebGL game development.
