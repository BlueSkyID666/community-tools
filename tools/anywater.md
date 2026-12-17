---
title: AnyWater
tagline: Cross-renderer ocean rendering, buoyant cameras, underwater caustics, and synchronized wave studies for Three.js, Blender, and Unreal Engine.
kind: tool
category: worlds-terrain
platforms:
  - threejs
  - webgl
  - unreal
  - universal
tags:
  - ocean
  - water
  - threejs
  - webgl
  - unreal
  - blender
  - buoyancy
  - caustics
license: Unspecified
engine_version: Three.js 0.180.0 (WebGL 2), Blender 5.2, Unreal Engine 5.8
repo_url: https://github.com/apekshik/anywater
demo_url: https://youtube.com/shorts/p63khmeav7g
image_url: https://raw.githubusercontent.com/apekshik/anywater/main/media/encounter.jpg
install_cmd: git clone https://github.com/apekshik/anywater.git && cd anywater && npm ci && npm test
author:
  github: apekshik
  name: Apekshik Panigrahi
  url: https://github.com/apekshik
verify_note: Reviewed apekshik/anywater Three.js WebGL 2 FFT ocean & underwater dive shaders (web/fft.js, web/dive.js, interactions/physics.mjs), Blender 5.2 bake/shader scripts, Unreal Engine 5.8 HLSL/Python generators, and verification checks; noted no root LICENSE file (embedded Three.js r180 and Ultra Water notices are MIT; orca/beluga GLBs are CC0).
agent_prompt: |
  Help me evaluate, run, or adapt apekshik/anywater (https://github.com/apekshik/anywater) for my ocean rendering, underwater caustics, or buoyancy project.

  1. Brief me first on the repository's licensing and prerequisites: there is currently no root LICENSE file (see `NOTICES.md`—embedded Three.js r180 and Ultra Water notices are MIT, and `orca.glb`/`beluga.glb` are CC0), so flag that I should confirm licensing with the author before bundling original code into a commercial game.
  2. Read `README.md`, `BUILD.md`, `REFERENCES.md`, `NOTICES.md`, and `interactions/README.md` before installing packages or modifying files.
  3. Ask which part I want to use or study:
     - Live Three.js WebGL 2 4-cascade FFT ocean (`index.html`, `web/fft.js`, `profiles.json`) and 9-probe buoyant camera;
     - Underwater descent with Snell's window, total internal reflection, projected caustic rays, and RGB Beer-Lambert volumetric attenuation (`Dive.html`, `web/dive.js`);
     - One-way boat hydrostatics (175-column hull solver) and seawall wave-impact spray (`interactions/physics.mjs`, `interactions/demo.js`);
     - Procedural Unreal Engine 5.8 HLSL ocean (`unreal/presets.py`, `unreal/detail.hlsl`) or Blender 5.2 Cycles ocean (`blender/scripts/`).
  4. Preserve the documented coordinate conventions across renderers (Three.js metres Y-up, Blender metres Z-up, Unreal centimetres X-forward) and note that WebGL 2 floating-point render targets are required for the live FFT and underwater dive shaders (or port shaders to TSL/WGSL for WebGPU).
  5. Ask before running `npm ci`, downloading large release caches (`Matched-Three.zip` / `v0.2.0` scene ZIPs), or modifying build scripts. Verify a local checkout with `npm test` (Playwright live + compare checks), `node interactions/test.mjs`, and `python tests/check_match.py`.
capabilities:
  - ocean-water
  - fluid-simulation
  - shader-vfx
  - lighting-post-processing
  - worlds-terrain
  - gameplay-physics
search_terms:
  - realistic ocean water
  - underwater caustics
  - "Snell's window refraction"
  - buoyant camera
  - boat buoyancy physics
  - Three.js FFT ocean
  - Unreal Engine 5 ocean HLSL
  - Blender ocean shader
  - cross-renderer wave sync
  - seawall wave splash
technology:
  - Three.js
  - WebGL
  - GLSL
  - HLSL
  - Unreal Engine
  - Blender
  - Python
  - JavaScript
threejs_integration: adaptation
feature_compat:
  threejs-webgl: native
  webgpu-tsl: requires-port
  underwater-caustics: webgl-only
  buoyancy-physics: native
  unreal-hlsl: native
related:
  - directed-ocean
  - webgpu-ocean
  - crest
  - threejs-skills
benchmarks: "4-cascade GPU FFT ocean (Harbor/Windsea/Squall), 1.38 cm max cross-renderer height transfer error across 24M samples, 175-column boat buoyancy."
---

> Open-source ocean rendering and cross-renderer wave study by **[Apekshik Panigrahi](https://github.com/apekshik)**. Listed in the Directed Games open-source toolkit with full upstream attribution. **License note:** The repository has no root `LICENSE` file; see [`NOTICES.md`](https://github.com/apekshik/anywater/blob/main/NOTICES.md) (embedded Three.js r180 and Ultra Water portions are MIT, and the included `orca.glb` / `beluga.glb` meshes are CC0). Confirm licensing with the author before bundling original code in commercial projects.

## Overview & Why It Matters for Directed Games

**AnyWater** is a cross-renderer ocean engineering study that reproduces the exact same sea state, buoyant camera motion, underwater refraction, and volumetric light shafts across **Three.js (WebGL 2)**, **Blender 5.2 (Cycles)**, and **Unreal Engine 5.8**—complete with standalone zero-build browser demos, procedural UE5 HLSL generators, a hydrostatic boat/seawall prototype, and quantitative cross-renderer verification checks.

For Directed Games creators working on ocean scenes alongside **Directed Ocean** or porting water techniques to Three.js / WebGPU, AnyWater is a practical reference for:
- **Live 4-cascade GPU FFT ocean** (`Harbor`, `Windsea`, `Squall` presets) with an analytic fallback, click-to-splash wave impulses, and a 9-probe virtual hull buoyant camera.
- **Underwater optics & waterline crossings** featuring Snell's window (~97° refracted sky cone at IOR 1.333), total internal reflection, projected caustic light fields, and per-channel RGB Beer-Lambert raymarched volumetric shafts.
- **Boat buoyancy & seawall spray** via a standalone 175-column hydrostatic hull solver and wave-impact sheet/droplet emitter (`interactions/physics.mjs`).
- **Repeatable cross-renderer verification** measuring 1.38 cm max height transfer error across 24,084,480 sampled vertices (`verification/surface.json`) and underwater detail correlation across renderers (`film/encounter/ceiling_check.py`).

## Technical Architecture & Key Source Files

- **Live Browser FFT Ocean & Buoyant Camera:** [`web/fft.js`](https://github.com/apekshik/anywater/blob/main/web/fft.js), [`web/vendor/sea.js`](https://github.com/apekshik/anywater/blob/main/web/vendor/sea.js), [`profiles.json`](https://github.com/apekshik/anywater/blob/main/profiles.json), and standalone [`index.html`](https://github.com/apekshik/anywater/blob/main/index.html) run a four-cascade GPU FFT simulation (derived from `glory-or-death` / Ultra Water) with dawn panorama sky reflections, procedural multi-scale foam lace and capillary ripples, click splash displacement, and a 10×1 float render-target probe strip driving 9-probe camera buoyancy.
- **Underwater Dive, Snell's Window & Caustic Light Shafts:** [`web/dive.js`](https://github.com/apekshik/anywater/blob/main/web/dive.js), [`Dive.html`](https://github.com/apekshik/anywater/blob/main/Dive.html), and [`REFERENCES.md`](https://github.com/apekshik/anywater/blob/main/REFERENCES.md) share one mesh for both above-water and submerged faces, project refracted sunlight onto a virtual plane 2.8 m below mean sea level using additive triangle-Jacobian caustic concentration, and raymarch 14 jittered samples through the light field with RGB exponential attenuation (`exp(-path * vec3(.365, .112, .074))`).
- **Breakwater Hydrostatics & Wave Impacts:** [`interactions/physics.mjs`](https://github.com/apekshik/anywater/blob/main/interactions/physics.mjs), [`interactions/demo.js`](https://github.com/apekshik/anywater/blob/main/interactions/demo.js), and [`interactions/test.mjs`](https://github.com/apekshik/anywater/blob/main/interactions/test.mjs) implement `Hull.advance` (175 hydrostatic columns with 5 semi-implicit substeps on a 5.2 m workboat) and `Break.advance` (seawall sheet breakup, ballistic droplets, and returning foam seeding).
- **Synchronized Cross-Renderer Ocean & Orca Encounter:** [`blender/scripts/bake.py`](https://github.com/apekshik/anywater/blob/main/blender/scripts/bake.py), [`blender/scripts/build.py`](https://github.com/apekshik/anywater/blob/main/blender/scripts/build.py), [`unreal/presets.py`](https://github.com/apekshik/anywater/blob/main/unreal/presets.py), [`unreal/detail.hlsl`](https://github.com/apekshik/anywater/blob/main/unreal/detail.hlsl), [`web/sync.js`](https://github.com/apekshik/anywater/blob/main/web/sync.js), and [`film/encounter/`](https://github.com/apekshik/anywater/tree/main/film/encounter) pack ~30 m × 30 m near-field wave displacement, whitecap history, and spray timing with a transition to 35 shared analytical waves in the far field, plus procedural UE 5.8 Geometry Script + HLSL live presets requiring no external Fab assets.

## Quick Start & Integration Playbook

1. **Try the Zero-Build Browser Studies:** Clone the repo and open `index.html` (live Harbor / Windsea / Squall ocean), `Dive.html` (12-second underwater descent with WebGL 2 + float render targets), or `Compare.html` (side-by-side renderer wipe) directly in desktop Chrome.
2. **Build & Run Verification Tests:** Requires Node.js 20+, Chrome, and Python 3.11+:
   ```sh
   git clone https://github.com/apekshik/anywater.git
   cd anywater
   npm ci
   npm run build
   npm test
   node interactions/test.mjs
   ```
3. **Preserve Coordinate Conventions When Porting:**
   - **Three.js:** Metres, Y-up
   - **Blender:** Metres, Z-up
   - **Unreal Engine:** Centimetres, X-forward
4. **Unreal Engine 5.8 Procedural Live Ocean (No Baked Cache Required):** Enable the built-in **Python Editor Script Plugin**, **Editor Scripting Utilities**, and **Geometry Script** plugins in a blank UE 5.8 project, run `unreal/presets.py` via Execute Python Script to generate `/Game/AnyWaterCore` (`L_AnyWater` + procedural HLSL materials), and audit package boundaries with `unreal/check_dependencies.py` (`AW_CHECK_OK`).
5. **Porting to WebGPU / TSL:** The browser demos target Three.js `0.180.0` on **WebGL 2** (`ShaderMaterial` + `WebGLRenderTarget` with `FloatType`/`HalfFloatType`). When adapting the caustic projection, Snell's window underside shading, or 9-probe camera buoyancy into a Three.js WebGPU/TSL project, keep the separable probe-strip readback pattern and port the GLSL fragments to TSL/WGSL.

## Performance Budget, Trade-offs & Verification

- **Runtime Requirements:** The live ocean uses a 4-cascade GPU FFT with a simpler analytic fallback; `Dive.html` and `Matched.html` require WebGL 2 with floating-point render targets. The optional recorded replay (`Matched-Three.zip`) reads ~1 GB of baked wave/spray data locally, and the v0.2.0 orca encounter packs are standalone downloads (`146 MB` Three.js, `898 MB` UE 5.8, `1.44 GB` Blender 5.2).
- **Physics Scope:** The Breakwater boat/seawall solver is one-way coupled (surface drives hull and splash without reflected waves, deck flooding, or free horizontal drift).
- **Built-in Verification Suite:**
  - `npm test` (`tests/live.cjs`, `tests/compare.cjs`) — exercises profile switching, splash impulses, buoyancy, mobile layout, fallback rendering, and comparison playback in Playwright.
  - `node interactions/test.mjs` — runs headless hydrostatic hull and seawall physics checks without requiring the recorded ocean bake.
  - `python tests/check_match.py` — validates cross-renderer camera/surface transfer accuracy (`verification/surface.json`: max error `1.38 cm`, RMS `0.79–1.02 cm` over 24M samples).

## Source & Licensing

- **Repository:** https://github.com/apekshik/anywater
- **Showcase Film:** https://youtube.com/shorts/p63khmeav7g
- **Build Guide & Scene Comparison:** [`BUILD.md`](https://github.com/apekshik/anywater/blob/main/BUILD.md) · [`film/encounter/SCENES.md`](https://github.com/apekshik/anywater/blob/main/film/encounter/SCENES.md)
- **Releases (v0.2.0 Orca Encounter / v0.1.0 Drift):** https://github.com/apekshik/anywater/releases/tag/v0.2.0
- **Licensing & Notices:** No root `LICENSE` file; see [`NOTICES.md`](https://github.com/apekshik/anywater/blob/main/NOTICES.md) (MIT for bundled Three.js r180 and Ultra Water notices; CC0 for `orca.glb` and `beluga.glb`).
