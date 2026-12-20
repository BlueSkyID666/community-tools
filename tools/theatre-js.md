---
title: Theatre.js
tagline: Visual keyframe timeline, curve graph editor, and animation runtime for Three.js cutscenes, camera choreography, and shaders.
kind: tool
category: rigging-animation
platforms:
  - threejs
  - webgl
  - webgpu
tags:
  - threejs
  - animation
  - timeline
  - cutscenes
  - keyframes
  - motion-design
  - editor
  - camera-choreography
license: Apache-2.0
repo_url: https://github.com/theatre-js/theatre
demo_url: https://www.theatrejs.com/
image_url: https://raw.githubusercontent.com/AriaMinaei/theatre-docs/main/docs/.vuepress/public/preview-3d-short.gif
install_cmd: npm install @theatre/core @theatre/studio
author:
  github: theatre-js
  name: Theatre.js
  url: https://github.com/theatre-js
verify_note: Reviewed theatre-js/theatre @theatre/core runtime, @theatre/studio keyframe/graph editor, JSON state export, and R3F integration.
agent_prompt: |
  You are helping a game developer integrate Theatre.js (https://github.com/theatre-js/theatre) into a Three.js WebGL or WebGPU game.
  1. Read the repository README, docs, and Apache-2.0 LICENSE first, and check the project's bundler (Vite, Webpack, Next.js) so `@theatre/studio` is strictly excluded from production bundles.
  2. Ask the user what they are sequencing: in-engine cutscenes, camera flythroughs, shader/lighting cues, UI motion, or React Three Fiber scenes (`@theatre/r3f`).
  3. Ask before installing `@theatre/core` / `@theatre/studio` or wrapping camera/scene transforms with Theatre sheet subscriptions.
  4. Gate `studio.initialize()` behind `import.meta.env.DEV` (or equivalent dev check), define typed `sheet.object(...)` props using `types.compound`, `types.number`, and `types.rgba`, and wire exported `state.json` into `getProject(name, { state })` for deterministic production playback.
  5. Separate gameplay-controlled transforms from cutscene-driven sequences so `sheet.sequence.play(...)` cleanly hands control back when a sequence finishes.
  6. Verify by editing keyframes in Studio, exporting JSON state, building a production bundle without `@theatre/studio`, and confirming playback matches frame-for-frame.
capabilities:
  - skeletal-rigging
  - animation-export
  - lighting-post-processing
  - reflections
  - procedural-cities
  - living-cities
  - destruction-fracture
  - environmental-interaction
search_terms:
  - character animation
  - skeletal rigging
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - spatial audio
  - procedural SFX
technology:
  - Three.js
  - WebGL
  - WebGPU
  - JavaScript
  - Blender
threejs_integration: ready
related:
  - bgfx
  - rtxpt
  - spector-js
  - stats-gl
---

> Open-source project by **[theatre-js](https://github.com/theatre-js)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Hardcoding cubic-bezier tween chains in JavaScript is miserable when directing boss intros, title-screen flythroughs, synchronized lighting/bloom cues, or multi-beat interactive cutscenes. Exporting entire scenes back and forth from Blender just to tweak a camera's FOV curve or shader uniform kills iteration speed.

**Theatre.js** embeds a full-featured motion-design timeline and spline graph editor directly inside your live browser game during development (`@theatre/studio`), then strips the editor out at build time so production ships only the tiny `@theatre/core` runtime plus exported JSON keyframe state. Anything representable as numbers, colors, strings, or nested structs—camera rigs, lights, shader uniforms, post-processing intensity, audio gain—can be visually keyframed live against the real running renderer.

## Key Capabilities & Technical Architecture

- **Live In-Browser Studio & Spline Graph Editor**: Scrub timelines, tweak cubic-bezier easing curves, adjust numeric nudgers/color pickers, and preview lighting, particles, and post-processing in real time right inside the game viewport.
- **Clean Dev/Prod Separation**: Author animations in `@theatre/studio` (persisted automatically to `localStorage` while iterating), export a static JSON state file, and tree-shake `@theatre/studio` completely out of production builds so players only download `@theatre/core`.
- **Arbitrary Typed Property Sheets**: Model any gameplay or rendering target via `types.number`, `types.compound`, `types.rgba`, `types.boolean`, and `types.stringLiteral`—driving Three.js transforms, custom GLSL/WGSL uniforms, and UI elements in lockstep on one timeline.
- **Programmatic Playback & Audio Sync**: Control playback ranges, speed, direction, looping, and scrubbing via `sheet.sequence.play({ range, rate, iterationCount })`, and attach Web Audio tracks (`sheet.sequence.attachAudio`) for beat-locked cutscenes and trailers.
- **React Three Fiber Extension (`@theatre/r3f`)**: Adds editable 3D transform gizmos, camera preview views, and `<editable.mesh>` / `<PerspectiveCamera>` wrappers for R3F projects.

## Integration & Implementation Playbook

1. **Initialize Dev-Only Studio & Define a Cutscene Sheet**:
   ```ts
   import { getProject, types } from '@theatre/core';
   import cutsceneState from './cutscene-state.json';

   if (import.meta.env.DEV) {
     const studio = (await import('@theatre/studio')).default;
     studio.initialize();
   }

   const project = getProject('DirectedGameCutscenes', { state: cutsceneState });
   const introSheet = project.sheet('BossIntro');

   const cameraObj = introSheet.object('CameraRig', {
     position: types.compound({
       x: types.number(0, { nudgeMultiplier: 0.1 }),
       y: types.number(4, { nudgeMultiplier: 0.1 }),
       z: types.number(12, { nudgeMultiplier: 0.1 }),
     }),
     lookAt: types.compound({ x: 0, y: 1.5, z: 0 }),
     fov: types.number(50, { range: [20, 95] }),
     bloomStrength: types.number(0.4, { range: [0, 2] }),
   });

   cameraObj.onValuesChange((vals) => {
     if (!isCutsceneActive) return;
     camera.position.set(vals.position.x, vals.position.y, vals.position.z);
     camera.lookAt(vals.lookAt.x, vals.lookAt.y, vals.lookAt.z);
     camera.fov = vals.fov;
     camera.updateProjectionMatrix();
     bloomPass.strength = vals.bloomStrength;
   });
   ```
2. **Author Keyframes & Export State**: Run the dev server, press `Alt + \` to toggle Theatre Studio, keyframe your sequence while watching the live Three.js viewport, click the project header → **Export to JSON**, and commit `cutscene-state.json` to your repo.
3. **Trigger Sequences from Gameplay Events**: Wait for `await project.ready`, flip `isCutsceneActive = true`, await `introSheet.sequence.play({ range: [0, 5.5], iterationCount: 1 })`, then hand camera control back to your player rig.
4. **Drive Deterministic Offline Frame Capture**: For trailers or marketing shots, manually step `introSheet.sequence.position = frameIndex / 60` per captured frame for stutter-free 60 fps renders.
5. **Unsubscribe on Scene Teardown**: Store the unsubscribe function returned by `obj.onValuesChange(...)` and invoke it when unloading a level to prevent stale callbacks mutating disposed Three.js objects.

## Performance Budget, Trade-offs & Verification

- **Never Ship `@theatre/studio` in Production**: The Studio UI bundle is substantial and intended purely for authoring. Always use dynamic `import('@theatre/studio')` behind a compile-time `import.meta.env.DEV` / `process.env.NODE_ENV === 'development'` guard and verify with a bundle analyzer.
- **Avoid Per-Frame Object Allocation in `onValuesChange`**: Reuse preallocated `THREE.Vector3` and `THREE.Color` instances inside `onValuesChange` callbacks; avoid calling `camera.updateProjectionMatrix()` unless `fov` actually changed.
- **Maintenance & Ecosystem Check**: Theatre.js core is mature and widely deployed for Three.js/R3F motion work, though check compatibility with newer React/R3F major versions if installing `@theatre/r3f` alongside React 19.
- **Verification Checklist**:
  - Run a production build (`npm run build`) and grep the output bundle to confirm `@theatre/studio` is absent.
  - Clear `localStorage` in an incognito window and verify cutscenes play accurately purely from the committed `cutscene-state.json`.
  - Confirm gameplay camera/input resumes cleanly both after full sequence completion and when a player skips a cutscene mid-way.

## Source & Licensing

- **Repository**: [https://github.com/theatre-js/theatre](https://github.com/theatre-js/theatre)
- **Live Site & Docs**: [https://www.theatrejs.com/](https://www.theatrejs.com/)
- **License**: Apache-2.0 — permissive for commercial and indie games, with explicit patent grant and notice preservation.
