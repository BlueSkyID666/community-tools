---
title: meshoptimizer
tagline: High-performance C++ and WASM mesh optimization, simplification, LOD clustering, and glTF compression library for faster GPU rendering and smaller assets.
kind: library
category: mesh-processing
platforms:
  - universal
  - threejs
  - webgpu
  - webgl
  - cpp
tags:
  - mesh-optimization
  - simplification
  - lod
  - meshopt
  - gltfpack
  - gpu-performance
  - cpp
  - wasm
license: MIT
repo_url: https://github.com/zeux/meshoptimizer
demo_url: https://meshoptimizer.org/
image_url: ""
install_cmd: npm install meshoptimizer
author:
  github: zeux
  name: Arseny Kapoulkine (zeux)
  url: https://github.com/zeux
verify_note: Reviewed zeux/meshoptimizer C++ library, meshoptimizer.js WASM package, gltfpack CLI, and clusterlod.h.
agent_prompt: |
  You are helping a game developer integrate meshoptimizer (https://github.com/zeux/meshoptimizer) into their asset pipeline or runtime engine.
  1. Read the repository README and MIT LICENSE first to pick the right integration surface: JS/WASM (`meshoptimizer` npm package), CLI (`gltfpack`), or C/C++ source files (`src/meshoptimizer.h`, `src/*.cpp`).
  2. For Three.js / WebGL / WebGPU projects, inspect how `GLTFLoader` is configured and wire `MeshoptDecoder` (from `meshoptimizer/meshopt_decoder.module.js`) alongside `gltfpack` or `MeshoptSimplifier` for LODs.
  3. For C++ engines, check whether the user prefers CMake integration or dropping selected `src/*.cpp` files directly into their build.
  4. Ask before modifying build scripts, CMakeLists, or overwriting source meshes.
  5. Preserve the recommended GPU pipeline order: indexing -> vertex cache optimization -> optional overdraw optimization -> vertex fetch optimization -> vertex quantization -> compression/filtering.
  6. Verify by testing round-trip decode or `gltfpack` output on a sample mesh, checking triangle count, error metric, UV/normal preservation, and clean load in the target renderer.
capabilities:
  - webgpu-optimization
  - mesh-processing
  - lod-impostors
  - glb-compression
search_terms:
  - meshlet optimization
  - vertex cache LOD
  - GLB compression
  - WebGPU geometry performance
technology:
  - C++
  - WebAssembly
  - JavaScript
threejs_integration: ready
feature_compat:
  wasm-decoder: native
  lod-simplifier: native
  meshlets: native
related:
  - gltf-transform
  - instanced-mesh
  - three-mesh-bvh
  - draco
---

> Open-source project by **[zeux](https://github.com/zeux)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

GPU throughput on web and mobile hardware depends heavily on how triangle indices and vertex attributes are laid out in memory. Unoptimized meshes trigger redundant vertex shader invocations, poor cache locality, excessive pixel overdraw, and bloated download payloads—especially when ingesting dense sculpts, photogrammetry, or AI-generated 3D meshes.

**meshoptimizer** is the industry-standard open-source toolkit for solving both runtime GPU efficiency and asset delivery size. Written in dependency-free C++ with official WebAssembly bindings (`meshoptimizer` on npm), a Rust crate (`meshopt`), the `gltfpack` CLI, and `clusterlod.h` for continuous clustered LODs, it powers modern glTF compression (`EXT_meshopt_compression`) and runtime/offline mesh simplification across Three.js, WebGPU, Godot, Unity, and custom engines.

## Key Capabilities & Technical Architecture

meshoptimizer structures mesh processing into composable, well-ordered stages:

- **Vertex & Index Buffer Optimization**:
  - *Indexing (`meshopt_generateVertexRemap`)* deduplicates redundant vertices into clean indexed buffers.
  - *Vertex Cache (`meshopt_optimizeVertexCache`)* reorders triangles to minimize post-transform vertex cache misses (ACMR).
  - *Overdraw (`meshopt_optimizeOverdraw`)* reorders triangle clusters to reduce shaded pixels discarded by early-Z rejection without destroying cache locality.
  - *Vertex Fetch (`meshopt_optimizeVertexFetch`)* reorders vertex buffers sequentially to improve pre-transform memory fetch locality.
- **Mesh Simplification & Continuous LOD**: Topology-preserving quadric error simplification (`meshopt_simplify`, `meshopt_simplifyWithAttributes`, and sloppy fallback) respects seams, normals, and UVs. The companion `demo/clusterlod.h` header provides DAG-based clustered simplification for Nanite-style continuous LODs in modern WebGPU/Vulkan/DX12 renderers.
- **Meshlet Generation**: Builds tight meshlets (`meshopt_buildMeshlets`) and bounding cones (`meshopt_computeMeshletBounds`) for mesh shaders, compute-driven frustum/backface culling, and visibility-buffer pipelines.
- **Fast Vertex/Index Compression & `gltfpack`**: Encodes vertex streams and triangle indices into tiny payloads that decode at gigabytes per second in native code and tens of milliseconds in WASM. `gltfpack` wraps the full pipeline (quantization, animation optimization, mesh merging, KTX2 texture compression, and `EXT_meshopt_compression`) into a single CLI.

## Integration & Implementation Playbook

1. **Three.js / WebGPU Runtime Decoding**:
   - Install `meshoptimizer` (or use Three.js's bundled decoder) and register `MeshoptDecoder` on `GLTFLoader` after awaiting `MeshoptDecoder.ready`:
     `loader.setMeshoptDecoder(MeshoptDecoder);`
   - Compress game assets in CI with `gltfpack -i model.glb -o model.opt.glb -cc -tc` (native binary recommended over WASM CLI for speed and texture compression) or via `glTF-Transform`'s `meshopt()` transform.
2. **Automated LOD Generation**:
   - Use `MeshoptSimplifier.simplify()` in a Node asset script (or browser workbench) to produce 3–4 LOD tiers (`100%`, `50%`, `25%`, `10%` triangles) with an explicit error threshold, keeping locked boundary/seam vertices intact so tiled terrains and modular kits do not crack.
3. **WebGPU Compute Culling & Meshlets**:
   - Pre-partition static level geometry into 64-vertex / 124-triangle meshlets offline using `meshopt_buildMeshlets`, serialize per-meshlet bounding spheres and normal cones into storage buffers, and cull invisible meshlets in a WebGPU compute pass before indirect draw submission.
4. **C++ Engine Integration**:
   - Either add the repo via CMake `FetchContent` or drop `src/meshoptimizer.h` plus only the specific `src/*.cpp` files needed—every file compiles cleanly with zero external dependencies and exposes a C-compatible header.

## Performance Budget, Trade-offs & Verification

- **Decode Speed & Bundle Footprint**: `meshopt_decoder` WASM is tiny (~20 KB gzipped) and decodes significantly faster than Draco while yielding compressed streams that pair seamlessly with HTTP Brotli/Gzip.
- **Quantization Precision Trade-offs**: Aggressive 12–14-bit position quantization can cause visible stepping on large world-space meshes or thin mechanical parts. Always normalize/center geometry per mesh before quantization, or reserve higher precision (`-vp 16` in `gltfpack`) for hero assets and architectural seams.
- **Overdraw vs. Cache Order**: Run vertex cache optimization *before* overdraw optimization, and vertex fetch optimization *last*; reordering them degrades both ACMR and ATVR. Skip overdraw optimization on purely transparent meshes that require strict back-to-front sorting.
- **Verification Checklist**:
  - Run `meshopt_analyzeVertexCache`, `meshopt_analyzeOverdraw`, and `meshopt_analyzeVertexFetch` (or inspect `gltfpack` logs) to confirm improved ACMR/ATVR ratios.
  - Visually inspect silhouette edges, UV seams, and skinned joint deformation across all generated LOD levels.
  - Benchmark cold load + WASM decode time in DevTools on a throttled mobile CPU profile to confirm decode stays within frame-budget loading targets.

## Source & Licensing

- **Repository**: [https://github.com/zeux/meshoptimizer](https://github.com/zeux/meshoptimizer)
- **Website & Docs**: [https://meshoptimizer.org/](https://meshoptimizer.org/)
- **License**: MIT — permissive for commercial and indie games across C++, Rust, WebGL, and WebGPU.
