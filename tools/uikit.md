---
title: uikit
tagline: High-performance Flexbox 3D and WebXR user interface engine for Three.js and React Three Fiber using instanced panels and MSDF text.
kind: library
category: ui-hud
platforms:
  - threejs
  - webgl
  - webgpu
tags:
  - threejs
  - ui
  - hud
  - flexbox
  - webxr
  - react-three-fiber
  - msdf
  - diegetic-ui
license: MIT
repo_url: https://github.com/pmndrs/uikit
demo_url: https://pmndrs.github.io/uikit/docs/getting-started/introduction
image_url: https://raw.githubusercontent.com/pmndrs/uikit/main/docs/getting-started/default-overview.jpg
install_cmd: npm install @pmndrs/uikit
author:
  github: pmndrs
  name: Poimandres
  url: https://github.com/pmndrs
verify_note: Reviewed pmndrs/uikit Yoga Flexbox layout engine, instanced panel batching, MSDF text rendering, and vanilla/R3F APIs.
agent_prompt: |
  You are helping a game developer integrate pmndrs/uikit (https://github.com/pmndrs/uikit) into a Three.js or React Three Fiber game.
  1. Read the repository README, docs, and MIT LICENSE first, and check whether the project uses vanilla Three.js (`@pmndrs/uikit`) or React Three Fiber (`@react-three/uikit`).
  2. Ask the user whether the UI is a screen-space HUD (`Fullscreen`), a diegetic in-world terminal/sign (`Root`), or a WebXR spatial menu, and whether custom MSDF fonts or component kits are needed.
  3. Ask before installing packages or adding pointer-event forwarding (`forwardHtmlEvents`) to the renderer canvas.
  4. Wire a `Root` (or `Fullscreen`) layout container with Yoga Flexbox properties, update `root.update(delta)` in vanilla Three.js frame loops, and bind interactive states (`hover`, `active`) and scrolling cleanly.
  5. Keep dynamic HUD counters isolated so text updates do not rebuild unrelated layout subtrees every frame.
  6. Verify by testing pointer hover/click accuracy across window resizes (and VR ray pointers if WebXR is enabled) while checking `renderer.info.render.calls` to confirm panels stay batched.
capabilities:
  - ui-hud
  - ui-text
  - foliage-vegetation
  - wind-simulation
  - lighting-post-processing
  - reflections
  - character-realism
  - skeletal-rigging
search_terms:
  - game UI
  - HUD rendering
  - realistic vegetation
  - procedural foliage
  - cinematic lighting
  - post-processing
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
technology:
  - Three.js
  - WebGL
  - WebGPU
threejs_integration: ready
related:
  - accesskit
  - tinybvh
  - tweakpane
  - spark
---

> Open-source project by **[pmndrs](https://github.com/pmndrs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

HTML/CSS overlays break down the moment a Three.js game needs diegetic in-world screens (spaceship cockpits, shop kiosks, floating enemy health bars occluded by walls), post-processing bloom/CRT distortion over the HUD, or WebXR VR/AR interfaces where the browser DOM simply does not exist inside the stereo framebuffer.

**uikit** renders genuine Flexbox-laid-out user interfaces directly inside the Three.js WebGL/WebGPU scene graph. Powered by Yoga layout and instanced GPU shaders, it brings familiar CSS-like flexbox styling, rounded borders, shadows, clipping/scrolling, images, SVGs, and crisp MSDF typography into 3D space—delivering razor-sharp, occlusion-aware, XR-ready game UI at minimal draw-call overhead.

## Key Capabilities & Technical Architecture

- **Yoga Flexbox Layout Engine**: Supports standard `flexDirection`, `justifyContent`, `alignItems`, `gap`, `padding`, `margin`, `position: 'absolute'`, responsive sizing, and percentage layouts directly on 3D UI trees.
- **Instanced Panel Rendering**: Packs backgrounds, rounded borders, corner radii, and clipping rectangles into shared instanced geometry, keeping complex inventory grids and multi-panel menus down to a handful of draw calls.
- **Crisp MSDF Typography & Vector Graphics**: Renders resolution-independent multi-channel signed distance field (MSDF) text and SVGs that stay legible up close in VR headsets or tilted at oblique 3D angles.
- **True Depth Occlusion & Post-Processing**: Because UI elements are real Three.js meshes, they naturally occlude behind 3D geometry, receive scene lighting when using PBR panel materials, and pass through bloom or tone-mapping pipelines.
- **Vanilla Three.js & React Three Fiber Parity**: Use `@pmndrs/uikit` directly in imperative Three.js engines (`Root`, `Container`, `Text`, `forwardHtmlEvents`) or `@react-three/uikit` declaratively inside React Three Fiber, with optional pre-styled component kits (`@pmndrs/uikit-default`, `@pmndrs/uikit-horizon`).

## Integration & Implementation Playbook

1. **Mount a Diegetic 3D Panel in Vanilla Three.js**:
   ```ts
   import * as THREE from 'three';
   import { Root, Container, Text, forwardHtmlEvents } from '@pmndrs/uikit';

   const { update: updateEvents } = forwardHtmlEvents(
     renderer.domElement,
     () => camera,
     scene
   );

   const terminal = new Root(camera, renderer, {
     flexDirection: 'column',
     padding: 16,
     gap: 8,
     backgroundColor: '#0f172a',
     borderRadius: 12,
     borderWidth: 2,
     borderColor: '#38bdf8',
   });
   terminal.position.set(0, 1.6, -2.5);

   const title = new Text({
     text: 'REACTOR STATUS: NOMINAL',
     fontSize: 20,
     color: '#e2e8f0',
   });
   const actionBtn = new Container({
     paddingX: 14,
     paddingY: 8,
     borderRadius: 8,
     backgroundColor: '#0284c7',
     hover: { backgroundColor: '#0ea5e9' },
     onClick: () => triggerAirlock(),
   });
   actionBtn.add(new Text({ text: 'CYCLE AIRLOCK', fontSize: 16, color: '#ffffff' }));

   terminal.add(title, actionBtn);
   scene.add(terminal);

   // Inside your animation loop:
   // updateEvents();
   // terminal.update(deltaMs);
   ```
2. **Use `Fullscreen` for Screen-Space HUDs**: Attach a `Fullscreen` root to the active camera when you want responsive viewport-locked HUDs rendered entirely in WebGL/WebGPU (ideal for unified post-processing or WebXR).
3. **Wire React Three Fiber (`@react-three/uikit`)**: In R3F projects, install `@react-three/uikit` alongside `@pmndrs/uikit` and author declarative `<Root>`, `<Container>`, `<Text>`, and `<Image>` components that automatically integrate with R3F pointer events.
4. **Configure Tone Mapping & Color Space**: For crisp HUD colors that shouldn't wash out under ACES Filmic tone mapping, inspect panel material properties or render HUD layers with appropriate color/emissive tuning.
5. **Bundle Custom MSDF Font Atlases**: Generate custom MSDF JSON/PNG font pairs (via `msdf-bmfont-xml` or `msdfgen`) for stylized game typography and register them via `fontFamilies` on your `Root`.

## Performance Budget, Trade-offs & Verification

- **Layout Recalculation Cost**: Yoga layout recomputes are fast, but mutating layout-affecting props (width, flex, long text reflows) on hundreds of nodes every frame adds JS/WASM overhead. Update HUD values only when game state actually changes (e.g., on ammo/HP events rather than every tick).
- **Transparency & Sorting**: Nested translucent panels rely on deterministic render-order sorting managed by `uikit`; avoid mixing unrelated transparent world meshes inside a `Root` hierarchy without testing depth sorting.
- **Asset Size for Fonts**: Default Inter MSDF fonts load cleanly, while CJK or massive glyph sets require subsetted MSDF atlases or fallback strategies to keep network payloads small.
- **Verification Checklist**:
  - Resize the browser window and verify `Fullscreen` layouts reflow cleanly and pointer hitboxes remain aligned with rendered buttons.
  - Inspect `renderer.info.render.calls` on a 30-element inventory screen to confirm instanced panel batching is active.
  - Test clipping (`overflow: 'scroll'`) and hover/click states with both mouse and touch/XR controller rays.

## Source & Licensing

- **Repository**: [https://github.com/pmndrs/uikit](https://github.com/pmndrs/uikit)
- **Live Docs & Examples**: [https://pmndrs.github.io/uikit/docs/getting-started/introduction](https://pmndrs.github.io/uikit/docs/getting-started/introduction)
- **License**: MIT — permissive for commercial and indie games.
