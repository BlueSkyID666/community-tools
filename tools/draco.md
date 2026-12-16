---
title: Google Draco
tagline: High-ratio C++ and WebAssembly 3D mesh and point-cloud compression library powering glTF KHR_draco_mesh_compression for lean browser asset delivery.
kind: tool
category: mesh-processing
platforms:
  - universal
  - threejs
  - webgpu
  - webgl
  - cpp
tags:
  - draco
  - mesh-compression
  - gltf
  - glb
  - threejs
  - wasm
  - geometry
  - asset-pipeline
license: Apache-2.0
repo_url: https://github.com/google/draco
demo_url: https://google.github.io/draco/
image_url: ""
install_cmd: npm install draco3dgltf
author:
  github: google
  name: Google
  url: https://github.com/google
verify_note: Reviewed google/draco Edgebreaker compression architecture, draco_encoder/draco_transcoder CLI, draco3dgltf WASM decoder, and Three.js DRACOLoader setup.
agent_prompt: |
  You are helping a game developer integrate Google Draco (https://github.com/google/draco) mesh compression into a glTF/GLB asset pipeline and browser game (Three.js, Babylon.js, PlayCanvas, or custom WebGL/WebGPU engine).
  1. Read the repository README and Apache-2.0 LICENSE first. Check whether the project already uses `@gltf-transform/cli` or `draco3dgltf` for offline GLB compression and whether Three.js `DRACOLoader` decoder files are self-hosted or fetched from a CDN.
  2. Ask the user about their mesh workload: static high-poly props/environment meshes (ideal for Draco) vs. heavily animated morph-target/skinned characters or tight decode-latency mobile scenes (where `EXT_meshopt_compression` may complement or outperform Draco).
  3. Ask before batch-compressing GLB assets, changing quantization bit depths (`-qp`, `-qt`, `-qn`), or adding `draco_decoder.wasm` files to `public/draco/`.
  4. Configure Three.js `DRACOLoader` with self-hosted WASM decoders (`setDecoderPath('/draco/gltf/')`), reuse a single `DRACOLoader` instance across `GLTFLoader` calls, and call `dracoLoader.dispose()` when tearing down asset loaders to terminate idle Web Workers.
  5. Tune quantization bits carefully (typically 12–14 bits for positions, 10–12 for UVs, 8–10 for normals) so seam cracks or UV swimming never appear on tiled environment meshes.
  6. Verify by checking compressed vs. raw GLB transfer sizes, inspecting UV/seam visual integrity up close, and profiling Web Worker decode latency during level load.
capabilities:
  - mesh-processing
  - webgpu-optimization
  - volumetric-clouds
  - cloud-shadows
  - weather-precipitation
  - wind-simulation
  - procedural-terrain
  - hydraulic-erosion
search_terms:
  - mesh repair
  - LOD decimation
  - realistic weather
  - moving cloud cover
  - dynamic weather
  - procedural terrain
  - erosion landscape
  - procedural cities
  - urban environments
  - WebGPU performance
technology:
  - Three.js
  - WebGPU
  - WebGL
  - C++
  - WebAssembly
threejs_integration: ready
related:
  - tiled
  - trellis-2
  - supersplat
  - ecctrl
---

> Open-source project by **[google](https://github.com/google)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Uncompressed triangle meshes dominate browser game download budgets: a 150,000-triangle sculpted statue, vehicle, or terrain chunk stored as raw 32-bit float positions, normals, and UVs in a GLB easily exceeds 8–12 MB before gzip—turning instant browser entry into a sluggish progress bar.

**Google Draco** is the industry-standard C++ and WebAssembly geometry compression codec behind the glTF 2.0 `KHR_draco_mesh_compression` extension. By combining Edgebreaker topological connectivity encoding with predictive attribute quantization, Draco routinely compresses static 3D meshes and point clouds by **80% to 95%**—shrinking multi-megabyte GLB geometry payloads down to a few hundred kilobytes while decoding off the main thread in browser Web Workers.

## Key Capabilities & Technical Architecture

- **Edgebreaker Topology & Predictive Attribute Coding**: Encodes triangle mesh connectivity via Edgebreaker traversal and predicts vertex positions, normals, tangents, UVs, and vertex colors from neighboring decoded triangles (parallelogram prediction), dramatically reducing entropy before arithmetic coding.
- **Per-Attribute Quantization Controls**: Independently configure quantization precision for positions (`-qp`, default 11–14 bits), texture coordinates (`-qt`, 10–12 bits), normals (`-qn`, 8–10 bits), colors (`-qc`), and generic attributes (`-qg`)—trading imperceptible precision for dramatic payload savings.
- **C++ CLI & glTF Pipeline Integration**: Ships `draco_encoder`, `draco_decoder`, and `draco_transcoder` (direct glTF/GLB compression with Draco) plus `draco3d` / `draco3dgltf` npm WASM packages used directly by `glTF-Transform`, Blender's glTF exporter, and automated CI asset pipelines.
- **WebAssembly & Worker-Pool Browser Decoding**: Prebuilt WASM decoders (`draco_wasm_wrapper.js` + `draco_decoder.wasm`) run inside Web Workers via Three.js `DRACOLoader`, Babylon.js `DracoCompression`, and PlayCanvas—keeping decoding off the 60 fps render thread.
- **Point Cloud & Sequential Compression Modes**: Supports both indexed triangle meshes (Edgebreaker) and unordered/ordered point clouds (`kd-tree` spatial coding), useful for LiDAR scans and stylized point-based environments.

## Integration & Implementation Playbook

1. **Compress GLB Assets Offline (via `draco_transcoder` or `glTF-Transform`)**:
   ```bash
   # Using glTF-Transform CLI (powered by draco3dgltf)
   npx @gltf-transform/cli draco input.glb output-draco.glb \
     --method edgebreaker \
     --quantize-position 14 \
     --quantize-normal 10 \
     --quantize-texcoord 12

   # Or standalone C++ CLI for .obj/.ply -> .drc
   draco_encoder -i model.obj -o model.drc -cl 7 -qp 14 -qt 12 -qn 10
   ```
2. **Self-Host & Wire `DRACOLoader` in Three.js**:
   ```ts
   import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
   import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';

   // Copy decoder files from node_modules/three/examples/jsm/libs/draco/gltf/ to public/draco/gltf/
   const dracoLoader = new DRACOLoader();
   dracoLoader.setDecoderPath('/draco/gltf/');
   dracoLoader.setWorkerLimit(4);
   dracoLoader.preload();

   const gltfLoader = new GLTFLoader();
   gltfLoader.setDRACOLoader(dracoLoader);

   const gltf = await gltfLoader.loadAsync('/models/output-draco.glb');
   ```
3. **Use the Smaller `gltf/` Decoder Variant for glTF Games**: Three.js bundles both a full Draco decoder and a stripped `draco/gltf/` variant tailored strictly for `KHR_draco_mesh_compression`—always serve `/draco/gltf/` for glTF scenes to save ~100 KB of WASM download.
4. **Reuse One `DRACOLoader` Instance**: Creating a new `DRACOLoader` per model spawns redundant Web Worker pools and re-instantiates WASM modules. Share a single singleton loader across your asset manager and call `dracoLoader.dispose()` only on full teardown.
5. **Pair Draco with `KTX2Loader` for Complete GLB Compression**: Draco compresses geometry only, not textures—combining Draco (or Meshopt) geometry compression with KTX2 Basis Universal textures typically reduces full production GLBs by 85–95% end-to-end.

## Performance Budget, Trade-offs & Verification

- **Draco vs. `EXT_meshopt_compression` Trade-Off**: Draco delivers the **smallest raw file sizes** for dense static meshes, making it unbeatable on bandwidth-constrained downloads. However, Draco decompression runs noticeably slower on CPU/WASM than `meshoptimizer`, does not compress animation keyframes or morph-target deltas as cleanly, and reorders vertex indices (destroying post-transform vertex cache order unless re-indexed or paired with careful export settings). For morph-heavy characters, skinned meshes, or rapid streaming LODs, benchmark `EXT_meshopt_compression` (gzipped/Brotli) alongside Draco.
- **Quantization Seam Artifacts**: Aggressive position quantization (`-qp 10` or lower) on modular level tiles or mirrored character halves can introduce hairline gaps between adjacent meshes. Use `-qp 14` (or keep modular snap boundaries at high precision) and inspect seams up close.
- **Zero VRAM Savings**: Like PNG/JPEG for textures, Draco decompresses into full GPU vertex buffers in VRAM once decoded—combine it with mesh simplification (`meshoptimizer`) or quantized GPU vertex attributes when GPU memory is tight.
- **Verification Checklist**:
  - Verify `draco_decoder.wasm` is served locally from your domain with `application/wasm` MIME type and long-lived immutable cache headers (no external CDN dependency).
  - Inspect close-up tiled seams, thin props, and UV borders after quantization to ensure zero visible stair-stepping or normal-map banding.
  - Profile total load-to-first-render time (network download + WASM decode time) on throttled 4G / mobile CPU to verify Draco's download savings outweigh decode latency for your asset sizes.

## Source & Licensing

- **Repository**: [https://github.com/google/draco](https://github.com/google/draco)
- **Live Examples & Docs**: [https://google.github.io/draco/](https://google.github.io/draco/)
- **License**: Apache-2.0 — permissive for commercial, studio, and indie games.
