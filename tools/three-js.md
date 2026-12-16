---
title: Three.js
tagline: Leading WebGPU and WebGL 3D engine featuring GPU-culled meshlet LODs, BatchedMesh multi-draw, TSL dual-backend shaders, and VXGI.
kind: library
category: rendering-lighting
platforms:
  - threejs
  - webgpu
  - webgl
tags:
  - threejs
  - webgpu
  - tsl
  - meshlets
  - batchedmesh
  - vxgi
  - rendering
license: MIT
repo_url: https://github.com/mrdoob/three.js
demo_url: ""
image_url: ""
install_cmd: npm install three
author:
  github: mrdoob
  name: Ricardo Cabello (mrdoob) & Three.js Contributors
  url: https://github.com/mrdoob
agent_prompt: |
  Integrate or leverage mrdoob/three.js's modern WebGPU/WebGL rendering subsystems—GPU-culled meshlets, BatchedMesh multi-draw, TSL dual-backend shader graphs, or VXGI voxel cone tracing—in this project.
  1. Read the upstream README and MIT LICENSE at https://github.com/mrdoob/three.js first, and check which `three` version and renderer (`WebGPURenderer` vs. `WebGLRenderer`) this project currently uses.
  2. Inspect the targeted subsystem files:
     - Meshlets: `examples/jsm/utils/MeshletGeometryUtils.js` (`createMeshlets`, `LOD_TARGETS`) and `examples/jsm/pipelines/MeshletDrawingPipeline.js` (`MeshletGeometryPool`, `cullBounds`, `lodLevel`, `chunkVisible`).
     - Multi-draw: `src/objects/BatchedMesh.js` (`addGeometry`, `optimize`, `_updateDrawParameters`, `_multiDrawCount`) and `src/nodes/accessors/Batch.js`.
     - TSL codegen: `src/nodes/tsl/TSLCore.js`, `src/nodes/core/NodeBuilder.js` (`build`, `_analyzeShaderStages`), `src/renderers/webgpu/nodes/WGSLNodeBuilder.js`, and `src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js`.
     - VXGI: `examples/jsm/lighting/vxgi/VXGIVolume.js`, `VXGIConeTracer.js`, `VXGISceneCollector.js`, and `VXGINode.js`.
  3. Ask the user before upgrading `three`, adding dependencies, or overwriting existing renderer code.
  4. Preserve buffer contracts: 64-triangle padded meshlets & vec4 corner addresses, byte vs. element offsets in BatchedMesh indirect arrays, stage-ordered fragment-before-vertex TSL analysis, and anisotropic opacity mip reduction for VXGI.
  5. Verify with targeted tests: run analytic LOD/frustum culling fixtures on meshlets, check BatchedMesh opaque/transparent sort order and post-`optimize()` index rebasing, compile TSL graphs on both WebGPU and WebGL 2 with matching float readbacks, and verify VXGI 1D slab cone-trace values within `1e-6`.
verify_note: Reviewed mrdoob/three.js MeshletDrawingPipeline, BatchedMesh, TSL WGSL/GLSL NodeBuilders, and VXGI voxel cone tracing.
capabilities:
  - lighting-post-processing
  - global-illumination
  - ocean-water
  - fluid-simulation
  - procedural-terrain
  - hydraulic-erosion
  - ray-tracing
  - reflections
search_terms:
  - photorealistic lighting
  - real-time rendering
  - realistic water
  - ocean waves
  - procedural terrain
  - erosion landscape
  - global illumination
  - procedural cities
  - urban environments
  - WebGPU performance
technology:
  - Three.js
  - WebGPU
  - WebGL
  - TSL
  - WGSL
  - GLSL
threejs_integration: ready
related:
  - bevy
  - filament
  - fluid-sim
  - godot-voxel
---

> Open-source project by **[mrdoob](https://github.com/mrdoob)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

**Three.js** is the backbone of browser-native 3D game development—and its modern WebGPU architecture has quietly grown far beyond basic WebGL scene graphs. Inside the upstream repository live four high-leverage rendering subsystems that bring desktop-grade scalability straight to the browser: **GPU-culled meshlet LOD pipelines**, **heterogeneous `BatchedMesh` multi-draw batching**, **TSL (Three.js Shading Language) dual-backend WGSL/GLSL code generation**, and **real-time VXGI voxel radiance cone tracing**.

For Directed Games creators shipping zero-install WebGPU worlds—combining **Directed Lighting**, **Directed Ocean**, **Directed Desert**, and **Directed Workbench** assets—understanding both how to configure these subsystems in Three.js and how their underlying data contracts work lets engineers and coding agents push dense geometry and dynamic global illumination at steady browser frame rates.

## Technical Architecture & Key Source Files

### GPU-Culled Meshlet Drawing & LOD

Rather than issuing one draw call per mesh or switching whole objects on the CPU, Three.js's meshlet pipeline bakes fixed-size triangle clusters across LOD levels and lets GPU compute shaders handle culling and indirect draw compaction:

- **Offline/load-time cluster baking:** [`MeshletGeometryUtils.js`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/examples/jsm/utils/MeshletGeometryUtils.js#L15-L170) (`LOD_TARGETS`, `createMeshlets`, `remap`) welds identical attribute tuples per material group so UV/normal seams stay crisp, builds six progressive LOD ratios (`1.0` down to `0.015`, with error tolerances `0` to `0.30` and a `4×` topology-relaxing retry if reduction stalls above 85%), and packs 64-triangle / 192-vertex clusters padded with degenerate triangles ([`chunkArray`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/examples/jsm/utils/MeshletGeometryUtils.js#L278-L331), [`lodOffsetValues`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/examples/jsm/utils/MeshletGeometryUtils.js#L361-L414)).
- **Compute culling & vertex-pulled indirect draws:** [`MeshletDrawingPipeline.js`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/examples/jsm/pipelines/MeshletDrawingPipeline.js#L1064-L1473) (`cullBounds`, `lodLevel`, `clusterOwner`, `chunkVisible`) runs 64-lane compute workgroups (`WORKGROUP_SIZE`) that frustum-cull objects, project object-space error to screen pixels ($P = H \cot(\text{FOV}_y/2)/2$, choosing the coarsest LOD within threshold), expand cluster tasks, test per-cluster spheres and optional backface cones, and atomically append surviving cluster records into per-material indirect draw queues backed by [`MeshletGeometryPool`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/examples/jsm/pipelines/MeshletDrawingPipeline.js#L2258-L2308). Vertex shaders pull 192 vertices per surviving cluster instance with zero index buffer binding.

### Heterogeneous Multi-Draw Batching (`BatchedMesh`)

When a scene contains hundreds of *different* prop meshes sharing one PBR material, standard instancing cannot batch them together. `BatchedMesh` packs all unique geometries into one vertex/index buffer and dispatches every visible instance in a single multi-draw call:

- **Packed buffer reservations & compaction:** [`BatchedMesh.js`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/objects/BatchedMesh.js#L604-L960) (`addInstance`, `addGeometry`, `setGeometryAt`, `deleteGeometry`, `optimize`) locks the attribute layout from the first mesh, rebases each appended geometry's indices by its vertex start offset, supports in-place geometry replacement within reserved ranges, and compacts fragmented ranges in `optimize()` by adjusting packed indices by vertex displacement.
- **Per-camera culling, depth sorting & indirect ID lookup:** [`_updateDrawParameters`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/objects/BatchedMesh.js#L1628-L1687) and [`_multiDrawCount`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/objects/BatchedMesh.js#L1780-L1839) frustum-cull cached per-geometry spheres ([`getBoundingSphereAt`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/objects/BatchedMesh.js#L1061-L1104)), sort survivors front-to-back (opaque) or back-to-front (transparent), and emit a draw-ordinal-to-instance-ID map alongside byte-offset ranges. Shaders resolve persistent matrices and per-instance colors from packed RGBA32F data textures ([`_initMatricesTexture`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/objects/BatchedMesh.js#L361-L420), [`getBatchingMatrix`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/renderers/shaders/ShaderChunk/batching_pars_vertex.glsl.js#L2-L46), [`batchIndirectIndex`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/nodes/accessors/Batch.js#L138-L164), and [`renderMultiDraw`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/renderers/WebGLRenderer.js#L1330-L1350)).

### Dual-Backend Node Shader Codegen (TSL)

Writing materials twice—once in WGSL for WebGPU and once in GLSL ES 3.00 for WebGL 2 fallback—is error-prone. Three.js's node compiler compiles a single typed JavaScript graph into both dialects with synchronized host binding manifests:

- **Graph construction & stage-ordered analysis:** [`TSLCore.js`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/nodes/tsl/TSLCore.js#L315-L830) (`ShaderNodeObject`, `layoutInputs`, `setupOutput`, `increaseUsage`) builds typed expressions, weak adaptive constants, and statement stacks. [`NodeBuilder.js`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/nodes/core/NodeBuilder.js#L3956-L4012) (`build`, [`_analyzeShaderStages`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/nodes/core/NodeBuilder.js#L167-L167), [`buildFunctionNode`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/nodes/core/NodeBuilder.js#L2916-L2970)) runs setup, analyzes *fragment before vertex* so varying reads automatically drive vertex exports, and deduplicates bindings and native helper functions (marking functions that touch uniforms as builder-local).
- **WGSL & GLSL ES 3.00 emitters:** [`NodeMaterial.js`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/materials/nodes/NodeMaterial.js#L487-L935) (`setup`, `alphaTestNode`) wires standard opacity and alpha-discard semantics, while [`WGSLNodeBuilder.js`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/renderers/webgpu/nodes/WGSLNodeBuilder.js#L62-L928) (`wgslTypeLib`, `_generateTextureSample`, `generateTexture`, [`builtinClipSpace`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/renderers/webgpu/nodes/WGSLNodeBuilder.js#L2570-L2598)) and [`GLSLNodeBuilder.js`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js#L663-L1825) (`generateTexture`, `_getGLSLVertexCode`, `buildCode`) lower separate texture/sampler vs. combined-sampler bindings and clip outputs cleanly.

### Voxel Radiance Cone Tracing (VXGI)

For dynamic diffuse bounce lighting and soft volumetric AO without offline lightmap baking, Three.js's VXGI module voxelizes scene geometry into anisotropic opacity and premultiplied radiance pyramids:

- **Subcell voxelization & directional opacity mips:** [`VXGISceneCollector.js`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/examples/jsm/lighting/vxgi/VXGISceneCollector.js#L275-L524) (`longest`, `computeSolidVoxels`) subdivides large edges and collects world-space triangles, while [`VXGIVolume.js`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/examples/jsm/lighting/vxgi/VXGIVolume.js#L89-L1440) (`_allocateGrid`, `coverage`, `combine`, `_createRadianceMipKernel`, `_createBounceKernel`) rasterizes into a 2×2×2 subcell mask per voxel, derives axial coverage + occupancy, reduces opacity mips by multiplying axial transmittances $1 - (1 - p_0)(1 - p_1)$ before averaging, injects direct radiance, and optionally ping-pongs cached secondary bounces (8 cones at 60°).
- **Multi-cone hemisphere gathering:** [`VXGIConeTracer.js`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/examples/jsm/lighting/vxgi/VXGIConeTracer.js#L12-L242) (`intersectVolume`, `aoFalloff`, `radiance`, `gather`) marches widening cones along mip levels matched to cone diameter `max(h, 2*t*tan(theta/2))`, compositing front-to-back until alpha hits `0.98`, trace limit, or step cap, and [`VXGINode.js`](https://github.com/mrdoob/three.js/blob/61de141e9c36721b1a339eb497f3b9f6a9d68bdb/examples/jsm/lighting/vxgi/VXGINode.js#L118-L580) (`normalOffset`, `occlusion`, `outputStruct`) feeds indirect diffuse irradiance and visibility into TSL materials.

## Integration & Implementation Playbook

1. **Choose the right batching tier for your assets:** Use `BatchedMesh` first for heterogeneous modular props sharing one material (pre-sizing vertex, index, and instance capacities from high-water marks; 16-bit indices up to 65,535 vertices, 32-bit above). Step up to `MeshletDrawingPipeline` when high-poly hero props or dense cityscapes require GPU-driven LOD and sub-mesh cluster culling, keeping a conventional fallback path for custom/unsupported materials.
2. **Author shaders once in TSL:** Build custom materials with TSL node graphs rather than raw `onBeforeCompile` GLSL strings so scenes automatically target WebGPU (`WGSLNodeBuilder`) and fall back to WebGL 2 (`GLSLNodeBuilder`). Keep mutable uniform values outside the structural graph so parameter tweaks upload without pipeline recompilation.
3. **Preserve strict buffer & coordinate contracts:**
   - *Meshlets:* Store corner addresses in `vec4` record indices, keep `2 px` LOD error thresholds initially, and bump geometry versions whenever vertex positions change so bounds rebuild.
   - *BatchedMesh:* Remember indexed draw starts are in **bytes** (`elementStart * indexWidth`) while counts are in **elements**, and never pass sheared or mirrored transforms without updating normal scaling.
   - *VXGI:* Start at resolution `32` with `0` cached bounces and `1.5 * voxelSize` normal offset before scaling to `128` + `1` bounce; explicitly dirty lighting whenever moving occluders change shadows without altering light uniforms.
4. **Profile each pass independently:** Measure compute culling/overflow counts, `BatchedMesh` upload bytes and sort overhead, TSL compile vs. uniform update time, and VXGI voxelization/cone-step counts separately before raising quality knobs.

## Performance Budget, Trade-offs & Verification

- **Memory & GPU budgets:**
  - *Meshlets:* `32 B` bounds/cone + `768 B` padded corner addresses per 64-triangle cluster, `32 B` per welded vertex, and `64 KiB` for a 4,096-cluster queue (`6N + 6C` frustum plane tests).
  - *BatchedMesh:* $V A + I b + 20N + 16 M^2 + 4 D^2$ bytes on CPU (plus $16 D^2$ if per-instance colors are allocated), where $M$ and $D$ are square matrix/ID texture dimensions.
  - *TSL Codegen:* $O(N + E)$ memoized traversal over $N$ reachable nodes and $E$ edges (~40 KB illustrative host graph per 1,000 nodes).
  - *VXGI:* Roughly $20S + 17N$ bytes for $N$ base voxels and $S$ total mip texels (RGBA8 opacity + two RGBA16F radiance chains + direct grid + masks); 3 cones × 128 max steps can issue up to 768 3D texture lookups per pixel at worst case.
- **Common pitfalls:** Meshlet queue overflow silently drops clusters in dense views—monitor attempted vs. clamped counts (`getQueueCapacity`). Confusing byte offsets with element indices in `BatchedMesh` tears triangles immediately. Sharing a TSL helper function that references a uniform across separate materials leaks stale names unless kept builder-local. In VXGI, thin walls leak light if base opacity coverage is under-resolved; inspect base and mip opacity before narrowing cone angles.
- **Verification checks:**
  - *Meshlets:* At `1152 px` height, `90°` vertical FOV, object at `(0,0,-10)`, radius `1`, LOD errors `[0, 0.03125, 0.0625]`, and `2 px` threshold, assert level `1` wins (`P/D = 64`), an inward `x >= 0` plane keeps only cluster `(0.5, 0, -10)` (and keeps both at tangent `x = -0.25`), and vertex ID `5` pulls triangle `T + 1`, corner `2`.
  - *BatchedMesh:* With 4 instances (`A` at `z = -8`, `B` at `z = -4, -6`, culled `A` at `x = 20`), assert opaque draw map `[1, 2, 0]`, byte starts `[12, 12, 0]`, counts `[6, 6, 3]`, transparent reverse map `[0, 2, 1]`, and zero-based rebased indices for `B` after deleting `A` and running `optimize()`.
  - *TSL:* Render a fullscreen triangle with UV `(0.75, 0.25)` sampling a 2×2 nearest texture whose texel `(1, 0)` is `(0.25, 0.5, 0.75, 0.75)` with `opacity = 0.5`, `alphaTest = 0.25`: both WebGPU and WebGL 2 must output `(0.25, 0.5, 0.75, 0.375)` and discard every fragment at `alphaTest = 0.375`.
  - *VXGI:* 1D trace with $h = 1, d = (1,0,0), s = 0.5$, LOD 0, limit `2`, $D = 1$, constant opacity `0.75`, radiance `(1, 0.5, 0, 0.5)` must produce `RGB = (1.5, 0.75, 0)`, `alpha = 0.75`, `AO = 0.4` within `1e-6`; two occupied children in one X column must produce parent X opacity `0.25`.

## Source & Licensing

- **Repository:** [mrdoob/three.js](https://github.com/mrdoob/three.js)
- **License:** MIT — permissive for all commercial, indie, and open-source web games and tooling.
