---
title: three-vrm
tagline: Official Three.js loader and runtime for VRM 0.0 and 1.0 humanoid avatars with MToon shaders, blendshapes, gaze, and spring bones.
kind: library
category: rigging-animation
platforms:
  - threejs
  - webgl
  - webgpu
tags:
  - threejs
  - vrm
  - avatars
  - humanoid
  - animation
  - toon-shader
  - spring-bones
  - gltf
license: MIT
repo_url: https://github.com/pixiv/three-vrm
demo_url: ""
image_url: https://raw.githubusercontent.com/pixiv/three-vrm/dev/three-vrm.png
install_cmd: npm install @pixiv/three-vrm
author:
  github: pixiv
  name: pixiv Inc.
  url: https://github.com/pixiv
verify_note: Reviewed pixiv/three-vrm VRMLoaderPlugin, VRM 0.0/1.0 humanoid retargeting, expressionManager, springBoneManager, and MToonMaterial.
agent_prompt: |
  You are helping a game developer integrate @pixiv/three-vrm (https://github.com/pixiv/three-vrm) into a Three.js WebGL or WebGPU game.
  1. Read the repository README, migration notes (VRM 0.0 vs. 1.0), and MIT LICENSE first, and verify the installed `three` version in `package.json`.
  2. Ask the user which VRM capabilities they need: loading user-supplied or bundled `.vrm` avatars, animation retargeting (Mixamo/VRMA/FBX onto `vrm.humanoid`), facial expressions & lip-sync (`expressionManager`), look-at tracking, secondary hair/cloth physics (`springBoneManager`), or WebGPU `MToonNodeMaterial`.
  3. Ask before installing `@pixiv/three-vrm` or modifying the project's `GLTFLoader` pipeline and character rig classes.
  4. Register `new VRMLoaderPlugin(parser)` on `GLTFLoader`, apply `VRMUtils.removeUnnecessaryVertices` / `VRMUtils.combineSkeletons` / `VRMUtils.combineMorphs` on load for draw-call and memory savings, call `VRMUtils.rotateVRM0(vrm)` when normalizing legacy VRM 0.0 facing direction, and invoke `vrm.update(delta)` every frame.
  5. Ensure clean teardown with `VRMUtils.deepDispose(vrm.scene)` when swapping avatars so textures, skeletons, and MToon shaders do not leak VRAM.
  6. Verify by testing both a VRM 1.0 and VRM 0.0 model (if user-uploaded avatars are supported), confirming forward orientation, spring-bone stability under frame drops, expression blending, and draw-call counts.
capabilities:
  - skeletal-rigging
  - animation-export
  - hair-groom
  - character-realism
  - cloth-simulation
  - procedural-cities
  - living-cities
search_terms:
  - character animation
  - skeletal rigging
  - realistic hair
  - character hair
  - realistic cloth
  - garment simulation
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
technology:
  - Three.js
  - WebGL
  - WebGPU
  - Blender
threejs_integration: ready
related:
  - hunyuan3d-part
  - acl
  - magicarticulate
  - ozz-animation
---

> Open-source project by **[pixiv](https://github.com/pixiv)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Integrating expressive humanoid characters into browser games usually turns into a brittle web of inconsistent skeleton bone names, broken facial morph targets, missing hair/skirt physics, and mismatched anime/stylized shaders across every model exported from Blender or VRoid Studio.

**three-vrm** (`@pixiv/three-vrm`) is the official Three.js runtime for the open **VRM** glTF 2.0 humanoid avatar standard (supporting both legacy VRM 0.0 and modern VRM 1.0). Drop in any `.vrm` character—authored in VRoid Studio, Blender, or Unity—and immediately gain a normalized humanoid rig for animation retargeting, standardized facial expressions and lip-sync visemes, real-time eye/head `lookAt`, spring-bone hair/clothing physics, and cel-shaded `MToonMaterial` rendering right out of the box.

## Key Capabilities & Technical Architecture

- **Unified VRM 0.0 & VRM 1.0 Support via `GLTFLoader`**: Registers cleanly as a `VRMLoaderPlugin` on Three.js's standard `GLTFLoader`, automatically parsing VRM extensions, metadata/license flags, humanoid definitions, and materials into `gltf.userData.vrm`.
- **Normalized Humanoid Rig (`vrm.humanoid`)**: Maps arbitrary artist bone hierarchies to a canonical humanoid skeleton (`getNormalizedBoneNode`, `getRawBoneNode`), allowing a single Mixamo, VRMA (`@pixiv/three-vrm-animation`), or procedural IK animation library to drive every VRM character regardless of authoring tool.
- **Facial Expressions & Lip-Sync (`vrm.expressionManager`)**: Standardizes named expressions (`happy`, `angry`, `sad`, `relaxed`, `blink`, `blinkLeft`, `blinkRight`) and vowel visemes (`aa`, `ih`, `ou`, `ee`, `oh`) across morph targets and material UV/color animations.
- **Secondary Physics (`vrm.springBoneManager`)**: Simulates spring-damper chains with sphere and capsule colliders for hair strands, ribbons, capes, and skirts directly inside `vrm.update(delta)`.
- **Stylized `MToonMaterial` & Optimization Helpers**: Ships Three.js-native MToon shading (two-tone diffuse ramp, rim lighting, matcaps, parametric outlines, plus WebGPU node-material support via `@pixiv/three-vrm-materials-mtoon`) alongside `VRMUtils` helpers (`removeUnnecessaryVertices`, `combineSkeletons`, `combineMorphs`, `deepDispose`) to shrink avatar draw calls and VRAM.

## Integration & Implementation Playbook

1. **Register `VRMLoaderPlugin` & Optimize on Load**:
   ```ts
   import * as THREE from 'three';
   import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
   import { VRMLoaderPlugin, VRMUtils, type VRM } from '@pixiv/three-vrm';

   const loader = new GLTFLoader();
   loader.register((parser) => new VRMLoaderPlugin(parser));

   let activeVrm: VRM | null = null;

   loader.load('/assets/avatars/hero.vrm', (gltf) => {
     const vrm = gltf.userData.vrm as VRM;

     // Optimize geometry, skeletons, and morph targets
     VRMUtils.removeUnnecessaryVertices(gltf.scene);
     VRMUtils.combineSkeletons(gltf.scene);
     VRMUtils.combineMorphs(vrm);

     // Normalize legacy VRM 0.0 models so +Z facing matches VRM 1.0
     VRMUtils.rotateVRM0(vrm);

     vrm.scene.traverse((obj) => {
       obj.frustumCulled = false; // prevent skinned-mesh premature culling
     });

     activeVrm = vrm;
     scene.add(vrm.scene);
   });
   ```
2. **Update Spring Bones, Humanoid & Expressions Every Frame**:
   ```ts
   // Inside animation loop (clamp delta to keep spring bones stable)
   const dt = Math.min(clock.getDelta(), 0.05);
   if (activeVrm) {
     activeVrm.expressionManager?.setValue('blink', blinkWeight);
     activeVrm.lookAt && (activeVrm.lookAt.target = camera);
     activeVrm.update(dt);
   }
   ```
3. **Retarget Animations with `@pixiv/three-vrm-animation` or Mixamo**: Use `@pixiv/three-vrm-animation` (`.vrma` clips) or map normalized humanoid bone rotations onto `vrm.humanoid.getNormalizedBoneNode(boneName)` and always call `vrm.update(dt)` after `mixer.update(dt)` so normalized pose transfers to raw skinned bones.
4. **Respect VRM Metadata for User-Generated Avatars**: If your game lets players upload custom `.vrm` files, inspect `vrm.meta` (`licenseName`, `commercialUssageName` / `commercialUsage`, `allowAntisocialOrHateUsage`) to honor avatar creator permissions.
5. **Deep Dispose on Avatar Swap**: Call `scene.remove(vrm.scene)` followed by `VRMUtils.deepDispose(vrm.scene)` before loading another character to free skinned geometries, morph textures, and shader programs.

## Performance Budget, Trade-offs & Verification

- **Skinned Mesh Draw Calls & Morph Targets**: Unoptimized VRoid exports often ship 15–30 separate materials, dozens of morph targets, and 4K textures. Running `VRMUtils.combineSkeletons(gltf.scene)` and `VRMUtils.combineMorphs(vrm)` is critical for multiplayer lobbies with 10+ simultaneous avatars.
- **Spring-Bone Explosions on Tab Switch**: Large `delta` spikes (e.g., returning from a background tab) can destabilize spring-bone Verlet integration. Always clamp `dt` to `<= 0.05` seconds and call `vrm.springBoneManager?.reset()` immediately after teleporting a character across the map.
- **Skinned Mesh Frustum Culling**: Because Three.js computes bounding spheres in bind pose, animated characters walking away from their origin can flicker out unless you either update bounding volumes or disable `frustumCulled` on skinned meshes (while culling at the character-root level).
- **Verification Checklist**:
  - Load both a VRM 0.0 and VRM 1.0 sample avatar and verify `VRMUtils.rotateVRM0(vrm)` aligns both to the same forward axis.
  - Teleport an avatar 100 units and confirm `springBoneManager.reset()` prevents hair/skirt stretching artifacts.
  - Swap avatars 10 times in a row while watching `renderer.info.memory.textures` and `geometries` to verify `VRMUtils.deepDispose` leaves zero leaks.

## Source & Licensing

- **Repository**: [https://github.com/pixiv/three-vrm](https://github.com/pixiv/three-vrm)
- **License**: MIT — permissive for commercial and indie games.
