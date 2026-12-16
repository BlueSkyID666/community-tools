---
title: lil-gui
tagline: Zero-dependency, lightweight floating debug control panel and modern drop-in replacement for dat.gui in Three.js and WebGPU apps.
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
  - threejs
  - webgpu
  - webgl
  - prototyping
  - devtools
  - lightweight
license: MIT
repo_url: https://github.com/georgealways/lil-gui
demo_url: https://lil-gui.georgealways.com/
image_url: ""
install_cmd: npm install lil-gui
author:
  github: georgealways
  name: George Michael Brower
  url: https://github.com/georgealways
verify_note: Reviewed georgealways/lil-gui API, nested folders, color controllers, save/load preset snapshots, and CSS variable theming.
agent_prompt: |
  You are helping a game developer integrate lil-gui (https://github.com/georgealways/lil-gui) into a Three.js, WebGL, or WebGPU project for quick live parameter tuning.
  1. Read the repository README and MIT LICENSE first, and check whether the codebase already has a debug-UI toggle or dev-only initialization module.
  2. Ask the user which parameters to bind (e.g., lighting/shadow bias, shader uniforms, camera FOV, physics constants, or debug wireframe toggles) and whether presets should persist to `localStorage`.
  3. Ask before installing `lil-gui` or modifying existing scene/material setup files.
  4. Wire `new GUI({ title })` cleanly with grouped `gui.addFolder(...)` sections, numeric ranges (`min`, `max`, `step`), `addColor` for Three.js colors (handling linear vs. sRGB color space carefully), and `.onChange()` / `.onFinishChange()` callbacks for expensive rebuilds.
  5. Avoid attaching `.listen()` to dozens of controllers unnecessarily; prefer `controller.updateDisplay()` on explicit state changes, and ensure `gui.destroy()` runs on hot-reload or scene teardown.
  6. Verify by tuning live parameters, testing `gui.save()` / `gui.load()` preset round-trips, and confirming `gui.destroy()` leaves no orphaned DOM panels.
capabilities:
  - ui-hud
  - ui-text
  - lighting-post-processing
  - reflections
  - procedural-cities
  - living-cities
search_terms:
  - game UI
  - HUD rendering
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
  - debug ui
  - gui
  - threejs
  - webgpu
technology:
  - Three.js
  - WebGPU
  - WebGL
  - TypeScript
  - JavaScript
threejs_integration: ready
related:
  - msdfgen
  - stats-gl
  - imgui
  - troika-three-text
---

> Open-source project by **[georgealways](https://github.com/georgealways)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Sometimes you do not need a heavy editor overlay or multi-tab telemetry dashboard—you just want to wire six shader uniforms, a directional light's shadow bias, a color picker, and a "Reset Level" button in 15 lines of zero-dependency JavaScript with minimal bundle weight.

**lil-gui** is the official modern successor to `dat.gui` used throughout the Three.js official examples. It delivers a tiny, crisp, keyboard-accessible floating controller panel with automatic type inference (sliders, checkboxes, dropdowns, color pickers, function buttons), nested folders, built-in `save()`/`load()` state snapshots, and CSS custom property theming—making it the fastest path to live tuning in WebGL and WebGPU prototypes.

## Key Capabilities & Technical Architecture

- **Zero-Dependency, Minimal Footprint**: Ships as clean ESM with built-in inline styles and full TypeScript definitions—no CSS loader config, no framework runtime, and negligible bundle overhead.
- **Drop-In `dat.gui` Ergonomics**: Familiar `gui.add(object, 'property', min, max, step)` and `gui.addColor(object, 'color')` chaining with `.name()`, `.onChange()`, `.onFinishChange()`, `.disable()`, and `.decimals()`.
- **Three.js-Friendly Color Support**: `addColor` works natively with hex numbers (`0xffaa00`), CSS strings (`'#ffaa00'`), RGB arrays, and `THREE.Color` objects (with an optional `rgbScale` parameter for `0..1` float channels).
- **Recursive `save()` & `load()` Presets**: Snapshot every controller across nested folders into a plain JSON-serializable object (`gui.save()`) and restore it cleanly (`gui.load(preset)`) or call `gui.reset()` to revert to initial defaults.
- **CSS Custom Property Styling**: Customize width, accent colors, font stack, and dark/light palettes cleanly using `--background-color`, `--widget-color`, `--focus-color`, and `--width` without fighting fragile internal DOM selectors.

## Integration & Implementation Playbook

1. **Create a Grouped Three.js Tuning Panel**:
   ```ts
   import * as THREE from 'three';
   import GUI from 'lil-gui';

   const gui = new GUI({ title: 'Scene Controls' });

   const params = {
     exposure: renderer.toneMappingExposure,
     sunElevation: 35,
     fogColor: '#1e293b',
     wireframe: false,
     regenerate: () => rebuildTerrain(),
   };

   const lighting = gui.addFolder('Lighting & Fog');
   lighting.add(params, 'exposure', 0.2, 2.5, 0.05).onChange((v: number) => {
     renderer.toneMappingExposure = v;
   });
   lighting.add(params, 'sunElevation', 0, 90, 1).onChange(updateSunDirection);
   lighting.addColor(params, 'fogColor').onChange((hex: string) => {
     scene.fog?.color.set(hex);
   });

   const debug = gui.addFolder('Debug');
   debug.add(params, 'wireframe').onChange((v: boolean) => {
     terrainMaterial.wireframe = v;
   });
   debug.add(params, 'regenerate').name('Rebuild Terrain');
   debug.close(); // start collapsed to keep viewport uncluttered
   ```
2. **Use `onFinishChange` for Heavy Operations**: Bind cheap uniform updates to `.onChange()`, but bind expensive mesh rebuilds, texture bakes, or BVH regenerations to `.onFinishChange()` so dragging a slider stays locked at 60 fps.
3. **Persist Dev Presets to `localStorage`**: Add "Save Preset" and "Reset" buttons powered by `localStorage.setItem('dev-preset', JSON.stringify(gui.save()))` and `gui.load(saved)` so tuning survives page refreshes.
4. **Prevent Input Conflicts with Game Controls**: Close or hide the panel with a keyboard toggle (`gui.show(gui._hidden)`) and stop propagation on keydown events if your game binds WASD or Space globally while typing into numeric inputs.
5. **Clean Up on HMR & Unmount**: Always invoke `gui.destroy()` inside Vite `import.meta.hot.dispose()` or React `useEffect` cleanup hooks to prevent stacked duplicate panels.

## Performance Budget, Trade-offs & Verification

- **`.listen()` Polling Cost**: Calling `.listen()` on a controller registers a `requestAnimationFrame` polling loop to sync external value changes. For read-only metrics or infrequent external mutations, avoid `.listen()` on dozens of fields and call `controller.updateDisplay()` explicitly when values change.
- **No Built-In Graphs or 2D Pads**: `lil-gui` intentionally stays minimal—if you need scrolling FPS graphs, 2D XY vector pads, tabs, or rich plugin widgets, pair it with or step up to Tweakpane.
- **Color Space Pitfall**: When binding `addColor(light, 'color')` directly to a `THREE.Color` under Three.js color management, remember that `THREE.Color` stores linear values while CSS color pickers operate in sRGB; binding through a hex string proxy (`.set(hex)`) ensures visual color parity.
- **Verification Checklist**:
  - Test dragging numeric sliders and editing text inputs while keyboard gameplay controls are active to verify typing numbers doesn't trigger hotkeys.
  - Call `const snap = gui.save(); gui.reset(); gui.load(snap);` and confirm all uniforms and callbacks re-sync properly.
  - Reload the module via HMR and verify only a single `.lil-gui` root exists in the document.

## Source & Licensing

- **Repository**: [https://github.com/georgealways/lil-gui](https://github.com/georgealways/lil-gui)
- **Live Docs & Examples**: [https://lil-gui.georgealways.com/](https://lil-gui.georgealways.com/)
- **License**: MIT — permissive for commercial and indie games.
