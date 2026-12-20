---
title: glTF-Transform
tagline: Modular TypeScript/JavaScript glTF 2.0 SDK and CLI for losslessly optimizing, compressing, inspecting, and transforming GLB assets in Node.js and Web.
kind: tool
category: mesh-processing
platforms:
  - universal
  - threejs
  - webgpu
  - webgl
tags:
  - gltf
  - glb
  - optimization
  - compression
  - draco
  - ktx2
  - asset-pipeline
  - threejs
license: MIT
repo_url: https://github.com/donmccurdy/glTF-Transform
demo_url: https://gltf-transform.dev
image_url: https://raw.githubusercontent.com/donmccurdy/glTF-Transform/main/packages/docs/static/media/hero.jpg
install_cmd: npm install @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions
author:
  github: donmccurdy
  name: Don McCurdy
  url: https://github.com/donmccurdy
verify_note: Reviewed donmccurdy/glTF-Transform core SDK, extensions, functions, and CLI architecture.
agent_prompt: |
  You are helping a game developer build or refine a glTF/GLB asset optimization pipeline with glTF-Transform (https://github.com/donmccurdy/glTF-Transform).
  1. Read the repository README and MIT LICENSE before adding packages or writing scripts.
  2. Inspect the user's Three.js / WebGPU / WebGL loader setup (GLTFLoader, DRACOLoader, MeshoptDecoder, KTX2Loader) so the chosen compression transforms match what the runtime actually decodes.
  3. Ask before adding npm dependencies, modifying `package.json` build scripts, or overwriting source `.glb`/`.gltf` assets (prefer writing optimized outputs to a separate `dist/` or `public/optimized/` path).
  4. Compose a deterministic pipeline using `@gltf-transform/core`, `@gltf-transform/extensions`, and `@gltf-transform/functions` (e.g., `dedup`, `prune`, `weld`, `resample`, `quantize`/`meshopt` or `draco`, and `textureCompress` to WebP/KTX2).
  5. Preserve skinning joints, morph targets, named nodes used by gameplay code, and custom `extras` metadata when pruning or flattening scenes.
  6. Verify by inspecting input vs. output file sizes, draw-call/material counts (`gltf-transform inspect`), and confirming the output GLB loads cleanly in the project's renderer with zero missing extensions.
capabilities:
  - webgpu-optimization
  - glb-compression
  - mesh-processing
  - textures-materials
search_terms:
  - optimize GLB for web
  - KTX2 texture compression
  - meshopt Draco pipeline
  - reduce draw calls
technology:
  - TypeScript
  - Node.js
  - JavaScript
threejs_integration: ready
related:
  - meshoptimizer
  - ktx-software
  - draco
  - instanced-mesh
---

> Open-source project by **[donmccurdy](https://github.com/donmccurdy)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Raw `.glb` exports from Blender, Substance, CAD tools, or generative 3D models (like TRELLIS and Hunyuan3D-2) are rarely browser-ready. They often ship with uncompressed 4K PNG textures, duplicated materials, unindexed vertices, bloated animation keyframes, and fragmented draw calls that blow through web game download and VRAM budgets.

**glTF-Transform** is the standard JavaScript/TypeScript SDK and CLI for fixing this programmatically. Unlike GUI modeling suites, it gives Directed Games developers and AI coding agents deterministic, reproducible control over the glTF 2.0 scene graph—automating deduplication, pruning, texture transcoding, animation resampling, mesh simplification, and Draco or Meshopt compression in both Node.js build pipelines and browser-based asset editors.

## Key Capabilities & Technical Architecture

glTF-Transform separates its architecture into four clean npm packages so you only ship or install what your pipeline requires:

- **`@gltf-transform/core`**: Strongly typed in-memory `Document` object model (`Scene`, `Node`, `Mesh`, `Primitive`, `Material`, `Texture`, `Animation`, `Skin`) paired with `NodeIO` and `WebIO`. Automatically manages accessor byte offsets, buffer views, and index references during edits.
- **`@gltf-transform/extensions`**: First-class support for official and vendor glTF 2.0 extensions (`KHR_draco_mesh_compression`, `EXT_meshopt_compression`, `KHR_texture_basisu`, `EXT_texture_webp`, `KHR_materials_variants`, `KHR_mesh_quantization`, `EXT_mesh_gpu_instancing`, and custom extension authoring).
- **`@gltf-transform/functions`**: Composable scene-graph transforms including `dedup()`, `prune()`, `weld()`, `resample()`, `flatten()`, `join()`, `simplify()` (via Meshoptimizer), `quantize()`, `draco()`, `meshopt()`, `textureCompress()`, and `instance()`.
- **`@gltf-transform/cli`**: Zero-boilerplate command-line runner (`gltf-transform optimize`, `inspect`, `resize`, `webp`, `ktx2`, `draco`, `meshopt`, `merge`) ideal for CI jobs and Makefile/npm asset targets.

## Integration & Implementation Playbook

1. **Choose CLI vs. Scripted Pipeline**: Use `@gltf-transform/cli` for quick batch optimization (`npx @gltf-transform/cli optimize in.glb out.glb --compress meshopt --texture-compress webp`), or install `@gltf-transform/core`, `@gltf-transform/extensions`, and `@gltf-transform/functions` to encode game-specific rules (such as preserving gameplay sockets or forcing `DoubleSide` on foliage).
2. **Match Transforms to Runtime Decoders**:
   - If you apply `meshopt()` or `draco()`, register `MeshoptDecoder` or `DRACOLoader` on Three.js `GLTFLoader`.
   - If you convert textures to Basis/KTX2 (`KHR_texture_basisu`), register `KTX2Loader` and verify your WebGL/WebGPU renderer detects compressed texture formats. WebP (`EXT_texture_webp`) is a great lightweight fallback when VRAM compression isn't strictly required.
3. **Order Transforms Carefully**: A reliable production chain is `dedup()` → `prune({ keepLeaves: true })` → `weld()` → `resample()` → `textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024] })` → `meshopt({ encoder: MeshoptEncoder, level: 'medium' })`.
4. **Protect Gameplay Nodes & Metadata**: When running `prune()` or `flatten()`, pass options or custom filters so empty locator nodes (spawn points, weapon attach sockets, camera anchors) and `extras` tags aren't stripped.
5. **Run Browser-Side Asset Tools**: Pair `WebIO` with in-browser level editors or AI asset inspection workbenches to pack, strip, or re-export modified GLBs without leaving the browser.

## Performance Budget, Trade-offs & Verification

- **Bundle & Runtime Impact**: Using glTF-Transform offline adds **0 KB** to your game client; only the tiny runtime decoders you enable (`MeshoptDecoder` ~20 KB gzipped, or `DRACOLoader` WASM) ship to players.
- **Meshopt vs. Draco Trade-off**: `EXT_meshopt_compression` + `KHR_mesh_quantization` decodes significantly faster on mobile CPUs, preserves vertex cache locality, and handles skinned characters and morph targets gracefully; Draco can achieve slightly smaller raw geometry bytes for static props at higher decode latency.
- **Texture VRAM Warning**: Converting PNG to WebP shrinks download size dramatically, but WebP still decompresses to full RGBA8 in GPU memory. For VRAM-constrained mobile WebGL/WebGPU scenes, transcode to KTX2 (ETC1S for albedo/roughness, UASTC for normal maps) and downscale oversized 4K textures to 1K–2K.
- **Verification Checklist**:
  - Run `gltf-transform inspect out.glb` to verify vertex counts, draw calls (primitive count), texture resolutions, and required `extensionsUsed`.
  - Confirm skinned animations and morph targets deform identically before and after `resample()` / `quantize()` (watch for over-aggressive position quantization on tiny props or world-scale terrains).
  - Load the optimized GLB in Three.js under both WebGL and WebGPU renderers with console warnings monitored for unsupported extensions or normal-map color-space mismatches.

## Source & Licensing

- **Repository**: [https://github.com/donmccurdy/glTF-Transform](https://github.com/donmccurdy/glTF-Transform)
- **Documentation**: [https://gltf-transform.dev](https://gltf-transform.dev)
- **License**: MIT — permissive for commercial games, internal asset pipelines, and custom web editors.
