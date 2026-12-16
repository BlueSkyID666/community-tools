---
title: KTX-Software (KTX2 / Basis)
tagline: Official Khronos KTX2 texture library and CLI toolchain for Basis Universal ETC1S/UASTC GPU-compressed textures with prebuilt mipmaps.
kind: tool
category: textures-materials
platforms:
  - universal
  - threejs
  - webgpu
  - webgl
  - cpp
tags:
  - ktx2
  - basis-universal
  - texture-compression
  - vram
  - gltf
  - threejs
  - webgpu
  - asset-pipeline
license: ""
repo_url: https://github.com/KhronosGroup/KTX-Software
demo_url: https://www.khronos.org/ktx/
image_url: ""
install_cmd: git clone --recursive https://github.com/KhronosGroup/KTX-Software.git && cmake -B build KTX-Software && cmake --build build --config Release
author:
  github: KhronosGroup
  name: The Khronos Group
  url: https://github.com/KhronosGroup
verify_note: Reviewed KhronosGroup/KTX-Software ktx CLI (ktx create/validate/info), libktx, Basis Universal ETC1S/UASTC modes, and Three.js KTX2Loader wiring.
agent_prompt: |
  You are helping a game developer set up Khronos KTX-Software (https://github.com/KhronosGroup/KTX-Software) to compress PNG/JPEG/EXR game textures into KTX2 (Basis Universal ETC1S/UASTC) for Three.js, WebGL2, WebGPU, or native engines.
  1. Read the repository README and LICENSE.md (Apache-2.0 core plus third-party notices for Basis Universal, Zstandard, etc.) first. Check whether the developer already has the `ktx` CLI installed (`ktx --version`) or prefers prebuilt GitHub Releases binaries / `gltf-transform` integration.
  2. Ask the user which texture maps they are encoding so you pick the right color space and codec: ETC1S (smallest download size, great for albedo/emissive) vs. UASTC + Zstd (higher fidelity, required for tangent-space normal maps, ORM/roughness-metalness, and crisp UI).
  3. Ask before batch-converting source art directories, modifying asset build scripts, or copying `basis_transcoder.js`/`basis_transcoder.wasm` into `public/`.
  4. Encode linear data maps (normal, roughness, metalness, AO) with linear transfer (`--assign-tf linear`, and `--normal-mode` for normals) and sRGB color maps (albedo/emissive) with sRGB (`--assign-tf srgb`), always generating full mipmap chains (`--generate-mipmap`).
  5. Wire Three.js `KTX2Loader` with self-hosted Basis transcoder files (`setTranscoderPath('/basis/')`) and call `ktx2Loader.detectSupport(renderer)` once before loading KTX2 or GLB (`KHR_texture_basisu`) assets.
  6. Verify by running `ktx validate` / `ktx info` on generated `.ktx2` files, confirming GPU-compressed formats (BC7/ASTC/ETC2) are bound at runtime (not RGBA8 fallback), and checking both download size and VRAM reduction.
capabilities:
  - webgpu-optimization
  - textures-materials
  - gpu-textures
search_terms:
  - KTX2 Basis Universal textures
  - VRAM compression WebGPU
  - fast web texture loading
technology:
  - C++
  - WebAssembly
  - CLI
threejs_integration: ready
related:
  - gltf-transform
  - meshoptimizer
  - three-js
---

> Open-source project by **[KhronosGroup](https://github.com/KhronosGroup)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

PNG and JPEG only shrink file size over the network—the instant a browser decodes a 2048×2048 PNG, it expands into **16 MB of uncompressed RGBA8 VRAM** (over 21 MB with mipmaps) and stalls the main thread while generating mipmaps on upload. A single richly textured 3D scene can silently blow past mobile Safari's WebGL/WebGPU memory ceiling and crash the tab.

**KTX-Software** is the official Khronos Group reference library (`libktx`) and CLI suite (`ktx`, plus legacy `toktx`) for the **KTX2** GPU texture container with **Basis Universal** supercompression. You encode each texture once offline into a universal KTX2 file; at runtime, your engine transcodes it in milliseconds directly into your player's native hardware block-compressed format (**BC7** on desktop, **ASTC** on Apple/modern mobile, **ETC2** on Android/WebGL2)—slashing both download size and GPU VRAM consumption by **4× to 8×** with zero main-thread mipmap generation stalls.

## Key Capabilities & Technical Architecture

- **Two Complementary Basis Universal Codecs**:
  - **ETC1S + BasisLZ**: Ultra-compact file sizes (often smaller than JPEG) with fast transcoding—ideal for diffuse/albedo maps, skyboxes, and large environment prop atlases.
  - **UASTC + Zstandard Supercompression**: Near-BC7/ASTC visual fidelity at 8 bits per pixel in VRAM—essential for tangent-space normal maps, packed ORM (Occlusion/Roughness/Metallic) maps, HDR lightmaps, and sharp UI elements where ETC1S block artifacts would show.
- **Modern Unified `ktx` CLI Toolchain**: `ktx create` encodes PNG/EXR inputs into KTX2 with precomputed high-quality mipmaps, cubemap faces, 2D texture arrays, and explicit color transfer metadata (`srgb` vs. `linear`); `ktx info` and `ktx validate` audit container headers and glTF `KHR_texture_basisu` compliance in CI.
- **Hardware-Native VRAM Compression**: Textures stay block-compressed inside GPU memory (BC7, ASTC 4×4, ETC2, PVRTC) and are sampled directly by GPU texture units—cutting texture memory bandwidth and boosting mobile fragment shader performance simultaneously.
- **First-Class glTF & Web Engine Ecosystem**: Directly powers the glTF 2.0 `KHR_texture_basisu` extension via `gltf-transform etc1s` / `gltf-transform uastc`, Three.js `KTX2Loader`, Babylon.js `KhronosTextureContainer2`, PlayCanvas, PixiJS, and native C++/Rust (`libktx`) engines.

## Integration & Implementation Playbook

1. **Install the `ktx` CLI**: Download prebuilt Windows/macOS/Linux installers from [KhronosGroup/KTX-Software Releases](https://github.com/KhronosGroup/KTX-Software/releases) (or `brew install ktx` on macOS, or build from source via CMake).
2. **Encode Albedo (ETC1S, sRGB) vs. Normal/ORM (UASTC + Zstd, Linear)**:
   ```bash
   # Albedo / Base Color (sRGB, ETC1S for smallest download)
   ktx create --format R8G8B8A8_SRGB --encode basis-lz --clevel 2 --qlevel 192 \
     --generate-mipmap --assign-tf srgb \
     albedo.png albedo.ktx2

   # Normal map (Linear, UASTC + Zstd + RDO for sharp tangent normals)
   ktx create --format R8G8B8A8_UNORM --encode uastc --uastc-quality 2 \
     --uastc-rdo --zstd 18 --generate-mipmap --assign-tf linear --normal-mode \
     normal.png normal.ktx2

   # Validate KTX2 container compliance
   ktx validate albedo.ktx2 && ktx validate normal.ktx2
   ```
3. **Wire `KTX2Loader` in Three.js (Standalone & GLB Assets)**:
   ```ts
   import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
   import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

   const ktx2Loader = new KTX2Loader()
     .setTranscoderPath('/basis/') // Copy from node_modules/three/examples/jsm/libs/basis/
     .detectSupport(renderer);

   const gltfLoader = new GLTFLoader();
   gltfLoader.setKTX2Loader(ktx2Loader);
   ```
4. **Automate in Your Asset Build Pipeline**: Keep lossless PNG/EXR source files in your art source tree and run `ktx create` (or `@gltf-transform/cli` `etc1s`/`uastc` commands, which invoke `ktx` under the hood) during asset compilation so artists never hand-tune compression flags.
5. **Respect Dimension Rules**: Ensure input texture widths and heights are multiples of 4 (ideally powers of two for full mipmap chains on WebGL2/WebGPU).

## Performance Budget, Trade-offs & Verification

- **ETC1S vs. UASTC Selection**: Never blindly run ETC1S on normal maps or packed metalness/roughness maps—color-endpoint correlation in ETC1S corrupts independent channel data and introduces blotchy specular shading. Always use UASTC (with `--zstd 18` and `--uastc-rdo`) for normal and ORM textures, reserving ETC1S for base color/emissive maps.
- **Transcoder WASM Footprint & Worker Threads**: Self-host `basis_transcoder.js` and `basis_transcoder.wasm` (~200 KB gzipped) with immutable caching headers; `KTX2Loader` runs transcoding on a Web Worker pool (`setWorkerLimit(4)`) so decoding never blocks the main frame loop.
- **Encoding Speed**: Higher `--uastc-quality` (3–4) and `--clevel` values take noticeably longer during offline builds. Cache encoded `.ktx2` outputs by content hash in CI.
- **Verification Checklist**:
  - Run `ktx info <file>.ktx2` and confirm `Supercompression scheme`, `VK_FORMAT`, mip level count, and `Transfer function` (`KTX_DF_TRANSFER_SRGB` vs. `LINEAR`) match the map type.
  - Inspect loaded textures in WebGPU Inspector or Spector.js to confirm compressed internal formats (`bc7-rgba-unorm`, `astc-4x4-unorm`, `etc2-rgb8unorm`) are active on target GPUs rather than software RGBA8 fallback.
  - Compare total VRAM and texture upload frame spikes against original PNG/WebP assets on a mid-range mobile device.

## Source & Licensing

- **Repository**: [https://github.com/KhronosGroup/KTX-Software](https://github.com/KhronosGroup/KTX-Software)
- **Live Examples & Docs**: [https://www.khronos.org/ktx/](https://www.khronos.org/ktx/)
- **License**: Upstream `KTX-Software` is primarily **Apache-2.0**, with bundled third-party components (such as Basis Universal, Zstandard, and libpng/lodepng) governed by their respective permissive open-source licenses documented in `LICENSE.md` and `LICENSES/` in the upstream repository. Review `LICENSE.md` when redistributing `libktx` or transcoder binaries in commercial titles.
