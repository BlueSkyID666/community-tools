---
title: three-geospatial
tagline: Modular Three.js libraries for physically based atmospheric scattering, volumetric clouds, and planetary-scale geospatial rendering in WebGL and WebGPU.
kind: library
category: rendering-lighting
platforms:
  - threejs
  - webgl
  - webgpu
tags:
  - threejs
  - atmosphere
  - volumetric-clouds
  - geospatial
  - webgpu
  - sky-rendering
  - lighting
  - flight-sim
license: MIT
repo_url: https://github.com/takram-design-engineering/three-geospatial
demo_url: https://takram-design-engineering.github.io/three-geospatial
image_url: https://media.githubusercontent.com/media/takram-design-engineering/three-geospatial/main/packages/clouds/docs/fuji.jpg
install_cmd: npm install @takram/three-atmosphere @takram/three-geospatial
author:
  github: takram-design-engineering
  name: Takram Design Engineering
  url: https://github.com/takram-design-engineering
verify_note: Reviewed takram-design-engineering/three-geospatial packages (@takram/three-atmosphere, three-clouds, core, effects) and WebGPU node-based transition.
agent_prompt: |
  You are helping a game developer integrate takram-design-engineering/three-geospatial (https://github.com/takram-design-engineering/three-geospatial) into a Three.js open-world, flight-sim, space, or geospatial scene.
  1. Read the repository README, package-specific READMEs (`packages/atmosphere`, `packages/clouds`, `packages/core`), and MIT LICENSE first.
  2. Check whether the user's project runs Three.js `WebGLRenderer` (with `pmndrs/postprocessing`) or `THREE.WebGPURenderer` (TSL node-based pipeline): upstream is actively rewriting packages for WebGPU nodes (`atmosphere` and `core` support WebGPU, while `clouds` is transitioning and the WebGPU API differs from the legacy WebGL shader-chunk API).
  3. Ask which modules are needed (`@takram/three-atmosphere` for Bruneton precomputed atmospheric scattering, `@takram/three-clouds` for volumetric clouds, `@takram/three-geospatial` for ellipsoid/ECEF coordinates) and whether the scene is planetary-scale or local flat-earth scale.
  4. Ask before adding npm packages, installing peer dependencies (`postprocessing` for WebGL), or modifying camera near/far planes and lighting rigs.
  5. Wire synchronized sun/moon directions (optionally via `astronomy-engine`), sky/aerial perspective, and camera-relative precision (avoiding float32 jitter at planetary coordinates).
  6. Verify across sunrise, noon, sunset, and high-altitude/orbital camera elevations—checking horizon smoothness, aerial perspective depth alignment, and GPU frame time.
capabilities:
  - atmospheric-scattering
  - volumetric-clouds
  - dynamic-sky
  - aerial-perspective
  - planetary-rendering
search_terms:
  - realistic weather
  - photorealistic sky
  - Rayleigh Mie scattering
  - Three.js clouds
  - orbital to ground atmosphere
  - flight sim sky
technology:
  - Three.js
  - TypeScript
  - WebGPU
  - WebGL
  - TSL
threejs_integration: ready
feature_compat:
  atmospheric-scattering: native
  aerial-perspective: native
  volumetric-clouds: experimental
  3d-tiles: native
related:
  - solstice
  - cloud-lab
  - directed-lighting
  - threejs-skills
benchmarks: "Precomputed Bruneton atmosphere LUTs native on WebGPURenderer; @takram/three-clouds WebGPU rewrite in progress."
---

> Open-source project by **[takram-design-engineering](https://github.com/takram-design-engineering)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Open-world adventures, flight simulators, mech/drone sandboxes, orbital-to-surface space games, and digital-twin city builders live or die on believable skies and atmospheric depth. Basic cubemap skyboxes break the instant a player climbs into the clouds or watches a dynamic sunset, while naive distance fog flattens distant mountains instead of tinting them with realistic Rayleigh and Mie aerial perspective.

**three-geospatial** is a modular suite of production-grade Three.js rendering packages originally built for a Web GIS engine. Rather than locking you into a monolithic globe framework, it lets Directed Games teams cherry-pick **physically based Precomputed Atmospheric Scattering (`@takram/three-atmosphere`)**, **geospatial volumetric clouds (`@takram/three-clouds`)**, and **WGS84/ellipsoid math (`@takram/three-geospatial`)**—and pair them seamlessly with Three.js, React Three Fiber, or `3d-tiles-renderer`.

## Key Capabilities & Technical Architecture

The monorepo publishes focused, composable npm packages:

- **`@takram/three-atmosphere`**: Implements physically based precomputed atmospheric scattering (transmittance, scattering, and irradiance LUTs) supporting ground-level views through orbital space, accurate sun/moon lighting, sky domes, and depth-aware aerial perspective on scene geometry.
- **`@takram/three-clouds`**: Real-time geospatial volumetric cloud raymarching with dynamic lighting, multi-scattering approximation, cloud shadows, and altitude-aware rendering—built to harmonize with the atmosphere package.
- **`@takram/three-geospatial` (core)** & **`@takram/three-geospatial-effects`**: Fundamental geospatial coordinate/ellipsoid utilities (ECEF, geodetic transforms, camera-relative rendering helpers) and post-processing utilities.
- **Active WebGPU / TSL Node Rewrite**: Upstream has completed WebGPU node-based support for `atmosphere` and `core` (delivering faster LUT generation, crepuscular rays/volumetric light shafts, geometry-based lens glare, transparent/transmission support, and TAA), with `clouds` actively migrating. The node-based WebGPU API is intentionally distinct from the legacy WebGL shader-chunk API—always pick the branch matching your renderer.

## Integration & Implementation Playbook

1. **Choose Your Renderer Track First**:
   - **WebGPU (`THREE.WebGPURenderer` / TSL)**: Consult `packages/atmosphere/WEBGPU.md` and `packages/core/WEBGPU.md` in the upstream repo for the modern node-based API (`three-geospatial-webgpu` Storybook).
   - **WebGL (`THREE.WebGLRenderer`)**: Pair `@takram/three-atmosphere` (and optionally `@takram/three-clouds`) with `pmndrs/postprocessing` `EffectComposer` using `HalfFloatType` HDR buffers and `ToneMappingEffect`.
2. **Align World Scale & Precision**: For local open-world games (e.g., 4 km × 4 km island), map your world origin to a chosen surface point on the ellipsoid (`Ellipsoid.WGS84`) so players stay near `(0, 0, 0)` in float32 camera space—eliminating vertex jitter while retaining realistic curved-earth horizons and aerial perspective.
3. **Drive Dynamic Time-of-Day**: Feed sun and moon direction vectors into the atmosphere light and sky passes (either from a simple game-clock solar arc or astronomically accurate ephemerides via `astronomy-engine`). Update directional light color/intensity and indirect irradiance automatically as the sun approaches the horizon.
4. **Integrate Depth Correctly**: Ensure the depth buffer passed to aerial perspective and volumetric clouds matches your camera's `near`/`far` range (and logarithmic depth buffer setting if rendering planetary scales from ground to orbit).

## Performance Budget, Trade-offs & Verification

- **Volumetric Cloud Cost**: Atmospheric LUT scattering is very fast (a few texture lookups per pixel), whereas volumetric clouds raymarch per pixel and can dominate fragment time on mobile or integrated GPUs. Expose cloud resolution scaling (e.g., half-res temporal reprojection) and step-count quality presets in your graphics settings.
- **API Migration Awareness**: Upstream notes that the newer WebGPU node-based architecture will eventually supersede the legacy WebGL shader-chunk API (while retaining WebGL fallback via Three.js TSL). Pin minor versions in `package.json` and check release notes before upgrading.
- **Asset Size & Git LFS**: If cloning the monorepo directly for local Storybook testing, note that upstream stores binary LUT/example assets in Git LFS (`git lfs pull`). Published npm packages include only what you need for runtime.
- **Verification Checklist**:
  - Sweep sun elevation from `+60°` (noon) through `0°` (golden hour/sunset) to `-10°` (twilight) and verify smooth exposure transitions without sky clipping or hard horizon seams.
  - Inspect distant terrain and tall buildings to confirm aerial perspective depth aligns cleanly with mesh silhouettes (no halo artifacts around foreground objects).
  - Profile frame time with and without `@takram/three-clouds` at 1080p and confirm quality toggles keep 60 fps on mid-range hardware.

## Source & Licensing

- **Repository**: [https://github.com/takram-design-engineering/three-geospatial](https://github.com/takram-design-engineering/three-geospatial)
- **Live Storybook & Demos**: [https://takram-design-engineering.github.io/three-geospatial](https://takram-design-engineering.github.io/three-geospatial)
- **License**: MIT — permissive for commercial and indie games.
