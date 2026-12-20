---
title: EZ-Tree
tagline: Deterministic procedural 3D tree generator and Three.js library with presets, bark/leaf shaders, wind sway, and GLB export.
kind: tool
category: worlds-terrain
platforms:
  - threejs
  - webgl
  - webgpu
tags:
  - threejs
  - procedural
  - foliage
  - trees
  - terrain
  - worlds
  - vegetation
  - gltf-export
license: MIT
repo_url: https://github.com/dgreenheck/ez-tree
demo_url: https://www.eztree.dev/
image_url: https://github.com/user-attachments/assets/cb5f5edd-3e1b-453d-925f-734965126b17
install_cmd: npm install @dgreenheck/ez-tree
author:
  github: dgreenheck
  name: Dan Greenheck
  url: https://github.com/dgreenheck
verify_note: Reviewed dgreenheck/ez-tree @dgreenheck/ez-tree Tree class, presets, recursive branch/leaf parameters, and eztree.dev GLB export workflow.
agent_prompt: |
  You are helping a game developer integrate EZ-Tree (https://github.com/dgreenheck/ez-tree) into a Three.js WebGL or WebGPU game.
  1. Read the repository README and MIT LICENSE first, and decide with the developer whether trees should be generated procedurally at runtime (`@dgreenheck/ez-tree`) or authored in `eztree.dev` and exported as static/LOD `.glb` assets.
  2. Ask the user about their biome species, target triangle budget per tree, wind-animation needs, and whether trees will be instanced across a large forest (e.g., via `InstancedMesh` or `InstancedMesh2`).
  3. Ask before installing `@dgreenheck/ez-tree` or modifying terrain scatter and asset-loading modules.
  4. Instantiate `new Tree()`, load a preset (`tree.loadPreset('Oak Medium')`) or JSON options config with deterministic `seed`, call `tree.generate()`, and reuse the generated `branchesMesh` and `leavesMesh` geometries across instanced variations rather than generating hundreds of unique meshes at runtime.
  5. Tune `branch.levels`, `sections`, `segments`, and `leaves.count` to match the game's vertex and alpha-overdraw budget, and dispose geometries/materials cleanly when unloading biomes.
  6. Verify by inspecting triangle counts per tree variant, checking shadow-map alpha cutout quality on leaves, and profiling frame time across a full forest canopy.
capabilities:
  - foliage-vegetation
  - procedural-trees
  - wind-simulation
search_terms:
  - Three.js procedural trees
  - realistic trees
  - forest foliage
  - tree generator
technology:
  - Three.js
  - JavaScript
  - WebGL
threejs_integration: ready
feature_compat:
  threejs-geometry: native
  wind-shader: requires-port
related:
  - living-trees
  - procthreetree
  - terrain3d-scatter
  - directed-desert
---

> Open-source project by **[dgreenheck](https://github.com/dgreenheck)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Sourcing cohesive, game-ready vegetation for browser 3D worlds is notoriously painful: marketplace tree packs often weigh 50+ MB per species, carry mismatched art styles, lack clean LODs, or suffer from broken alpha-tested foliage normals. Meanwhile, writing a recursive branch-and-canopy generator from scratch burns weeks on cylinder seam stitching and UV unwrapping.

**EZ-Tree** solves both halves of the problem as an interactive browser authoring studio (`eztree.dev`) and an installable Three.js library (`@dgreenheck/ez-tree`). It generates deterministic, photorealistic or stylized 3D trees directly as `THREE.Group` hierarchies—complete with multi-level branching, gnarliness, gravity/wind force bias, PBR bark maps, billboarded leaf cards, and instant `.glb` export—letting indie teams produce infinite biome variations at tiny runtime or asset-pack footprints.

## Key Capabilities & Technical Architecture

- **Deterministic Seeded Recursive Branching**: Controls trunk and child branch `levels`, `sections`, `segments`, `taper`, `gnarliness`, `twist`, `start` heights, and directional `force` vectors so identical seeds reproduce identical trees across multiplayer clients or save files.
- **Built-In Species Presets & JSON Configs**: Ships curated presets (`Oak`, `Pine`, `Ash`, `Aspen`, `Bush` in Small/Medium/Large tiers) and serializes every parameter as compact JSON—replacing multi-megabyte meshes with a few kilobytes of procedural parameters.
- **Configurable Leaf Cards & Alpha Cutouts**: Supports multiple leaf textures (`oak`, `pine`, `ash`, `aspen`), single or double-crossed billboard quads (`billboard`), size variance, tinting, and `alphaTest` thresholds for crisp shadow casting without translucent sorting artifacts.
- **Seamless Three.js Native Output**: `Tree` subclasses `THREE.Group` directly with distinct `branchesMesh` and `leavesMesh` children, making it trivial to extract their `BufferGeometry` and `Material` for GPU instancing (`InstancedMesh` / `InstancedMesh2`), custom wind vertex shaders, or custom stylized toon materials.
- **Dual Workflow (Runtime Library + Offline GLB Studio)**: Generate procedural hero trees in-engine with `@dgreenheck/ez-tree`, or sculpt 3–5 hero + LOD variants visually at `eztree.dev`, export to `.glb`, and run them through `gltf-transform` for zero-CPU-startup forest streaming.

## Integration & Implementation Playbook

1. **Generate Procedural Tree Variants in Three.js**:
   ```ts
   import * as THREE from 'three';
   import { Tree } from '@dgreenheck/ez-tree';

   const oak = new Tree();
   oak.loadPreset('Oak Medium');
   oak.options.seed = 4207;
   oak.options.branch.levels = 3;
   oak.options.leaves.count = 10;
   oak.generate();

   oak.castShadow = true;
   oak.receiveShadow = true;
   oak.position.set(12, 0, -8);
   scene.add(oak);
   ```
2. **Generate 3–5 Species Variants & Instance Forests**: Never call `new Tree().generate()` 5,000 times for a forest! Generate 3–5 seeded variations per biome at load time (or bake them offline to `.glb`), then scatter thousands of instances with randomized Y-rotation and scale using `THREE.InstancedMesh` or `@three.ez/instanced-mesh` (one instanced batch for `branchesMesh` and one for `leavesMesh`).
3. **Create Matching LOD Tiers from the Same Seed**: Keep the exact same `seed` and `branch.length`/`angle` while lowering `branch.sections`, `branch.segments`, and `branch.levels` (e.g., `levels: 2` with slightly larger `leaves.size` and fewer `leaves.count`) to build cohesive LOD1/LOD2 meshes that match the hero silhouette.
4. **Wire Alpha-Tested Leaf Shadows**: Ensure `leavesMesh.material.alphaTest` is tuned (e.g., `0.4–0.5`) and, if using custom wind displacement in `onBeforeCompile` or TSL, apply the same vertex sway to `customDepthMaterial` so tree shadows sway in lockstep with foliage.
5. **Clean Up Procedural Buffers**: When regenerating a tree live in an editor or unloading a biome, dispose previous `branchesMesh.geometry`, `leavesMesh.geometry`, and materials to keep GPU memory flat.

## Performance Budget, Trade-offs & Verification

- **Triangle & Overdraw Explosion at High Levels**: Increasing `branch.levels` to 4 with high `children` counts grows geometry exponentially and creates dense overlapping alpha-tested leaf quads that punish mobile fragment shaders. Start from `Small` or `Medium` presets and monitor triangle counts (`geometry.index.count / 3`) before shipping.
- **Runtime Generation vs. Pre-Baked GLB**: Generating 3–5 trees on startup takes tens of milliseconds and saves megabytes of download size, whereas baking offline via `eztree.dev` + `gltf-transform` allows offline mesh simplification, KTX2 texture compression, and zero main-thread generation work on low-end phones.
- **Collision Proxies**: Procedural canopies have thousands of leaf triangles—never feed `leavesMesh` into physics or `three-mesh-bvh` character collision. Extract a simple cylinder/capsule collider from the trunk radius and height instead.
- **Verification Checklist**:
  - Inspect `branchesMesh` and `leavesMesh` triangle counts for each preset and enforce a strict per-tree budget (e.g., `< 8k` tris for hero trees, `< 2k` tris for mid-range forest instancing).
  - View the canopy against bright sky and directional shadows to confirm `alphaTest` eliminates white fringes and solid-quad shadow artifacts.
  - Test deterministic reproducibility by regenerating the same JSON config + `seed` across sessions and confirming identical bounding boxes.

## Source & Licensing

- **Repository**: [https://github.com/dgreenheck/ez-tree](https://github.com/dgreenheck/ez-tree)
- **Live Interactive Generator**: [https://www.eztree.dev/](https://www.eztree.dev/)
- **License**: MIT — permissive for commercial and indie games.
