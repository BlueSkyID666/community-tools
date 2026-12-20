---
title: THREE-CustomShaderMaterial
tagline: Cleanly extend Three.js built-in WebGL PBR materials with custom GLSL vertex/fragment shaders without fragile onBeforeCompile string patching.
kind: library
category: shaders-vfx
platforms:
  - threejs
  - webgl
tags:
  - threejs
  - webgl
  - glsl
  - shaders
  - pbr-materials
  - custom-shader
  - vfx
  - react-three-fiber
license: MIT
repo_url: https://github.com/FarazzShaikh/THREE-CustomShaderMaterial
demo_url: ""
image_url: https://raw.githubusercontent.com/FarazzShaikh/THREE-CustomShaderMaterial/main/assets/caustics-demo.png
install_cmd: npm install three-custom-shader-material
author:
  github: FarazzShaikh
  name: Faraz Shaikh
  url: https://github.com/FarazzShaikh
verify_note: Reviewed FarazzShaikh/THREE-CustomShaderMaterial vanilla and R3F APIs, csm_* injection variables, patchMap overrides, and MeshDepthMaterial shadow pairing.
agent_prompt: |
  You are helping a game developer integrate THREE-CustomShaderMaterial (https://github.com/FarazzShaikh/THREE-CustomShaderMaterial) into a Three.js WebGL or React Three Fiber project.
  1. Read the repository README and MIT LICENSE first, and check the installed `three` version and renderer (`WebGLRenderer` vs. `WebGPURenderer`). Important: THREE-CustomShaderMaterial targets Three.js `WebGLRenderer` GLSL materials; if the project is already on `WebGPURenderer`, advise using Three.js Shading Language (TSL) / `MeshStandardNodeMaterial` instead.
  2. Ask the user which base material they want to extend (`MeshStandardMaterial`, `MeshPhysicalMaterial`, `MeshLambertMaterial`, `PointsMaterial`, etc.) and whether their effect displaces vertices (requiring a paired `customDepthMaterial` for accurate shadows).
  3. Ask before installing `three-custom-shader-material` or replacing existing shared materials across the scene.
  4. Use the vanilla entry (`import CustomShaderMaterial from 'three-custom-shader-material/vanilla'`) for plain Three.js projects and default React export for R3F, wiring reserved outputs (`csm_Position`, `csm_Normal`, `csm_DiffuseColor`, `csm_Roughness`, `csm_Metalness`, `csm_Emissive`) instead of mutating raw Three.js internals unless `patchMap` is truly required.
  5. For vertex-displaced meshes that cast shadows (wind-blown foliage, water waves, terrain), pair the mesh with a second `CustomShaderMaterial` extending `THREE.MeshDepthMaterial` (`depthPacking: THREE.RGBADepthPacking`) sharing the exact same vertex shader and uniforms.
  6. Verify in Spector.js or browser console that shaders compile cleanly with zero GLSL warnings, shadows match displaced silhouettes, and materials are disposed cleanly on unload.
capabilities:
  - shader-vfx
  - lighting-post-processing
  - textures-materials
search_terms:
  - extend Three.js PBR material
  - custom vertex fragment shader
  - stylized water foliage shader
technology:
  - Three.js
  - WebGL
  - TypeScript
threejs_integration: adaptation
feature_compat:
  threejs-webgl: native
  webgpu-tsl: unsupported
related:
  - threejs-skills
  - three-js
  - postprocessing
---

> Open-source project by **[FarazzShaikh](https://github.com/FarazzShaikh)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

In Three.js WebGL games, writing a raw `ShaderMaterial` throws away everything that makes modern 3D scenes look cohesive—PBR environment reflections, shadow reception, fog, skinning, instancing, morph targets, normal mapping, and ACES tone mapping. Historically, keeping those features meant hacking `material.onBeforeCompile` with brittle `shader.vertexShader.replace('#include <begin_vertex>', ...)` string patches that break quietly across Three.js upgrades.

**THREE-CustomShaderMaterial (CSM)** eliminates that boilerplate by wrapping any built-in Three.js WebGL material (`MeshStandardMaterial`, `MeshPhysicalMaterial`, `MeshLambertMaterial`, `MeshDepthMaterial`, `PointsMaterial`) with a clean, declarative set of reserved GLSL variables (`csm_Position`, `csm_Normal`, `csm_DiffuseColor`, `csm_Roughness`, `csm_Emissive`). You write only your gameplay effect—dissolve masks, triplanar terrain blending, stylized wind sway, procedural snow accumulation, or holographic rims—while Three.js handles the entire PBR lighting and shadow pipeline automatically.

## Key Capabilities & Technical Architecture

- **Drop-In Extension of Built-In Three.js Materials**: Subclasses `MeshStandardMaterial`, `MeshPhysicalMaterial`, `MeshPhongMaterial`, `MeshLambertMaterial`, `MeshBasicMaterial`, `MeshMatcapMaterial`, `MeshDepthMaterial`, `MeshDistanceMaterial`, and `PointsMaterial`, preserving every standard property (`map`, `normalMap`, `envMapIntensity`, `roughness`, `skinning`, `instancedMesh`).
- **Declarative `csm_*` Output Variables**: Override specific stages cleanly without memorizing internal Three.js shader chunk names:
  - **Vertex**: `csm_Position`, `csm_PositionRaw`, `csm_Normal`, `csm_PointSize`.
  - **Fragment**: `csm_DiffuseColor` (albedo/alpha before PBR lighting), `csm_FragColor` (post-lighting final color override), `csm_Roughness`, `csm_Metalness`, `csm_Emissive`, `csm_Bump`, `csm_Clearcoat`, `csm_Iridescence`, `csm_AO`.
- **Custom `patchMap` Escape Hatch**: When an advanced VFX shader needs to inject custom GLSL into a specific Three.js `#include` anchor not covered by default `csm_*` variables, `patchMap` provides structured, readable chunk replacement without writing manual `onBeforeCompile` hooks.
- **Vanilla Three.js & React Three Fiber Entrypoints**: Ships both a zero-React vanilla export (`three-custom-shader-material/vanilla`) and a declarative R3F component export (`three-custom-shader-material`), sharing identical shader semantics.
- **Seamless Shadow Synchronization**: Pairs cleanly with `MeshDepthMaterial` + `RGBADepthPacking` (and `MeshDistanceMaterial` for point-light shadows) so vertex-displaced foliage, waves, and animated VFX cast accurate real-time shadows.

## Integration & Implementation Playbook

1. **Install Package**:
   ```bash
   npm install three-custom-shader-material
   ```
2. **Extend `MeshStandardMaterial` in Vanilla Three.js**:
   ```ts
   import * as THREE from 'three';
   import CustomShaderMaterial from 'three-custom-shader-material/vanilla';

   const uniforms = {
     uTime: { value: 0 },
     uDissolve: { value: 0.25 },
   };

   const vertexShader = /* glsl */ `
     uniform float uTime;
     varying vec3 vWorldPos;
     void main() {
       vec3 pos = position;
       pos.y += sin(pos.x * 2.0 + uTime * 2.0) * 0.15;
       csm_Position = pos;
       vWorldPos = (modelMatrix * vec4(pos, 1.0)).xyz;
     }
   `;

   const fragmentShader = /* glsl */ `
     uniform float uDissolve;
     varying vec3 vWorldPos;
     void main() {
       float mask = fract(sin(dot(floor(vWorldPos.xz * 4.0), vec2(12.9898, 78.233))) * 43758.5453);
       if (mask < uDissolve) discard;
       csm_Roughness = clamp(0.25 + mask * 0.5, 0.0, 1.0);
     }
   `;

   const material = new CustomShaderMaterial({
     baseMaterial: THREE.MeshStandardMaterial,
     vertexShader,
     fragmentShader,
     uniforms,
     color: new THREE.Color('#88c0d0'),
     roughness: 0.4,
     metalness: 0.1,
   });
   ```
3. **Sync Shadows for Vertex-Displaced Meshes**: Attach a matching `customDepthMaterial` using the exact same `vertexShader` and `uniforms` object:
   ```ts
   mesh.customDepthMaterial = new CustomShaderMaterial({
     baseMaterial: THREE.MeshDepthMaterial,
     vertexShader,
     uniforms,
     depthPacking: THREE.RGBADepthPacking,
   });
   ```
4. **Recompute Normals When Displacing Strongly**: If your vertex shader significantly bends or ripples surfaces (water, flags, terrain), compute analytical derivatives or finite-difference tangents in the vertex shader and assign `csm_Normal` so PBR specular highlights and directional shadows react accurately to the deformed surface.
5. **Share Uniform References & Cache Programs**: Pass a stable `cacheKey` (if needed) and share a single `CustomShaderMaterial` instance across identical props—never instantiate a new `CustomShaderMaterial` per enemy or particle, as each unique shader program triggers an expensive WebGL shader compilation stall.

## Performance Budget, Trade-offs & Verification

- **WebGLRenderer Only (Not WebGPU/TSL)**: `THREE-CustomShaderMaterial` compiles patched GLSL for Three.js `WebGLRenderer`. If your game uses Three.js `WebGPURenderer` (or plans an imminent WebGPU migration), prefer Three.js's built-in **TSL (Three.js Shading Language)** with `MeshStandardNodeMaterial`, which compiles natively to both WGSL and GLSL.
- **Shader Compilation Hitches**: Extending `MeshStandardMaterial` / `MeshPhysicalMaterial` compiles a full PBR program variant. Pre-warm materials with `renderer.compile(scene, camera)` during loading screens and avoid spawning new CSM shader strings mid-gameplay.
- **Three.js Version Coupling**: Because CSM maps `csm_*` markers onto Three.js internal GLSL chunks, test shader compilation whenever bumping major `three` releases (e.g., r160 -> r170+).
- **Verification Checklist**:
  - Confirm zero GLSL compilation or uniform-location errors in browser DevTools and verify the expanded GLSL in Spector.js.
  - Check that vertex-displaced meshes cast shadows matching their animated silhouettes (no static ghost shadows) when `customDepthMaterial` is attached.
  - Confirm `material.dispose()` and `customDepthMaterial.dispose()` are called when unloading levels or swapping VFX shaders.

## Source & Licensing

- **Repository**: [https://github.com/FarazzShaikh/THREE-CustomShaderMaterial](https://github.com/FarazzShaikh/THREE-CustomShaderMaterial)
- **License**: MIT — permissive for commercial, studio, and indie games.
