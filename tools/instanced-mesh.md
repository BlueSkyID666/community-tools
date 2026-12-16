---
title: InstancedMesh2 (three.ez)
tagline: Drop-in enhanced Three.js InstancedMesh with per-instance frustum culling, BVH raycasting, LODs, radix sorting, and skinning.
kind: library
category: rendering-lighting
platforms:
  - threejs
  - webgpu
  - webgl
tags:
  - threejs
  - instancing
  - culling
  - lod
  - bvh
  - performance
  - webgpu
  - rendering
license: MIT
repo_url: https://github.com/agargaro/instanced-mesh
demo_url: https://agargaro.github.io/instanced-mesh/
image_url: ""
install_cmd: npm install @three.ez/instanced-mesh
author:
  github: agargaro
  name: Andrea Gargaro
  url: https://github.com/agargaro
verify_note: Reviewed agargaro/instanced-mesh InstancedMesh2 API, BVH frustum culling, multi-LOD/shadow LOD, radix sorting, and WebGPU support.
agent_prompt: |
  You are helping a game developer integrate @three.ez/instanced-mesh (https://github.com/agargaro/instanced-mesh) into a Three.js WebGL or WebGPU game.
  1. Read the repository README and MIT LICENSE first, and verify the installed `three` version in `package.json` against `@three.ez/instanced-mesh` compatibility notes.
  2. Ask the user what scene workload they are optimizing: dense static foliage/props (with BVH + LOD), dynamic animated crowds/projectiles, transparent sorted billboards, or pickable instanced entities.
  3. Ask before installing packages or replacing existing `THREE.InstancedMesh` / scene-graph groups in the codebase.
  4. Configure `new InstancedMesh2(geometry, material, { capacity, createEntities, renderer })`, populate transforms via `addInstances()`, call `computeBVH()` for large static distributions, and wire `addLOD()` / `addShadowLOD()` where silhouette complexity justifies mesh simplification.
  5. Enable `sortObjects = true` only for transparent materials (or opaque front-to-back early-Z when overdraw is heavy), and keep `createEntities: false` unless per-instance `Object3D`-like ergonomics are explicitly needed.
  6. Verify by logging `renderer.info.render.triangles` and `calls` while panning the camera across the world to confirm frustum culling, LOD transitions, and accurate BVH raycast hits.
capabilities:
  - lighting-post-processing
  - global-illumination
  - foliage-vegetation
  - wind-simulation
  - reflections
  - character-realism
  - skeletal-rigging
  - procedural-cities
search_terms:
  - photorealistic lighting
  - real-time rendering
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
  - WebGPU
  - WebGL
threejs_integration: ready
related:
  - tinybvh
  - drei
  - kajiya
  - spark
---
> Open-source project by **[agargaro](https://github.com/agargaro)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Stock `THREE.InstancedMesh` collapses draw calls, but it ships with major blind spots for real game worlds: the entire batch is either culled or drawn as a single monolith, raycasting linearly tests every instance, transparent instances cannot be depth-sorted, and there is no built-in LOD switching or per-instance visibility toggling. Rendering a forest of 50,000 trees or an asteroid belt with stock `InstancedMesh` still burns millions of off-screen vertex transformations every frame.

**InstancedMesh2 (`@three.ez/instanced-mesh`)** solves these bottlenecks in a single Three.js-native class. It adds per-instance frustum culling backed by an internal spatial BVH, multi-level geometry and shadow LODs, fast radix sorting for transparent or early-Z opaque passes, per-instance visibility/opacity/uniforms, dynamic capacity growth, and instanced skeletal animation—giving browser games AAA-style GPU instancing without custom engine forks.

## Key Capabilities & Technical Architecture

- **BVH-Accelerated Frustum Culling & Raycasting**: Calling `computeBVH()` organizes instance bounding boxes into a spatial hierarchy so off-screen regions are culled in sub-millisecond time and mouse/gameplay raycasts skip irrelevant instances completely.
- **Multi-Level Geometry & Shadow LODs**: Register progressively simplified meshes and cheaper materials via `addLOD(geometry, material, distance)` and separate shadow-caster LODs via `addShadowLOD(...)`, slashing vertex and shadow-map cost across open worlds.
- **Radix Depth Sorting**: Sorts visible instances per frame with a high-speed radix sort (`sortObjects = true`) for artifact-free alpha-blended foliage/particles or front-to-back opaque rendering to maximize GPU Early-Z rejection.
- **Per-Instance Visibility, Opacity & Custom Uniforms**: Toggle individual instances without rebuilding matrix buffers (`setVisibilityAt`), drive per-instance shader state with `initUniformsPerInstance` and `setUniformAt`, and dynamically expand or shrink instance counts at runtime.
- **Optional Entity Ergonomics & Instanced Skinning**: Set `createEntities: true` to manipulate instances through familiar `position`, `quaternion`, and `scale` wrappers (`updateMatrix()`), and render animated crowds via GPU bone-matrix textures.

## Integration & Implementation Playbook

1. **Create and Populate `InstancedMesh2` with LODs**:
   ```ts
   import * as THREE from 'three';
   import { InstancedMesh2 } from '@three.ez/instanced-mesh';

   const trees = new InstancedMesh2(highPolyGeo, barkAndLeafMat, {
     capacity: 20000,
     createEntities: false,
     renderer,
   });

   trees.castShadow = true;
   trees.receiveShadow = true;
   trees.addLOD(midPolyGeo, barkAndLeafMat, 45);
   trees.addLOD(billboardGeo, impostorMat, 120);
   trees.addShadowLOD(midPolyGeo, 30);

   trees.addInstances(20000, (obj, index) => {
     obj.position.set(
       (Math.random() - 0.5) * 600,
       0,
       (Math.random() - 0.5) * 600
     );
     obj.rotation.y = Math.random() * Math.PI * 2;
     obj.scale.setScalar(0.8 + Math.random() * 0.5);
   });

   trees.computeBVH();
   scene.add(trees);
   ```
2. **Choose Static vs. Dynamic BVH Strategy**: Build `computeBVH()` once for static props, terrain scatter, and city buildings. For moving swarms where every instance updates every frame, disable BVH or set `bvh` margin padding so minor movements do not force constant tree rebuilds.
3. **Configure Custom Per-Instance Shader Uniforms**: Use `initUniformsPerInstance({ fragment: { hitFlash: 'float' } })` alongside material injection (or TSL/WebGPU nodes) to drive damage flashes, team colors, or growth timers without splitting draw calls.
4. **Integrate with Raycasting**: Standard `THREE.Raycaster.intersectObject(trees)` automatically leverages the internal instance BVH (and pairs seamlessly with `three-mesh-bvh` on the underlying `BufferGeometry` for triangle-level hits).
5. **Dispose Cleanly**: Call `trees.dispose()` when unloading zones to free internal matrix textures, index buffers, LOD lists, and BVH nodes.

## Performance Budget, Trade-offs & Verification

- **Memory Footprint of `createEntities`**: Enabling `createEntities: true` allocates a lightweight JS proxy object per instance. Keep it `false` for 100,000+ static grass blades and only enable it for interactive props or dynamic units under ~10,000 instances.
- **Matrix Texture Uploads**: `InstancedMesh2` stores instance matrices in GPU textures/buffers (`DataTexture` / WebGPU storage buffers) rather than fixed vertex attributes so sparse visible subsets can be drawn via an indirection index buffer. Avoid calling full matrix updates on static instances every frame.
- **WebGL2 vs. WebGPU Parity**: Confirm your `three` version matches the release notes when targeting `WebGPURenderer` and TSL materials, as texture/storage-buffer bindings evolve alongside Three.js releases.
- **Verification Checklist**:
  - Rotate the camera 360° across an instanced field and confirm `renderer.info.render.triangles` drops sharply as frustum culling and LOD distances engage.
  - Inspect shadow maps with a debug camera to verify `addShadowLOD()` reduces shadow pass triangle counts without visual popping.
  - Raycast against distant and overlapping instances and verify `intersection.instanceId` maps back to the expected logical entity.

## Source & Licensing

- **Repository**: [https://github.com/agargaro/instanced-mesh](https://github.com/agargaro/instanced-mesh)
- **Live Examples & Docs**: [https://agargaro.github.io/instanced-mesh/](https://agargaro.github.io/instanced-mesh/)
- **License**: MIT — permissive for commercial and indie games.
