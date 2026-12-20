---
title: NVIDIA RTX Neural Texture Compression (RTXNTC)
tagline: Neural material texture compression SDK encoding up to 16 correlated PBR channels into compact latent grids with inline shader or BCn load-time decoding.
kind: library
category: textures-materials
platforms:
  - cpp
  - universal
tags:
  - neural-textures
  - texture-compression
  - pbr-materials
  - rtx-kit
  - directx12
  - vulkan
  - vram-optimization
  - cpp
license: ""
repo_url: https://github.com/NVIDIA-RTX/RTXNTC
demo_url: ""
image_url: https://raw.githubusercontent.com/NVIDIA-RTX/RTXNTC/main/docs/images/metal-plates.png
install_cmd: git clone --recursive https://github.com/NVIDIA-RTX/RTXNTC.git
author:
  github: NVIDIA-RTX
  name: NVIDIA RTX
  url: https://github.com/NVIDIA-RTX
agent_prompt: |
  Evaluate NVIDIA RTX Neural Texture Compression (NVIDIA-RTX/RTXNTC) for compressing multi-channel PBR material sets or studying neural latent-grid texture decoding.

  Repository: https://github.com/NVIDIA-RTX/RTXNTC

  1. Inspect the repository README, docs/SettingsAndQuality.md, and the upstream NVIDIA SDK LICENSE before adopting any code or compression tools for commercial distribution.
  2. Assess which decoding mode fits our runtime: direct inline shader decoding (paired with Stochastic Texture Filtering / RTXTF), Inference on Load (decompressing to BCn block formats on map load for broader GPU support), or Inference on Feedback (sparse tiled BCn decompression via Sampler Feedback).
  3. For browser/Three.js WebGPU targets, note that RTXNTC is a native C++/DX12/Vulkan SDK—recommend KTX2/Basis Universal (via glTF-Transform) for production shipping, or prototype a small WGSL latent-decoder experiment only if targeting custom WebGPU demos.
  4. Ask me before installing CMake/CUDA/SDK toolchains or compressing large asset packs, and verify compressed materials with PSNR/visual diffs plus exact bits-per-texel VRAM comparisons against BC7/BC5 baselines.
verify_note: Reviewed NVIDIA-RTX/RTXNTC v0.10.1 BETA README (up to 16 PBR channels, latent shapes, inline/load/feedback decode modes); upstream NVIDIA SDK license applies.
capabilities:
  - textures-materials
  - pbr-materials
search_terms:
  - PBR textures
  - procedural materials
  - neural textures
  - texture compression
  - pbr materials
  - rtx kit
  - directx12
  - vulkan
  - vram optimization
  - cpp
technology:
  - C++
  - Vulkan
  - DirectX 12
threejs_integration: reference
related:
  - fastnoiselite
  - material-maker
  - mv-adapter
  - neuralappearance
---

> Open-source project by **[NVIDIA-RTX](https://github.com/NVIDIA-RTX)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

High-resolution PBR materials rapidly blow through VRAM and download budgets: a standard albedo (RGB), normal (XY), roughness, metalness, and ambient occlusion bundle uses 64 bits/texel raw and still ~24 bits/texel across three BC7/BC5 textures. **NVIDIA RTX Neural Texture Compression (RTXNTC)** compresses up to **16 correlated PBR channels together** into a compact multi-resolution latent feature grid plus tiny per-material neural decoder weights—achieving dramatically lower bits-per-texel footprints than traditional block compression while preserving cross-channel sharpness.

For Directed Games developers, RTXNTC maps cleanly onto two workflows:
- **Native DX12 / Vulkan engines:** Drop VRAM and disk footprints by 4× or more across entire material libraries, choosing between real-time shader decoding on RTX GPUs or transcoding to hardware BCn textures on load/feedback for wider hardware reach.
- **WebGPU / Three.js & browser games:** While RTXNTC itself is a native C++ SDK (and browser pipelines should still default to KTX2/UASTC/ETC1S via **[glTF-Transform](/tools/gltf-transform/)** for universal compatibility), RTXNTC's **Latent Shape** architecture—pairing low- and high-resolution feature grids with a tiny per-texel MLP—is directly study-worthy for experimental WebGPU compute decompression or procedural material compression research.

## Key Capabilities & Technical Architecture

- **Joint Multi-Channel PBR Compression:** Compresses up to 16 correlated channels (typical 9–10 channel PBR bundles: albedo, normal, roughness, metalness, AO, opacity) into a single NTC texture set so shared edges across maps are encoded once instead of redundantly.
- **Adjustable Latent Shapes & Adaptive Compression:** Operates as an adjustable-quality, constant-bitrate scheme controlled by *Latent Shape* (high/low-res latent channel counts, bit-depths, and scale factor). Pre-analysis (`Adaptive Compression`) automatically selects the minimal latent shape needed to hit a target quality threshold.
- **Three Runtime Decoding Modes:**
  - *Direct Shader Inference:* Samples latents and executes the tiny MLP directly inside base-pass pixel shaders or ray-tracing hit shaders. Because the MLP outputs one unfiltered texel per evaluation, pair it with **Stochastic Texture Filtering (STF / RTXTF)** to avoid running 4× trilinear/anisotropic decoder evaluations per pixel.
  - *Inference on Load:* Decompresses NTC sets into hardware block-compressed formats (BCn) when loading a level—cutting disk/download size while keeping runtime shading compatible with lower-end GPUs.
  - *Inference on Feedback:* Uses GPU Sampler Feedback to decode only visible mip tiles on demand into a sparse tiled BCn cache.

## Integration & Implementation Playbook

1. **Audit Material Channel Correlation:** Group channels that share geometric/surface detail (albedo + normal + ORM + height/opacity) into a single NTC material bundle; uncorrelated masks compress less efficiently if lumped in arbitrarily.
2. **Choose Your Deployment Mode:**
   - Targeting modern RTX ray-traced or deferred renderers? Wire inline NTC shader decoding alongside Stochastic Texture Filtering (RTXTF) and TAA/DLSS to resolve stochastic samples cleanly.
   - Targeting broader desktop GPUs or strict pixel-shader ALU budgets? Use **Inference on Load** or **Inference on Feedback** so the GPU still enjoys hardware bilinear/anisotropic BCn filtering at runtime.
3. **Establish Offline Compression Presets:** Use RTXNTC's adaptive pre-analysis in your asset build pipeline so hero materials receive higher-bitrate latent shapes while background props compress aggressively.
4. **Browser / Three.js Alternative & Porting Notes:** Keep KTX2 (Basis Universal) as your production WebGL/WebGPU format, and treat RTXNTC's dual-grid latent + MLP decoder as an educational reference if building a WebGPU compute-shader transcode-on-load prototype.

## Performance Budget, Trade-offs & Verification

- **Filtering & ALU Cost:** Inline neural decoding executes per-pixel MLP math and yields point-sampled texels; naive 4-tap bilinear filtering multiplies shader inference cost by 4× unless paired with Stochastic Texture Filtering (STF) or transcoded to BCn tiles.
- **Beta Stability & Compression Time:** NTC encoding is an optimization/training step—significantly slower offline than BC7 compression—so cache compressed material bundles in CI/asset servers rather than re-encoding per local build.
- **Verification Checklist:**
  - Compare total compressed MB and bits/texel against a BC7 (albedo) + BC5 (normal) + BC7 (ORM) baseline across all mip levels.
  - Inspect grazing-angle specular highlights and normal-map micro-detail under motion to verify no shimmer or neural ringing artifacts.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVIDIA-RTX/RTXNTC
- **Research Paper:** https://research.nvidia.com/labs/rtr/neural_texture_compression/
- **License:** Custom NVIDIA SDK / Source Code License (not a standard SPDX license). Review the upstream `LICENSE` file in `NVIDIA-RTX/RTXNTC` carefully before commercial use or redistribution.
