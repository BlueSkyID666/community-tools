---
title: three-gpu-pathtracer
tagline: Physically based GPU path tracing renderer for Three.js built on three-mesh-bvh for studio lighting previews, material validation, and photoreal baking.
kind: library
category: rendering-lighting
platforms:
  - threejs
  - webgl
tags:
  - threejs
  - path-tracing
  - raytracing
  - pbr
  - webgpu
  - webgl
  - rendering
  - lighting
license: MIT
repo_url: https://github.com/gkjohnson/three-gpu-pathtracer
demo_url: https://gkjohnson.github.io/three-gpu-pathtracer/index.html
image_url: https://raw.githubusercontent.com/gkjohnson/three-gpu-pathtracer/main/docs/banner.webp
install_cmd: npm install three-gpu-pathtracer three-mesh-bvh
author:
  github: gkjohnson
  name: Garrett Johnson
  url: https://github.com/gkjohnson
verify_note: Reviewed gkjohnson/three-gpu-pathtracer WebGPU/WebGL path tracer API, gotchas, and R3F integration notes.
agent_prompt: |
  You are helping a game developer integrate three-gpu-pathtracer (https://github.com/gkjohnson/three-gpu-pathtracer) into a Three.js lookdev viewer, screenshot/turntable tool, or offline light/render pipeline.
  1. Read the repository README, `src/webgpu/API.md` (or WebGL API docs for the installed release), and MIT LICENSE first.
  2. Check the exact installed versions of `three`, `three-mesh-bvh`, and `three-gpu-pathtracer`—upstream notes that WebGPU path tracer APIs track `three-mesh-bvh` tightly, so lock compatible versions.
  3. Ask the user whether they need progressive interactive lookdev (pause/orbit reset), headless beauty-shot/video rendering, or a `BlurredEnvMapGenerator` setup for faster HDR convergence.
  4. Ask before adding dependencies, changing renderer initialization (`WebGPURenderer` vs `WebGLRenderer`), or overwriting existing scene files.
  5. Audit scene materials so assets use `MeshStandardMaterial` or `MeshPhysicalMaterial`, enable ACESFilmic tone mapping, and call `pathTracer.updateCamera()` / `setScene()` cleanly whenever the camera or scene graph changes.
  6. Verify by rendering a convergent multi-sample test frame of a PBR glTF asset and confirming lighting, reflections, glass transmission, and environment MIS match expectations without NaN fireflies.
capabilities:
  - global-illumination
  - ray-tracing
  - reflections
  - lighting-post-processing
search_terms:
  - Three.js path tracing
  - photorealistic rendering
  - progressive GI
  - accurate reflections refractions
technology:
  - Three.js
  - WebGL
  - GLSL
  - TypeScript
threejs_integration: adaptation
feature_compat:
  threejs-webgl: native
  webgpu: experimental
related:
  - directed-lighting
  - three-mesh-bvh
  - rtxgi
  - postprocessing
---

> Open-source project by **[gkjohnson](https://github.com/gkjohnson)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Rasterized real-time lighting in browser games relies on approximations—shadow-map cascades, screen-space reflections, and prefiltered environment probes. When developing stylized or realistic 3D assets, building a game store/inventory viewer, capturing marketing stills, or verifying that your PBR materials actually obey energy conservation, having a ground-truth physically based path tracer directly inside Three.js eliminates round-trips to Blender Cycles.

**three-gpu-pathtracer** brings progressive GPU path tracing straight into Three.js on top of `three-mesh-bvh`. It supports full `MeshStandardMaterial` and `MeshPhysicalMaterial` (clearcoat, transmission, sheen, iridescence, anisotropy), HDR environment multiple importance sampling (MIS), area/spot/directional/point lights, physical depth of field, and denoising/upscaling—making it ideal for Directed Games lookdev workbenches, automated asset QA thumbnails, photo modes, and turntable capture pipelines.

## Key Capabilities & Technical Architecture

- **BVH-Accelerated GPU Ray Traversal**: Flattens Three.js scene meshes into a unified GPU BVH via `three-mesh-bvh` and traces multi-bounce indirect diffuse, specular, and transmissive light paths progressively across frames.
- **Full Three.js PBR Parity**: Evaluates `MeshStandardMaterial` and `MeshPhysicalMaterial` parameters, normal/roughness/metalness/emissive maps, and glTF 2.0 material extensions so lookdev matches real-time raster materials as closely as physics allows.
- **Lighting & Camera Realism**: Supports HDR equirectangular environment maps with Multiple Importance Sampling (MIS), `RectAreaLight`, `SpotLight`, `DirectionalLight`, and `PointLight`, plus thin-lens depth of field and `BlurredEnvMapGenerator` to accelerate convergence when sharp reflections aren't critical.
- **WebGPU Compute Evolution & R3F Support**: Active architecture leverages `THREE.WebGPURenderer` compute shaders (`three-gpu-pathtracer/webgpu`) alongside React Three Fiber bindings (`three-gpu-pathtracer/r3f`), while prior releases target WebGL2 fragment-shader path tracing.

## Integration & Implementation Playbook

1. **Pin Compatible Versions**: Because `three-gpu-pathtracer` couples tightly to internal `three-mesh-bvh` and Three.js structures (especially on the `three/webgpu` track), lock exact versions in `package.json` after verifying compatibility against the repo's README and CI workflow.
2. **Initialize Renderer & Path Tracer**:
   ```js
   import * as THREE from 'three/webgpu';
   import { WebGPUPathTracer } from 'three-gpu-pathtracer/webgpu';

   const renderer = new THREE.WebGPURenderer({ antialias: true });
   renderer.toneMapping = THREE.ACESFilmicToneMapping;
   await renderer.init();

   const pathTracer = new WebGPUPathTracer(renderer);
   pathTracer.setScene(scene, camera);
   ```
3. **Accumulate Samples & Reset on Interaction**: Call `pathTracer.renderSample()` inside your animation loop. Whenever OrbitControls moves the camera, call `pathTracer.updateCamera()` to reset accumulation; when swapping a GLB asset or toggling lights, call `pathTracer.setScene(scene, camera)` or targeted material/light update helpers.
4. **Use Dual-Mode Rendering in Games**: Keep standard raster rendering active while the player moves or orbits, then switch seamlessly to progressive path tracing for **Photo Mode**, **Item Inspection**, **Title Screens**, or **Headless Asset Thumbnail Generation**.
5. **Accelerate Convergence**: For noisy indoor or glossy HDRI scenes, pre-filter the environment with `BlurredEnvMapGenerator` (e.g., roughness `0.35`) or clamp extreme sample luminance to tame fireflies while keeping sample counts low.

## Performance Budget, Trade-offs & Verification

- **Not a 60 fps Action-Game Renderer**: Progressive path tracing needs dozens to hundreds of accumulated samples per static camera frame for noise-free indirect lighting. Use it for static/slow-moving cameras, photo modes, lookdev tools, and offline video/thumbnail baking rather than twitch gameplay.
- **Material & API Gotchas**:
  - Only `MeshStandardMaterial` and `MeshPhysicalMaterial` are supported; custom `ShaderMaterial` / `MeshToonMaterial` nodes will not trace natively.
  - Analytical lights (`SpotLight`, `DirectionalLight`, `PointLight`) require MIS enabled, and emissive meshes may need explicit importance sampling or higher sample budgets to avoid variance noise.
  - Scene rebuilds (`setScene`) re-upload geometry and BVH buffers—avoid calling `setScene` every frame.
- **Verification Checklist**:
  - Test against a known glTF PBR reference asset (e.g., metallic/roughness grid or glass bottle) and verify progressive sample counter advances cleanly without WebGPU/WebGL validation errors.
  - Confirm camera orbit resets accumulation immediately with zero ghosting from previous frames.
  - Verify memory disposal when swapping scenes repeatedly in an asset viewer so GPU buffers and texture atlases do not leak.

## Source & Licensing

- **Repository**: [https://github.com/gkjohnson/three-gpu-pathtracer](https://github.com/gkjohnson/three-gpu-pathtracer)
- **Live Demos**: [https://gkjohnson.github.io/three-gpu-pathtracer/index.html](https://gkjohnson.github.io/three-gpu-pathtracer/index.html)
- **License**: MIT — permissive for commercial games, lookdev viewers, and asset rendering tools.
