---
title: NVIDIA RTX Character Rendering (RTXCR)
tagline: Hair and skin rendering SDK featuring Linear-Swept Spheres (LSS), Chiang/far-field hair BSDFs, and Burley + single-scattering subsurface skin shading.
kind: library
category: hair-groom
platforms:
  - cpp
  - unreal
tags:
  - hair-rendering
  - subsurface-scattering
  - character-rendering
  - linear-swept-spheres
  - ray-tracing
  - rtx-kit
  - bsdf
  - skin-shading
license: ""
repo_url: https://github.com/NVIDIA-RTX/RTXCR
demo_url: ""
image_url: https://media.githubusercontent.com/media/NVIDIA-RTX/RTXCR/main/docs/figures/Claire_Demo.png
install_cmd: git clone --recursive https://github.com/NVIDIA-RTX/RTXCR.git
author:
  github: NVIDIA-RTX
  name: NVIDIA RTX
  url: https://github.com/NVIDIA-RTX
agent_prompt: |
  Evaluate NVIDIA RTX Character Rendering (NVIDIA-RTX/RTXCR) for native path-traced hair/skin rendering or as an analytical BSDF/BSSRDF reference for WebGPU/Three.js character shaders.

  Repository: https://github.com/NVIDIA-RTX/RTXCR

  1. Inspect the README, docs/ (Hair Guide, SSS Guide, User Guide), and upstream NVIDIA SDK LICENSE files before adopting code or assets commercially.
  2. Assess target platform capabilities:
     - Native DX12/Vulkan/Unreal path tracers can integrate `libraries/rtxcr/` directly—using hardware Linear-Swept Sphere (LSS) intersection on Blackwell 4th-gen RT Cores or the Disjoint Orthogonal Triangle Strips (DOTS) fallback on RTX 20/30/40, Radeon RX 7000+, and Intel Arc GPUs.
     - Browser/Three.js WebGPU projects cannot run hardware LSS ray tracing natively; instead, study RTXCR's near-field Chiang hair BSDF, Omniverse far-field analytical hair model, and Burley Diffusion + single-scattering skin profile for TSL/WGSL character shading (paired with WebGPU strand renderers like Frostbitten Hair).
  3. Ask me before cloning large Git LFS asset submodules (`RTXCR-Assets`) or installing Vulkan SDK 1.4.313+ / CMake 3.30+.
  4. Verify builds (using `-disableStreamline` on AMD/Intel GPUs) and test silhouette grazing highlights, backlit ears/noses (forward transmission), and animated hair morph-target BVH update latency.
verify_note: Reviewed NVIDIA-RTX/RTXCR README (LSS hardware hair curves + DOTS fallback, Chiang & far-field hair BSDF, Burley + single-scattering skin SSS, morph-target hair animation); upstream NVIDIA SDK license applies.
capabilities:
  - character-realism
  - skin-shading
  - hair-groom
  - subsurface-scattering
search_terms:
  - photorealistic skin
  - subsurface scattering
  - realistic eyes
  - AAA character rendering
technology:
  - C++
  - HLSL
  - DirectX 12
  - Vulkan
threejs_integration: reference
feature_compat:
  subsurface-scattering: requires-port
  hair-shading: requires-port
related:
  - frostbitten-hair-webgpu
  - mesh-2-hair
  - humanoit
  - rtxgi
---

> Open-source project by **[NVIDIA-RTX](https://github.com/NVIDIA-RTX)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Digital humans break immersion fastest in two places: **hair strands** that either explode triangle/BVH budgets or look like plastic cards, and **skin** that turns waxy under backlighting because diffusion-only subsurface scattering misses thin-feature transmission (ears, nostrils, fingertips). **NVIDIA RTX Character Rendering (RTXCR)** packages production-grade solutions for both into a dedicated DX12/Vulkan SDK and reference path tracer.

For Directed Games teams across native and web stacks:
- **Native C++ / Unreal engines:** Adopt RTXCR's **Linear-Swept Spheres (LSS)** hair geometry primitive (accelerated in hardware on Blackwell 4th-gen RT Cores, with a **Disjoint Orthogonal Triangle Strips (DOTS)** fallback for older RTX, AMD RX 7000+, and Intel Arc GPUs), alongside morph-target hair animation and physically grounded hair/skin shaders denoised via **[NRD](/tools/nrd/)** or DLSS-RR.
- **Three.js / WebGPU character artists & shader devs:** While LSS hardware ray intersection is native-only, RTXCR's **shader math**—the near-field **Chiang hair BSDF**, the Omniverse **far-field analytical hair approximation**, and the **Burley Diffusion Profile extended with a single-scattering transmission term**—is directly transferable to WebGPU/TSL character pipelines (complementing browser strand renderers like **[Frostbitten Hair WebGPU](/tools/frostbitten-hair-webgpu/)**).

## Key Capabilities & Technical Architecture

- **Linear-Swept Sphere (LSS) Hair Geometry + DOTS Fallback:** Represents hair strands as compact swept-sphere capsules rather than dense triangle ribbons—slashing VRAM usage and BVH refit times while enabling speed-of-light tracing on Blackwell hardware LSS intersectors and efficient **DOTS** (Disjoint Orthogonal Triangle Strips) tracing on non-Blackwell RT GPUs.
- **Dual Near-Field & Far-Field Hair Shading:** Implements both the classic **Chiang [2015] BSDF** for close-up hero cinematography and a novel **Omniverse far-field analytical hair BSDF** that stays noise-free and fast at mid/far distances, paired with an optimized **morph-target animation system** for real-time hair motion.
- **Diffusion + Single-Scattering Skin BSSRDF:** Extends the state-of-the-art **Burley Diffusion Profile** (backward subsurface scattering across thick tissue) with an explicit **single-scattering term** so thin geometry like ears and eyelids transmit warm backlit light accurately without fake artist hacks.
- **End-to-End Path Tracer Reference (`samples/pathtracer/`):** Demonstrates BCSDF/BSSRDF evaluation, importance sampling, and denoising integration (DLSS-RR and NRD) across NVIDIA, AMD, and Intel ray-tracing GPUs.

## Integration & Implementation Playbook

1. **Clone with LFS & Submodules:** RTXCR pulls sample scenes from `RTXCR-Assets` via Git submodules and Git LFS (`git clone --recursive`). Build with CMake 3.30+, Vulkan SDK 1.4.313.2+, and Windows SDK ≥ 10.0.22621.0; on AMD or Intel GPUs pass `-disableStreamline` to `build.bat` / `generateSolution.bat`.
2. **Choose Hair Representation by GPU Tier:** Wire LSS curves directly when targeting Blackwell RT hardware, and automatically fall back to DOTS strips on RTX 20/30/40, Radeon RX 7000+, and Intel Arc rather than bloated cylindrical hair meshes.
3. **Separate Hair & Skin Guide Channels for Denoising:** Hair strands and subsurface skin have radically different normal/albedo frequency profiles; inspect `samples/pathtracer/` to see how RTXCR feeds stable guide normals and diffuse/specular splits to NRD or DLSS-RR without smearing individual strands.
4. **Porting Analytical Models to WebGPU / Three.js:** Lift the far-field analytical hair lobe and the Burley-plus-single-scattering thickness transmission term into WGSL/TSL fragment shaders—using a baked pre-integrated thickness map for single-scattering transmission in rasterized WebGPU games.

## Performance Budget, Trade-offs & Verification

- **Cross-Vendor Hardware Requirements:** Requires ray-tracing GPUs (RTX 20+, Radeon RX 7000+, or Intel Arc) and driver ≥ 580.88 for the native sample; hardware LSS acceleration is specific to Blackwell (RTX 50-series) 4th-gen RT Cores.
- **Animation & BVH Update Cost:** Strand-level hair morph targets drastically reduce memory vs. per-frame vertex caches, but still require per-frame BLAS refits; cap active high-density LSS/DOTS grooms to hero characters and transition background crowds to hair cards.
- **Verification Checklist:**
  - Inspect backlit ears, nose bridge, and cheeks to confirm single-scattering forward transmission blends smoothly with Burley diffusion without dark seams.
  - Validate hair glint stability and silhouette anti-aliasing under camera orbit and morph-target wind animation on both LSS and DOTS paths.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVIDIA-RTX/RTXCR
- **Assets Submodule:** https://github.com/NVIDIA-RTX/RTXCR-Assets
- **License:** Custom NVIDIA SDK / Source Code License (not a standard SPDX license). Review the upstream `LICENSE` files in `NVIDIA-RTX/RTXCR` and `RTXCR-Assets` carefully before commercial shipping.
