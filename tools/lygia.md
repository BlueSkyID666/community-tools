---
title: LYGIA Shader Library
tagline: Granular, cross-platform shader function library spanning GLSL, WGSL, HLSL, Metal, and CUDA for procedural materials, noise, SDFs, lighting, and VFX.
kind: library
category: shaders-vfx
platforms:
  - universal
  - threejs
  - webgpu
  - webgl
  - unity
  - godot
  - unreal
tags:
  - shaders
  - glsl
  - wgsl
  - hlsl
  - sdf
  - procedural-vfx
  - webgpu
  - threejs
license: ""
repo_url: https://github.com/patriciogonzalezvivo/lygia
demo_url: https://lygia.xyz
image_url: ""
install_cmd: npm install lygia
author:
  github: patriciogonzalezvivo
  name: Patricio Gonzalez Vivo
  url: https://github.com/patriciogonzalezvivo
verify_note: Reviewed patriciogonzalezvivo/lygia multi-language shader modules and flagged upstream license verification requirement.
agent_prompt: |
  You are helping a game developer integrate shader functions from the LYGIA Shader Library (https://github.com/patriciogonzalezvivo/lygia) into a Three.js, WebGPU (WGSL), WebGL (GLSL), Unity, Godot, or Unreal project.
  1. IMPORTANT: Read the repository README and upstream LICENSE file first—LYGIA's GitHub metadata does not list a single standard SPDX identifier, so verify exact commercial/redistribution license terms (e.g., Prosperity/Patron or dual-licensing clauses if present) with the user before vendoring or shipping code in a commercial title.
  2. Ask which shading language (`glsl`, `wgsl`, `hlsl`, `msl`) and categories the user needs (e.g., `generative/` noise/fBm/Worley, `sdf/` primitives and operations, `lighting/` PBR/BRDF/envMap, `color/` spaces & tonemapping, `filter/` blur/edge, `animation/` easing).
  3. Ask before installing `lygia`, modifying Vite/bundler GLSL/WGSL import plugins (such as `vite-plugin-glsl`), or overwriting existing shaders.
  4. Bundle only the exact granular shader files locally via build-time `#include` resolution—never fetch shader source files from `https://lygia.xyz` over the network at runtime in a shipped game.
  5. Keep shader precision, uniform naming, and coordinate conventions consistent with Three.js (`ShaderMaterial` / `onBeforeCompile` / WebGPU WGSL custom compute or render shaders).
  6. Verify by compiling the resolved shader with zero GLSL/WGSL validation warnings and rendering a deterministic visual test of the effect.
capabilities:
  - shader-vfx
  - lighting-post-processing
  - weather-precipitation
  - wind-simulation
  - ocean-water
  - fluid-simulation
  - procedural-terrain
  - hydraulic-erosion
search_terms:
  - real-time shaders
  - visual effects
  - realistic weather
  - dynamic weather
  - realistic water
  - ocean waves
  - procedural terrain
  - erosion landscape
  - realistic vegetation
  - procedural foliage
technology:
  - Three.js
  - WebGPU
  - WebGL
  - Unity
  - Godot
  - Unreal Engine
  - WGSL
  - GLSL
threejs_integration: ready
related:
  - godot-voxel
  - threejs-conference
  - tiny-cuda-nn
  - manifold
---

> Open-source project by **[patriciogonzalezvivo](https://github.com/patriciogonzalezvivo)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Every indie 3D game eventually needs custom shaders—stylized water ripples, simplex/Worley noise terrain blending, SDF decals and UI shapes, custom PBR BRDF tweaks, screen-space dithering, color-space conversions (sRGB, OKLab, HSV), or separable Gaussian/box blurs. Re-implementing and debugging math functions across WebGL (GLSL), WebGPU (WGSL), Unity (HLSL), and Godot wastes days and invites subtle precision bugs.

**LYGIA** is one of the largest granular, multi-language shader libraries in existence, providing modular, single-purpose functions mirrored across **GLSL, WGSL, HLSL, Metal, WESL, and CUDA**. Instead of forcing a monolithic material framework, LYGIA lets Directed Games developers and coding agents include only the exact functions they need—dropping clean noise, SDF, lighting, math, and filter primitives straight into Three.js, WebGPU compute shaders, or native engines.

## Key Capabilities & Technical Architecture

- **Ultra-Granular Module Tree**: Every function lives in its own focused file organized by domain—`math/`, `space/`, `color/` (LUTs, tone mapping, OKLab, blend modes), `generative/` (simplex, Perlin, Worley, curl noise, fBm), `sdf/` (2D/3D primitives, smooth unions, outlines), `lighting/` (GGX, Burley diffuse, Fresnel, Gooch, toon, IBL), `filter/` (bilateral, Gaussian, Sobel, Kuwahara), `sample/`, and `animation/` (easing curves).
- **True Cross-Language Parity**: Identical directory paths with language-specific extensions (`.glsl`, `.wgsl`, `.hlsl`, `.msl`) allow shader prototypes written for a Three.js WebGL slice to port smoothly to WebGPU WGSL, Unity URP/HDRP, Unreal Custom HLSL nodes, or Godot.
- **Zero-Dependency Include Pattern**: Works with standard bundler shader preprocessors (`vite-plugin-glsl`, `glslify`, custom WGSL/WESL resolvers) as well as npm (`lygia`) or Git submodules so shaders compile statically into your app bundle.
- **Broad Ecosystem Examples**: Maintained reference starters for Three.js, React Three Fiber, Unity, Unreal Engine, OpenFrameworks, and ComfyUI.

## Integration & Implementation Playbook

1. **Audit License Terms First**: Before vendoring LYGIA files into a commercial game, read the repository's `LICENSE` file in full to confirm whether your project qualifies under the free tier or requires a commercial license.
2. **Resolve Includes at Build Time (Never Runtime CDN)**:
   - Install `npm install lygia` (or add a Git submodule) and pair with a bundler plugin like `vite-plugin-glsl` (for Three.js WebGL GLSL) or a static WGSL include preprocessor for WebGPU.
   - Avoid runtime `fetch("https://lygia.xyz/...")` shader resolvers in shipped games—network-fetched shader includes break offline play, add startup latency, and create external availability risk.
3. **Import Only What You Use**:
   ```glsl
   #include "lygia/generative/snoise.glsl"
   #include "lygia/color/palette/spectral.glsl"
   #include "lygia/lighting/fresnel.glsl"
   ```
   Granular includes keep compiled shader instruction counts lean and prevent driver compile stutters.
4. **Customize Behavior via `#define` Overrides**: Many LYGIA functions support preprocessor macros (such as `FBM_OCTAVES`, `RANDOM_SCALE`, or `TONEMAP_FNC`) defined *before* the `#include` line so you can tune iteration counts and quality tiers for mobile vs. desktop builds without forking library source.
5. **Pair with Three.js `ShaderMaterial` or WebGPU WGSL**: Use `.glsl` modules in Three.js `ShaderMaterial` / `RawShaderMaterial` / `onBeforeCompile`, and `.wgsl` modules directly in raw WebGPU pipelines or `WGSL` `wgslFn` nodes inside Three.js TSL.

## Performance Budget, Trade-offs & Verification

- **Compile Time & Register Pressure**: Chaining deep multi-octave procedural noise or multi-tap Kuwahara/bilateral filters inside a fragment shader can spike GPU register usage and trigger slow ANGLE/D3D shader compilation on first draw. Always tune `#define` octave/tap counts for target mobile hardware and pre-compile critical materials during loading screens (`renderer.compileAsync`).
- **Precision Qualifiers on Mobile WebGL**: Verify `highp float` is set where world-space noise or hash functions run; `mediump` hash functions exhibit visible grid banding at coordinates beyond `±100`.
- **Verification Checklist**:
  - Confirm zero runtime HTTP calls to `lygia.xyz` in the browser Network tab after production bundling.
  - Validate GLSL/WGSL compilation cleanly with zero driver warnings across WebGL2 and WebGPU backends.
  - Benchmark fragment frame time on an integrated or mobile GPU with `#define` quality tiers (e.g., 3 vs. 6 fBm octaves) before locking defaults.

## Source & Licensing

- **Repository**: [https://github.com/patriciogonzalezvivo/lygia](https://github.com/patriciogonzalezvivo/lygia)
- **Website & Explorer**: [https://lygia.xyz](https://lygia.xyz)
- **License**: **Custom / Unspecified SPDX in GitHub metadata** — verify the exact upstream `LICENSE` file in `patriciogonzalezvivo/lygia` (including any commercial-use or Prosperity/Patron terms) before shipping or redistributing LYGIA modules in a commercial game.
