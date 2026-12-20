---
title: Tweakpane
tagline: Compact, dark-themed debug GUI for live parameter tuning, telemetry graphs, and preset export in browser games and shaders.
kind: library
category: ui-hud
platforms:
  - universal
  - threejs
  - webgpu
  - webgl
tags:
  - debug-ui
  - gui
  - telemetry
  - shader-tuning
  - threejs
  - webgpu
  - typescript
  - devtools
license: MIT
repo_url: https://github.com/cocopon/tweakpane
demo_url: https://tweakpane.github.io/docs/
image_url: https://user-images.githubusercontent.com/602961/146529897-38829c6f-56df-46f6-81fe-d65fb2027eaa.png
install_cmd: npm install tweakpane
author:
  github: cocopon
  name: Hiroki Kokubun (cocopon)
  url: https://github.com/cocopon
verify_note: Reviewed cocopon/tweakpane v4 Pane/addBinding API, readonly telemetry graphs, state import/export, and plugin ecosystem.
agent_prompt: |
  You are helping a game developer integrate Tweakpane (https://github.com/cocopon/tweakpane) into a Three.js, WebGL, or WebGPU game for live tuning and debugging.
  1. Read the repository README, v4 docs, and MIT LICENSE first, and verify the project's build/dev gating so debug panels can be toggled or excluded from release builds.
  2. Ask the user which subsystems they want exposed: lighting/post-processing shaders, physics/movement tuning, procedural world seeds, or live FPS/memory telemetry monitors.
  3. Ask before installing `tweakpane` (or optional `@tweakpane/plugin-essentials`) and before adding global keyboard shortcuts (such as backtick/`H` toggle).
  4. Use the v4 `Pane` API (`pane.addBinding(params, 'key', opts)`, `pane.addFolder`, `pane.addTab`, `pane.addButton`), bind Three.js vectors/colors cleanly (`{ x, y, z }`, `{ r, g, b }` with `color: { type: 'float' }`), and include JSON preset copy/import buttons via `pane.exportState()` / `pane.importState()`.
  5. Keep `readonly: true` telemetry monitors throttled with `interval` (e.g., 100–250 ms) so DOM updates never skew frame-time profiling.
  6. Verify by adjusting sliders/colors live in the viewport, exporting and re-importing a preset snapshot, and confirming `pane.dispose()` removes all DOM nodes and listeners.
capabilities:
  - ui-hud
  - ui-text
  - weather-precipitation
  - wind-simulation
  - procedural-terrain
  - hydraulic-erosion
  - lighting-post-processing
  - reflections
search_terms:
  - game UI
  - HUD rendering
  - realistic weather
  - dynamic weather
  - procedural terrain
  - erosion landscape
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
technology:
  - Three.js
  - WebGPU
  - WebGL
  - TypeScript
threejs_integration: ready
related:
  - uikit
  - godot-voxel
  - libtcod
  - lygia
---

> Open-source project by **[cocopon](https://github.com/cocopon)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Dialing in game feel—jump gravity, fog density, bloom thresholds, PBR roughness, procedural terrain noise, and AI steering weights—by editing constants and waiting for hot reloads drains hours every day. Classic debug panels quickly turn cluttered once you need tabs, 2D/3D/4D vector pads, live frame-time sparklines, and JSON preset snapshots.

**Tweakpane** is a sleek, TypeScript-native, compact GUI engineered specifically for creative coding, shader authoring, and real-time game development. Its unified v4 `addBinding` API turns plain JS objects into sliders, 2D xy-pads, 3D/4D vector editors, RGB/RGBA float color pickers, and live scrolling telemetry graphs—complete with folders, tabs, state serialization, and a rich plugin ecosystem.

## Key Capabilities & Technical Architecture

- **Unified `addBinding` Inputs & Monitors**: Automatically infers the right widget from your target property type—numbers, booleans, strings, `{ x, y }` 2D pads, `{ x, y, z }` / `{ x, y, z, w }` vectors, hex or float `{ r, g, b }` colors, and dropdown option lists.
- **Built-In Telemetry & Scrolling Graphs**: Pass `{ readonly: true, view: 'graph', min: 0, max: 33 }` to plot frame time, draw calls, active physics bodies, or velocity traces live without wiring a separate charting library.
- **Structured Layout (`Folder`, `Tab`, `Blade`)**: Organize complex engine debuggers into collapsible folders, multi-page tabs (`Lighting`, `Physics`, `World`), separators, and custom action buttons (`Respawn`, `Step Frame`, `Bake Seed`).
- **One-Call Preset Serialization**: `pane.exportState()` and `pane.importState(state)` snapshot and restore every bound parameter across nested folders and tabs—making it effortless to save biome palettes or copy tuned values back into source config files.
- **Extensible Plugin Ecosystem**: First-party and community plugins (`@tweakpane/plugin-essentials`, `@tweakpane/plugin-camerakit`, `@tweakpane/plugin-infodump`) add FPS graphs, cubic-bezier curve editors, radio grids, and interval range sliders.

## Integration & Implementation Playbook

1. **Mount a Dev-Gated Debug Pane for Three.js**:
   ```ts
   import { Pane } from 'tweakpane';

   export function createDebugPane(sceneState: {
     sunIntensity: number;
     fogColor: { r: number; g: number; b: number };
     windDir: { x: number; y: number };
     frameMs: number;
     onRegenerate: () => void;
   }) {
     const pane = new Pane({ title: 'Engine Tuning', expanded: true });

     const tabs = pane.addTab({
       pages: [{ title: 'Render' }, { title: 'Perf' }],
     });

     tabs.pages[0].addBinding(sceneState, 'sunIntensity', { min: 0, max: 5, step: 0.05 });
     tabs.pages[0].addBinding(sceneState, 'fogColor', { color: { type: 'float' } });
     tabs.pages[0].addBinding(sceneState, 'windDir', {
       x: { min: -1, max: 1 },
       y: { min: -1, max: 1 },
     });
     tabs.pages[0].addButton({ title: 'Regenerate World' }).on('click', sceneState.onRegenerate);

     tabs.pages[1].addBinding(sceneState, 'frameMs', {
       readonly: true,
       view: 'graph',
       min: 0,
       max: 33.3,
       interval: 150,
     });

     return pane;
   }
   ```
2. **Bind Three.js `Color` and `Vector3` Directly**: Because Three.js `Vector3` exposes `{ x, y, z }` and `THREE.Color` exposes float `{ r, g, b }`, you can bind directly to material uniforms or light properties (`color: { type: 'float' }`) and react to `change` events only when a derived rebuild is required.
3. **Add Clipboard Preset Export**: Wire an "Export JSON" button that calls `navigator.clipboard.writeText(JSON.stringify(pane.exportState(), null, 2))` so level designers and artists can paste tuned values straight into git commits.
4. **Sync External Mutators**: If gameplay code mutates a bound parameter (for example, resetting a biome preset), call `pane.refresh()` so the UI reflects the latest values.
5. **Gate for Production & Dispose**: Wrap pane creation behind `import.meta.env.DEV` or a `?debug=1` query flag, and call `pane.dispose()` on hot-module reload (`import.meta.hot.dispose`) to avoid duplicate stacked overlays.

## Performance Budget, Trade-offs & Verification

- **DOM Reflow Overhead on Fast Monitors**: Updating `readonly: true` bindings or calling `pane.refresh()` every single animation frame triggers browser DOM layout/paint work that can inflate frame-time measurements. Always set `interval: 150`–`250` ms on monitors and avoid polling high-frequency telemetry during micro-benchmarks.
- **v3 vs. v4 API Differences**: Tweakpane v4 consolidated `addInput` and `addMonitor` into `addBinding` (using `readonly: true` for monitors) and replaced `exportPreset` with `exportState`. Ensure any third-party plugins match Tweakpane v4.
- **CSS Layering Over Canvas**: Set a clean `z-index` and `pointer-events: auto` on Tweakpane's container so canvas pointer-lock or orbit controls do not hijack slider drags.
- **Verification Checklist**:
  - Drag sliders and 2D pads while orbiting the Three.js camera to confirm pointer events do not bleed through to game camera controls.
  - Trigger Vite HMR or scene reload and verify `pane.dispose()` leaves zero orphaned `.tp-dfwv` elements in the DOM.
  - Export state via `pane.exportState()`, refresh the page, call `pane.importState()`, and verify scene visuals match identically.

## Source & Licensing

- **Repository**: [https://github.com/cocopon/tweakpane](https://github.com/cocopon/tweakpane)
- **Live Docs & Examples**: [https://tweakpane.github.io/docs/](https://tweakpane.github.io/docs/)
- **License**: MIT — permissive for commercial and indie games.
