---
title: Troika Three Text
tagline: Crisp, anti-aliased SDF 3D text rendering for Three.js directly from TTF/OTF/WOFF fonts with Web Worker glyph generation.
kind: library
category: ui-hud
platforms:
  - threejs
  - webgl
tags:
  - threejs
  - text
  - sdf
  - typography
  - webgl
  - web-worker
  - ui
  - diegetic-ui
license: MIT
repo_url: https://github.com/protectwise/troika
demo_url: https://protectwise.github.io/troika/troika-three-text/
image_url: https://raw.githubusercontent.com/protectwise/troika/main/docs/troika-three-text/images/screenshot1.png
install_cmd: npm install troika-three-text
author:
  github: protectwise
  name: ProtectWise
  url: https://github.com/protectwise
verify_note: Reviewed protectwise/troika troika-three-text SDF shader pipeline, async Web Worker font parsing, derived materials, and BatchedText.
agent_prompt: |
  You are helping a game developer integrate troika-three-text (https://github.com/protectwise/troika) into a Three.js game.
  1. Read the repository README for `packages/troika-three-text` and MIT LICENSE first, and verify the installed `three` version in `package.json`.
  2. Ask the user whether they need floating world-space labels/damage numbers, curved signage, styled PBR-lit text, or high-count batched labels (`BatchedText`).
  3. Ask before installing packages, bundling `.woff`/`.ttf` font files into public assets, or modifying existing label systems.
  4. Instantiate `Text` (or `BatchedText` for many labels), configure `font`, `fontSize`, `anchorX`, `anchorY`, `maxWidth`, and outline/stroke properties, and call `text.sync()` whenever properties change—using `preloadFont()` at startup to prevent first-frame pop-in.
  5. Always invoke `text.dispose()` when removing dynamic labels (such as floating combat text or despawned NPC nameplates) to release geometry and derived shader programs.
  6. Verify by zooming tightly into rendered glyphs to confirm razor-sharp SDF edges, checking Web Worker execution without main-thread hitches, and auditing memory after spawning/disposing 100+ labels.
capabilities:
  - ui-hud
  - ui-text
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - game UI
  - HUD rendering
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - threejs
  - text
  - sdf
  - typography
technology:
  - Three.js
  - WebGL
threejs_integration: adaptation
related:
  - accesskit
  - imgui
  - lil-gui
  - msdfgen
---

> Open-source project by **[protectwise](https://github.com/protectwise)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Standard Three.js `TextGeometry` extrudes hundreds of triangles per character—quickly blowing up vertex budgets and breaking down on multilingual text—while 2D `<canvas>` texture sprites blur when zoomed in, waste VRAM per unique string, and lag when updated dynamically.

**Troika Three Text** (`troika-three-text`, part of the `protectwise/troika` suite) renders resolution-independent Signed Distance Field (SDF) text straight from standard `.ttf`, `.otf`, or `.woff` font files—no offline bitmap atlas baking required. Font parsing, shaping, ligatures, word wrapping, and SDF glyph rasterization happen asynchronously in a Web Worker, while the GPU draws crisp, shader-compatible text meshes that support outlines, drop blurs, curvature, clipping rects, and full Three.js PBR lighting.

## Key Capabilities & Technical Architecture

- **Zero-Prebake Dynamic SDF Atlas**: Reads raw font files on demand via a workerized parser, generates SDF glyph tiles dynamically (GPU or CPU fallback), and packs them into a shared atlas across all `Text` instances using that font.
- **Full Typographic & Internationalization Support**: Handles kerning, OpenType ligatures, bidirectional/RTL scripts (Arabic, Hebrew), Unicode emojis/fallbacks, line wrapping (`maxWidth`), overflow modes, and precise `anchorX`/`anchorY` alignment.
- **Material-Agnostic Derived Shaders**: Injects SDF alpha-testing, anti-aliasing, outlines (`outlineWidth`, `outlineBlur`, `outlineOffsetX/Y`), and strokes into any standard Three.js material (`MeshBasicMaterial`, `MeshStandardMaterial`, `MeshPhysicalMaterial`, or custom `ShaderMaterial`) so in-world neon signs and engraved stone text react to lights and shadows.
- **Curved & Clipped Text Layouts**: Supports cylindrical wrapping via `curveRadius` (ideal for cockpit gauges and HUD arcs) and rectangular scissor clipping via `clipRect` for scrollable terminals.
- **`BatchedText` Draw-Call Consolidation**: Packs multiple independent `Text` members sharing a font into a single batched draw call for dense RTS unit badges, city street signs, or floating damage numbers.

## Integration & Implementation Playbook

1. **Create and Sync a World-Space `Text` Mesh**:
   ```ts
   import * as THREE from 'three';
   import { Text, preloadFont } from 'troika-three-text';

   // Pre-warm font atlas during loading screen
   preloadFont(
     { font: '/assets/fonts/Rajdhani-Bold.woff', characters: '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ:.-+%' },
     () => console.log('HUD font ready')
   );

   const label = new Text();
   label.text = 'SECTOR 04 // SHIELD 92%';
   label.font = '/assets/fonts/Rajdhani-Bold.woff';
   label.fontSize = 0.25;
   label.color = 0x38bdf8;
   label.anchorX = 'center';
   label.anchorY = 'middle';
   label.outlineWidth = 0.015;
   label.outlineColor = 0x020617;
   label.maxWidth = 3.0;
   label.position.set(0, 2.2, 0);
   label.sync();

   scene.add(label);
   ```
2. **Use `BatchedText` for Many Labels**: When displaying 30+ simultaneous nameplates, map markers, or floating numbers, attach individual `Text` objects to a `BatchedText` container (`batchedText.addText(member)`) to collapse draw calls to one per font family.
3. **Leverage `sync(callback)` for Exact Bounds**: Read `label.geometry.boundingBox` or `label.textRenderInfo` inside the `label.sync(() => { ... })` completion callback when sizing background nameplate quads to fit dynamic localized strings.
4. **Integrate with React Three Fiber**: If using `@react-three/drei`, its `<Text>` component wraps `troika-three-text` directly with identical layout and outline props.
5. **Dispose Dynamic Text Instances**: Call `label.dispose()` when unmounting temporary labels (or pool reusable `Text` meshes for rapid combat damage popups so you only mutate `.text` and `.position`).

## Performance Budget, Trade-offs & Verification

- **Async Sync Latency**: Because glyph layout runs in a Web Worker, calling `label.sync()` updates geometry asynchronously one or more frames later. Preload common ASCII/HUD characters via `preloadFont()` at boot to eliminate visible pop-in on first spawn.
- **Shader Program Variants**: Using `troika-three-text` with many distinct custom PBR materials compiles separate derived shader variants; share base `material` instances across labels whenever possible.
- **WebGL vs. WebGPU Note**: `troika-three-text`'s derived shader injection relies on Three.js WebGL `onBeforeCompile` hooks; if targeting `WebGPURenderer` strictly without WebGL fallback, verify current upstream compatibility or pair with TSL/MSDF alternatives.
- **Verification Checklist**:
  - Zoom the camera to 10cm from a world-space label and inspect diagonal strokes and corners for clean anti-aliasing without pixelation.
  - Test a string with rapid numeric updates (e.g., speedometer/timer) and confirm frame times stay steady without GC spikes or shader recompilation.
  - Profile heap snapshots before and after spawning/disposing 200 temporary `Text` instances to confirm `dispose()` prevents buffer leaks.

## Source & Licensing

- **Repository**: [https://github.com/protectwise/troika](https://github.com/protectwise/troika)
- **Live Docs & Examples**: [https://protectwise.github.io/troika/troika-three-text/](https://protectwise.github.io/troika/troika-three-text/)
- **License**: MIT — permissive for commercial and indie games.
