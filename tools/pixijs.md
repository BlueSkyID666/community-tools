---
title: PixiJS
tagline: Ultra-fast 2D GPU rendering engine for WebGPU and WebGL2 with automatic sprite batching, RenderGroups, vector graphics, and crisp game HUDs.
kind: library
category: vector-2d
platforms:
  - webgpu
  - webgl
tags:
  - pixijs
  - 2d-renderer
  - webgpu
  - webgl2
  - sprites
  - vector-graphics
  - hud
  - batching
license: MIT
repo_url: https://github.com/pixijs/pixijs
demo_url: https://pixijs.com/
image_url: https://repository-images.githubusercontent.com/7741856/20ddf680-86b9-11e9-90e3-aa6dd61c184a
install_cmd: npm install pixi.js
author:
  github: pixijs
  name: PixiJS Team
  url: https://github.com/pixijs
verify_note: Reviewed pixijs/pixijs v8+ async Application API, WebGPU/WebGL2 unified renderer, RenderGroup caching, GraphicsContext, and ParticleContainer.
agent_prompt: |
  You are helping a game developer integrate PixiJS (https://github.com/pixijs/pixijs) into a 2D browser game, tactical map renderer, or 2D HUD overlay layered over a 3D scene.
  1. Read the repository README, v8 migration/API docs (https://pixijs.com/), and MIT LICENSE first, and confirm the installed `pixi.js` major version (`v8+` uses `await app.init(...)` and `app.canvas`, not the deprecated `new Application(...)` constructor options or `app.view`).
  2. Ask the user whether PixiJS is the primary 2D game renderer (tilemaps, bullet-hell sprites, vector UI) or a transparent overlay HUD composited over a Three.js / WebGPU canvas.
  3. Ask before installing `pixi.js` or modifying canvas layering/CSS pointer-event rules.
  4. Maximize GPU batching: pack sprites into texture atlases (`Assets.load('atlas.json')`), enable `isRenderGroup: true` on large static or pan/zoom world/HUD subtrees, use `BitmapText` for frequently updated numbers/damage popups, and use `ParticleContainer` for high-count VFX bursts.
  5. Keep `GraphicsContext` shared across repeated vector shapes rather than re-tessellating `Graphics` every frame, and explicitly call `destroy({ children: true })` on unloaded screens.
  6. Verify by inspecting draw calls (Spector.js or WebGPU Inspector), confirming crisp HiDPI scaling (`resolution: window.devicePixelRatio`, `autoDensity: true`), and checking clean texture unloading.
capabilities:
  - vector-2d
  - 2d-graphics
  - procedural-cities
  - living-cities
search_terms:
  - 2D vector graphics
  - SVG CAD
  - procedural cities
  - urban environments
  - pixijs
  - 2d renderer
  - webgpu
  - webgl2
  - sprites
  - vector graphics
technology:
  - WebGPU
  - WebGL
threejs_integration: ready
related:
  - clipen
  - acl
  - babylon-js
  - behaviortree-cpp
---

> Open-source project by **[pixijs](https://github.com/pixijs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

HTML5 Canvas 2D collapses under thousands of moving sprites, dynamic lighting filters, or complex vector UIs, while DOM-based HUDs trigger costly layout reflows during fast combat or bullet-hell action. **PixiJS** (v8+) solves this with a unified, GPU-accelerated **WebGPU and WebGL2** 2D rendering engine purpose-built for extreme sprite throughput, retained vector graphics, and silky 60–120 fps browser games.

Whether you are shipping a dedicated 2D roguelike, card battler, strategy map, or compositing a high-FPS diegetic HUD, minimap, and floating damage-number layer cleanly over a Three.js 3D viewport, PixiJS gives you automatic multi-texture batching, GPU transform groups, and full custom shader/filter pipelines with minimal bundle footprint.

## Key Capabilities & Technical Architecture

- **Unified WebGPU & WebGL2 Renderer (v8+)**: Automatically initializes a WebGPU backend when supported and falls back cleanly to WebGL2 (`preference: 'webgpu' | 'webgl'`) with identical scene-graph APIs (`Container`, `Sprite`, `Graphics`, `Mesh`, `Text`, `BitmapText`).
- **Automatic Multi-Texture Batching & `RenderGroup` Acceleration**: Batches heterogeneous sprites across multiple texture units into single draw calls. Marking containers with `isRenderGroup: true` caches GPU geometry and updates camera panning, zooming, or HUD sliding via a single uniform matrix upload rather than re-transforming every child on the CPU.
- **Shared `GraphicsContext` Vector Tessellation & SVG Support**: Build complex vector UI panels, health bars, radial cooldowns, and Bezier paths once in a `GraphicsContext` and instance it across dozens of `Graphics` nodes without duplicating triangulation work.
- **High-Throughput `ParticleContainer` & Text Pipeline**: Render 100,000+ lightweight 2D particles with stripped transform overhead via `ParticleContainer`, and pair `BitmapText` (pre-baked MSDF/atlas glyphs) for zero-reupload dynamic scoreboards and floating combat text alongside `Text` / `HTMLText` for rich localized typography.
- **Async `Assets` Manager & Custom WGSL/GLSL Shaders**: Built-in caching loader with spritesheet JSON parsing, KTX2/WebP/AVIF texture selection, and custom `Filter` / `Mesh` shader pipelines supporting both WGSL (WebGPU) and GLSL (WebGL2).

## Integration & Implementation Playbook

1. **Install PixiJS v8+**:
   ```bash
   npm install pixi.js
   ```
2. **Initialize Async WebGPU/WebGL2 Application**:
   ```ts
   import { Application, Assets, Container, Sprite } from 'pixi.js';

   const app = new Application();
   await app.init({
     preference: 'webgpu',
     resizeTo: window,
     antialias: true,
     resolution: Math.min(window.devicePixelRatio || 1, 2),
     autoDensity: true,
     backgroundAlpha: 0, // Transparent when layering over a 3D canvas
   });
   document.body.appendChild(app.canvas);

   const texture = await Assets.load('/sprites/hero.webp');
   const world = new Container({ isRenderGroup: true });
   const hero = new Sprite(texture);
   world.addChild(hero);
   app.stage.addChild(world);

   app.ticker.add((ticker) => {
     hero.x += 120 * (ticker.deltaMS / 1000);
   });
   ```
3. **Pack Assets into Texture Atlases**: Combine UI icons, tiles, and character animation frames into power-of-two spritesheet atlases (e.g., TexturePacker or free-tex-packer JSON) so Pixi's multi-texture batcher merges entire layers into 1–3 draw calls.
4. **Use `BitmapText` for Dynamic Numbers**: Never mutate standard `Text` every frame for timers, FPS counters, or damage numbers—standard `Text` rasterizes a 2D canvas and re-uploads a GPU texture on every string change. Use `BitmapText` with a pre-installed bitmap font instead.
5. **Layer Cleanly Over a 3D Engine (Optional HUD Mode)**: Mount `app.canvas` with `position: fixed; inset: 0; pointer-events: none;` (enabling `pointer-events: auto` only where needed, or forwarding pointer events cleanly) and `backgroundAlpha: 0` to keep 3D world rendering and complex 2D vector HUD rendering cleanly decoupled.

## Performance Budget, Trade-offs & Verification

- **Batch Breakers to Watch**: Interleaving `Graphics`, `Filter`, `Mask`, different `blendMode` values, or unbatched custom `Mesh` shaders between sprites breaks batching and inflates draw calls. Group HUD layers and blend modes (e.g., all additive VFX sprites together in one `Container`) to preserve single-digit draw counts.
- **Filter Render-Target Cost**: Every active `Filter` (blur, glow, color matrix) allocates and clears temporary offscreen render targets. Set explicit `filterArea` bounds so filters only process the visible region instead of the full viewport.
- **Dual-Shader Authoring**: If you author custom `Filter` or `Mesh` shaders while supporting both WebGPU and WebGL2 backends, provide both `gpuProgram` (WGSL) and `glProgram` (GLSL) definitions—or lock `preference: 'webgl'` if you only maintain GLSL shaders.
- **Verification Checklist**:
  - Cap `resolution` at `Math.min(window.devicePixelRatio, 2)` on mobile devices to avoid 9× pixel fill-rate blowups on 3× DPR phones.
  - Capture a frame in WebGPU Inspector or Spector.js to confirm sprite layers batch into minimal draw calls and zero per-frame `texImage2D` / `writeTexture` uploads occur from dynamic text.
  - Verify `app.destroy(true, { children: true, texture: true })` (or targeted `Assets.unload(...)`) frees VRAM cleanly between game scenes.

## Source & Licensing

- **Repository**: [https://github.com/pixijs/pixijs](https://github.com/pixijs/pixijs)
- **Live Examples & Docs**: [https://pixijs.com/](https://pixijs.com/)
- **License**: MIT — permissive for commercial, studio, and indie games.
