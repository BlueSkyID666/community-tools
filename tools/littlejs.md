---
title: LittleJS
tagline: Zero-dependency HTML5 2D/2.5D game engine with a WebGL2 sprite batcher, built-in physics, particles, tile layers, ZzFX audio, and tiny builds.
kind: library
category: gameplay-physics
platforms:
  - webgl
  - universal
tags:
  - game-engine
  - 2d-engine
  - webgl
  - html5-games
  - sprites
  - particles
  - zero-dependency
  - javascript
license: MIT
repo_url: https://github.com/KilledByAPixel/LittleJS
demo_url: https://killedbyapixel.github.io/LittleJS/
image_url: https://raw.githubusercontent.com/KilledByAPixel/LittleJS/main/examples/screenshot.jpg
install_cmd: npm install littlejsengine
author:
  github: KilledByAPixel
  name: Frank Force (KilledByAPixel)
  url: https://github.com/KilledByAPixel
verify_note: Reviewed KilledByAPixel/LittleJS WebGL2/Canvas2D hybrid batcher, EngineObject lifecycle, tile collision, particle emitter, input/gamepad, and ZzFX integration.
agent_prompt: |
  You are helping a game developer build a fast, lightweight 2D or 2.5D HTML5 browser game with LittleJS (https://github.com/KilledByAPixel/LittleJS).
  1. Read the repository README, starter examples, and MIT LICENSE first, and check whether the project uses `littlejsengine` via npm/Vite/TypeScript or standalone ES module builds.
  2. Ask the user about their game scope and rendering style: crisp pixel-art platformer/top-down shooter, high-sprite-count bullet hell / survivors game (leveraging LittleJS's WebGL2 batcher), optional Box2D rigid-body plugin vs. built-in lightweight AABB/tile physics, and target resolution / touch gamepad support.
  3. Ask before installing `littlejsengine` or modifying project scaffolding and bundler configs.
  4. Structure the game cleanly around `engineInit(gameInit, gameUpdate, gameUpdatePost, gameRender, gameRenderPost, imageSources)`, subclass `EngineObject` for actors/projectiles, keep gameplay logic inside the fixed 60 Hz `gameUpdate` loop, and keep visual overlays/HUD in `gameRenderPost` / `overlayContext`.
  5. Pack sprites onto a single power-of-two sprite sheet (`TileInfo`) so the WebGL2 batcher draws 10,000+ sprites and particles in minimal draw calls without texture switches, and use built-in `Sound` (ZzFX) + `ParticleEmitter` + `TileCollisionLayer` rather than pulling redundant third-party libraries.
  6. Verify by testing fixed-timestep determinism at both 60 Hz and 144 Hz monitors, checking sprite batching frame times under peak particle/enemy counts, and confirming keyboard, mouse, and gamepad/touch inputs respond cleanly on desktop and mobile.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - foliage-vegetation
  - wind-simulation
  - procedural-cities
  - living-cities
  - spatial-audio
  - procedural-audio
search_terms:
  - game physics
  - gameplay systems
  - realistic vegetation
  - procedural foliage
  - procedural cities
  - urban environments
  - spatial audio
  - procedural SFX
  - game engine
  - 2d engine
technology:
  - WebGL
  - JavaScript
threejs_integration: ready
related:
  - behaviortree-cpp
  - limboai
  - gloot
  - mirror
---

> Open-source project by **[KilledByAPixel](https://github.com/KilledByAPixel)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Many 2D web game engines pull in megabytes of transitive dependencies, sprawling plugin trees, and complex bundler setups before you can even draw a moving sprite—hurting page load times, game-jam velocity, and embeddable web game performance.

**LittleJS** (created by Frank Force, author of ZzFX) is a **zero-dependency, batteries-included HTML5 game engine** engineered for blistering speed and tiny production builds. Combining a custom **WebGL2 sprite/particle batcher** (rendering 10,000+ rotated, tinted sprites at 60 fps) with a clean Canvas2D overlay for sharp HUD/text, built-in fixed-timestep simulation, tilemap collision, procedural particle emitters, keyboard/mouse/gamepad/touch input, medals/achievements, and integrated ZzFX procedural audio, LittleJS lets indie teams and coding agents go from blank repo to juicy, shippable browser games in minutes.

## Key Capabilities & Technical Architecture

- **Hybrid WebGL2 Batcher + Canvas2D Overlay**: Draws tens of thousands of textured, scaled, rotated, and color-tinted sprites and particles through a dedicated WebGL2 vertex buffer batcher (with automatic Canvas2D fallback), layered cleanly beneath a high-DPI Canvas2D overlay for crisp fonts, debug geometry, and HUD widgets.
- **Deterministic Fixed-Timestep Loop & `EngineObject` Hierarchy**: Runs gameplay updates at a rock-solid fixed 60 Hz (`gameUpdate` / `gameUpdatePost`) decoupled from display refresh rate (60/120/144 Hz), with lightweight `EngineObject` actors supporting velocity, gravity, damping, parent-child transforms, timers, and automatic cleanup.
- **Built-In Tile Collision, Raycasting & Optional Box2D**: Includes fast grid-based `TileCollisionLayer` collision resolution and raycasts for platformers and top-down action games—plus an official optional Box2D WASM plugin when you need complex polygonal rigid bodies, joints, and stacking physics.
- **Integrated Particles, Procedural Audio & Post-Processing**: Ships a tunable `ParticleEmitter` system, built-in ZzFX procedural sound synthesizer (`new Sound([...])`), WebGL post-processing shader hooks (CRT/bloom/vignette), and `TileLayer` pre-rendered static backgrounds.
- **Complete Input & Shipping Polish**: Unified keyboard, mouse (world-space coordinate conversion), multi-controller Gamepad API, optional virtual touch gamepad for mobile, pause/screenshot tools, and a Newgrounds/medal system—all with TypeScript definitions and zero external npm dependencies.

## Integration & Implementation Playbook

1. **Install LittleJS**:
   Run `npm install littlejsengine` in a Vite + TypeScript/JavaScript project (or import the standalone ES module directly for no-build prototypes).
2. **Bootstrap the Engine Loop & Actors**:
   ```ts
   import * as LJS from 'littlejsengine';

   const { vec2, rgb, EngineObject, ParticleEmitter, Sound, tile } = LJS;

   const jumpSfx = new Sound([0.8, 0.05, 310, 0.01, 0.07, 0.12, 1, 1.3, 10]);

   class Player extends EngineObject {
     constructor(pos: LJS.Vector2) {
       super(pos, vec2(1, 1), tile(0, 16));
       this.setCollision(true, true);
     }

     update() {
       const move = LJS.keyDirection();
       this.velocity.x = LJS.clamp(this.velocity.x + move.x * 0.06, -0.35, 0.35);
       if (LJS.keyWasPressed('Space') && this.groundObject) {
         this.velocity.y = 0.42;
         jumpSfx.play(this.pos);
       }
       super.update();
     }
   }

   function gameInit() {
     LJS.setCameraScale(48);
     LJS.setGravity(-0.025);
     new Player(vec2(0, 2));
   }

   function gameUpdate() {}
   function gameUpdatePost() {}
   function gameRender() {
     LJS.drawRect(vec2(0, -1), vec2(20, 1), rgb(0.25, 0.3, 0.35));
   }
   function gameRenderPost() {
     LJS.drawTextScreen('LittleJS Prototype', vec2(LJS.mainCanvasSize.x / 2, 36), 28);
   }

   LJS.engineInit(
     gameInit,
     gameUpdate,
     gameUpdatePost,
     gameRender,
     gameRenderPost,
     ['/sprites/tiles.png'],
   );
   ```
3. **Pack Sprites into One Atlas for Maximum Batching**:
   Keep characters, tiles, bullets, and particles on a single sprite sheet referenced via `tile(index, tileSize, textureIndex)`. Avoid switching `textureIndex` repeatedly in tight loops so the WebGL2 batcher flushes entire layers in one draw call.
4. **Add Crisp Post-Processing & Debug Mode**:
   Press `Esc` (or toggle `debugOverlay` in dev builds) to inspect collision boxes, active object counts, and FPS live without writing custom debug renderers.

## Performance Budget, Trade-offs & Verification

- **Ultra-Tiny Footprint**: The full engine core is tiny (~20–30 KB gzipped, and under 10 KB in stripped JS13K builds) with zero runtime dependencies—meaning instant cold loads even on mobile 3G/4G connections and effortless bundling into standalone HTML files.
- **2D / 2.5D Focus vs. Full PBR 3D**: While LittleJS includes fast WebGL2 sprite rendering and lightweight 3D/pseudo-3D demos, it is purpose-built for 2D/2.5D action, arcade, roguelite, and platformer games. For full PBR materials, skeletal glTF meshes, and WebGPU compute scenes, pair Three.js with dedicated gameplay modules instead.
- **Global Module State**: LittleJS favors ergonomic module-level globals (`cameraPos`, `engineObjects`, `setGravity`) for rapid development; when embedding LittleJS inside a multi-page React SPA, call `engineObjectsDestroy()` and clean up event listeners carefully on route unmount.
- **Verification Checklist**:
  - Test gameplay speed and jump heights on both 60 Hz and 120/144 Hz displays to verify fixed-timestep `gameUpdate` consistency.
  - Spawn 5,000 active sprites/particles in a stress scene and confirm WebGL2 batching holds solid 60 fps with minimal draw-call overhead.
  - Test window resizing, pixel-perfect scaling (`setCanvasFixedSize` vs. responsive aspect), audio unlock on first input, and gamepad/touch controls.

## Source & Licensing

- **Repository**: [https://github.com/KilledByAPixel/LittleJS](https://github.com/KilledByAPixel/LittleJS)
- **Live Examples & Docs**: [https://killedbyapixel.github.io/LittleJS/](https://killedbyapixel.github.io/LittleJS/)
- **License**: MIT — permissive for commercial and indie games.
