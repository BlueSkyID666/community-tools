---
title: three-mesh-bvh
tagline: Fast Bounding Volume Hierarchy (BVH) acceleration for Three.js raycasting, spatial queries, character collision, SDF generation, and GPU path tracing.
kind: library
category: gameplay-physics
platforms:
  - threejs
  - webgpu
  - webgl
tags:
  - threejs
  - bvh
  - raycasting
  - collision
  - spatial-queries
  - sdf
  - webgpu
  - performance
license: MIT
repo_url: https://github.com/gkjohnson/three-mesh-bvh
demo_url: https://gkjohnson.github.io/three-mesh-bvh/raycast.html
image_url: https://repository-images.githubusercontent.com/118064695/a8c2ab80-b0ed-11eb-802d-a214c6690df5
install_cmd: npm install three-mesh-bvh
author:
  github: gkjohnson
  name: Garrett Johnson
  url: https://github.com/gkjohnson
verify_note: Reviewed gkjohnson/three-mesh-bvh API, BatchedMesh/WebWorker BVH build, shapecast, and WebGPU compute demos.
agent_prompt: |
  You are helping a game developer integrate three-mesh-bvh (https://github.com/gkjohnson/three-mesh-bvh) into a Three.js WebGL or WebGPU project.
  1. Read the repository README and MIT LICENSE first, and check the installed `three` version in `package.json` for peer compatibility.
  2. Ask the user which use case they need: accelerated raycasting (`acceleratedRaycast`), capsule/sphere character collision (`shapecast`), closest-point queries (`closestPointToPoint`), `BatchedMesh` support, WebWorker async BVH builds, or GPU/WebGPU shader BVH upload.
  3. Ask before modifying shared `THREE.BufferGeometry.prototype` / `THREE.Mesh.prototype` globals or installing packages.
  4. Wire `computeBoundsTree` / `disposeBoundsTree` cleanly, ensuring `raycaster.firstHitOnly = true` is set where appropriate and `disposeBoundsTree()` is called whenever geometries are torn down.
  5. For static level collision, merge static collider geometry into a single indexed `BufferGeometry` (or use `StaticGeometryGenerator` / `BatchedMesh`) so BVH traversal stays fast and allocation-free.
  6. Verify by benchmarking raycast or shapecast frame time on the actual level mesh and asserting hit coordinates match standard Three.js raycasting within floating-point tolerance.
capabilities:
  - webgpu-optimization
  - ray-tracing
  - spatial-acceleration
  - collision-detection
search_terms:
  - fast raycasting Three.js
  - BVH acceleration
  - mesh collision
  - WebGPU scene optimization
technology:
  - Three.js
  - TypeScript
  - JavaScript
threejs_integration: ready
feature_compat:
  bvh-raycast: native
  webgpu-compatible: native
related:
  - three-bvh-csg
  - three-gpu-pathtracer
  - instanced-mesh
  - meshoptimizer
---

> Open-source project by **[gkjohnson](https://github.com/gkjohnson)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Three.js's built-in `Raycaster` tests every triangle of a mesh linearly—fine for a handful of low-poly cubes, but catastrophic once a level hits 50,000+ triangles or needs AI line-of-sight checks, bullet hitscan, mouse hovering, or capsule-vs-mesh character movement at 60 fps.

**three-mesh-bvh** drops a high-performance Bounding Volume Hierarchy directly onto Three.js `BufferGeometry` and `BatchedMesh` instances. It turns brute-force `O(N)` triangle scans into `O(log N)` spatial queries—capable of casting hundreds of rays per frame against an 80,000-polygon mesh at 60 fps—and unlocks lightweight mesh-exact character controllers, triangle sculpting/painting, SDF baking, CSG (`three-bvh-csg`), and WebGPU/WebGL GPU path tracing (`three-gpu-pathtracer`) without pulling in a heavy WASM physics engine.

## Key Capabilities & Technical Architecture

- **Drop-In Accelerated Raycasting**: Patched onto `BufferGeometry.prototype.computeBoundsTree`, `disposeBoundsTree`, and `Mesh.prototype.raycast` (plus `BatchedMesh` equivalents). Setting `raycaster.firstHitOnly = true` prunes distant subtrees dynamically as soon as a closer hit is found.
- **General Spatial Queries (`shapecast`, `closestPointToPoint`, `intersectsBox`, `intersectsSphere`)**: Traverse the BVH with custom bounding-box intersection callbacks to implement capsule-vs-world character sliding, melee hitbox sweeps, sphere physics collisions, lasso selection, and decal projection.
- **Zero-Freeze Worker & Incremental Builds**: Supports generating BVHs off the main thread in a Web Worker (`GenerateMeshBVHWorker`) and compacting trees into tight typed-array buffers (`MeshBVH.serialize` / `deserialize`) so prebuilt level BVHs can be cached or streamed.
- **GPU & WebGPU Compute Ready**: Packs BVH nodes and triangle indices into GPU-friendly textures/storage buffers, powering real-time WebGPU compute SDF generation and GPU ray/path tracing directly from Three.js scenes.
- **Object Hierarchy & Skinned Support**: Includes `ObjectBVH` patterns for scene-level raycasting and frustum culling, plus refitting (`refit()`) for deforming meshes and `StaticGeometryGenerator` for baking complex hierarchies into a single collider BVH.

## Integration & Implementation Playbook

1. **Install & Register Prototypes**:
   ```js
   import * as THREE from 'three';
   import {
     computeBoundsTree,
     disposeBoundsTree,
     acceleratedRaycast,
   } from 'three-mesh-bvh';

   THREE.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree;
   THREE.BufferGeometry.prototype.disposeBoundsTree = disposeBoundsTree;
   THREE.Mesh.prototype.raycast = acceleratedRaycast;
   ```
2. **Build BVHs Once at Asset Load**: After loading a GLB level, merge static collidable meshes (stripping UVs/colors to save RAM) or iterate over interactive meshes and call `geometry.computeBoundsTree({ strategy: SAH })` for query-heavy static levels (higher build cost, fastest runtime traversal) or `CENTER` for fast dynamic rebuilds.
3. **Enable `firstHitOnly` for Gameplay Rays**: For hitscan weapons, ground-height probes, and AI vision rays, set `raycaster.firstHitOnly = true`. Only disable it when you intentionally need every penetrating intersection along a ray.
4. **Implement Capsule Character Collision with `shapecast`**: Transform the player's capsule segment into the level BVH's local space, call `bvh.shapecast({ intersectsBounds, intersectsTriangle })`, resolve penetrations iteratively with substeps, and transform the corrected position back to world space—avoiding full rigid-body engine overhead for platformers, FPS, and third-person exploration games.
5. **Clean Up GPU & JS Memory**: Always invoke `geometry.disposeBoundsTree()` alongside `geometry.dispose()` when unloading levels to avoid retaining large typed arrays.

## Performance Budget, Trade-offs & Verification

- **Build Time vs. Query Speed**: `CENTER` splitting builds in milliseconds on 100k-triangle meshes; `SAH` (Surface Area Heuristic) takes longer up front (offload to a Web Worker during loading screens or pre-serialize offline) but yields noticeably faster dense raycasting and GPU path tracing.
- **Index Buffer Mutation**: By default, `MeshBVH` reorders the geometry's `index` buffer in-place for cache-coherent leaf ranges. If another system depends on original triangle ordering (e.g., morph-target index maps or custom face IDs), pass `{ indirect: true }` so the BVH keeps its own indirection table instead of mutating `geometry.index`.
- **Dynamic Geometry Caveat**: `refit()` is fast when vertices move slightly without changing topology, but large deformations degrade tree quality over time—rebuild periodically or stick to rigid world transforms (`mesh.matrixWorld`) which require zero BVH rebuilds.
- **Verification Checklist**:
  - Compare `acceleratedRaycast` hit distances and face indices against stock Three.js `Mesh.prototype.raycast` on a test mesh (with non-uniform scale and rotated parents) to verify parity.
  - Toggle `MeshBVHHelper` in a debug overlay to confirm bounding boxes tightly wrap the intended collision geometry and aren't skewed by stray far-away vertices.
  - Profile frame time under peak load (e.g., 50+ AI sightlines + player capsule substeps) and confirm zero GC spikes by reusing `THREE.Vector3`, `THREE.Box3`, and `THREE.Line3` scratch objects inside `shapecast` callbacks.

## Source & Licensing

- **Repository**: [https://github.com/gkjohnson/three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh)
- **Live Examples & Docs**: [https://gkjohnson.github.io/three-mesh-bvh/raycast.html](https://gkjohnson.github.io/three-mesh-bvh/raycast.html)
- **License**: MIT — permissive for commercial and indie games.
