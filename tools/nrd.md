---
title: NVIDIA Real-Time Denoisers (NRD)
tagline: API-agnostic spatio-temporal denoising library (ReBLUR, ReLAX, SIGMA) resolving 1spp ray-traced lighting and shadows across D3D12, Vulkan, and D3D11.
kind: library
category: rendering-lighting
platforms:
  - cpp
  - unreal
tags:
  - denoiser
  - ray-tracing
  - path-tracing
  - spatio-temporal
  - hlsl
  - rtx-kit
  - directx12
  - vulkan
license: ""
repo_url: https://github.com/NVIDIA-RTX/NRD
demo_url: ""
image_url: https://raw.githubusercontent.com/NVIDIA-RTX/NRD/master/Images/Title.jpg
install_cmd: git clone --recursive https://github.com/NVIDIA-RTX/NRD.git
author:
  github: NVIDIA-RTX
  name: NVIDIA RTX
  url: https://github.com/NVIDIA-RTX
agent_prompt: |
  Evaluate NVIDIA Real-Time Denoisers (NVIDIA-RTX/NRD v4.18+) for denoising 1spp ray-traced diffuse, specular, occlusion, or shadow signals in a native D3D12/Vulkan/D3D11 engine—or as a shader reference for WebGPU SVGF/A-trous temporal denoisers.

  Repository: https://github.com/NVIDIA-RTX/NRD

  1. Inspect the repository README, Integration/NRDIntegration.h, Shaders/Include/NRD.hlsli, and the upstream NVIDIA SDK LICENSE before commercial use.
  2. Match our noisy signal to the right NRD denoiser:
     - **REBLUR** (recurrent blur) for general diffuse/specular radiance, SH/SG directional modes, and ambient/specular occlusion.
     - **RELAX** (A-trous) specifically for RTXDI / ReSTIR signals (with optional SH mode).
     - **SIGMA** for fast per-light shadow and translucent shadow denoising (~0.40–0.45 ms @ 1440p on RTX 4080).
  3. For native integration, choose between the NRI-based `NRDIntegration.h` wrapper (`NRD_NRI=ON`) or binding NRD's API natively to our engine's render graph. For WebGPU/Three.js, study NRD's guide-buffer packing (`NRD.hlsli`), hit-distance reconstruction, and disocclusion math to harden a custom WGSL denoiser.
  4. Ask me before compiling SDK binaries or changing G-buffer formats, and verify guide-buffer encodings (normal, roughness, viewZ, motion vectors) using NRD's built-in validation views before tuning filter radii.
verify_note: Reviewed NVIDIA-RTX/NRD v4.18.1 README (REBLUR, RELAX, SIGMA, SH/SG modes, D3D12/Vulkan/D3D11 + NRI integration); upstream NVIDIA SDK license applies.
capabilities:
  - lighting-post-processing
  - global-illumination
  - ray-tracing
  - reflections
search_terms:
  - photorealistic lighting
  - real-time rendering
  - global illumination
  - cinematic lighting
  - post-processing
  - denoiser
  - ray tracing
  - path tracing
  - spatio temporal
  - hlsl
technology:
  - C++
  - Unreal Engine
  - HLSL
  - Vulkan
  - DirectX 12
threejs_integration: reference
related:
  - 3dgrut
  - falcor
  - jolteon
  - kajiya
---

> Open-source project by **[NVIDIA-RTX](https://github.com/NVIDIA-RTX)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Real-time ray tracing and path tracing typically operate at **0.5 to 1 sample per pixel (spp)**—producing raw output buried in Monte Carlo noise. **NVIDIA Real-Time Denoisers (NRD)** is a battle-tested, non-AI, API-agnostic spatio-temporal denoising library shipped in 40+ AAA/indie titles and ProVis renderers (Autodesk Aurora, Enscape, Lumion). Unlike vendor-locked neural upscalers, NRD runs purely on standard compute shaders across **D3D12, Vulkan, and D3D11** on any modern GPU, and its Spherical Harmonics / Spherical Gaussian (`SH`) mode delivers directional fidelity rivaling AI ray reconstruction without Tensor Cores.

For Directed Games teams:
- **Native C++ / Unreal / custom engine developers:** Drop in NRD via its `NRDIntegration.h` (NRI) layer or native engine bindings to cleanly denoise diffuse GI, glossy reflections, ambient/directional occlusion, and soft shadows.
- **WebGPU / Three.js graphics engineers:** While NRD ships as HLSL + C++ host code, its open shader headers (`NRD.hlsli`) and design choices—hit-distance-aware specular reprojection, `AREA_3X3` hit-distance reconstruction for probabilistic lobe selection, anti-firefly clamping, and normal/roughness/viewZ edge-stopping guides—are the gold standard to study when building a custom WGSL SVGF or A-trous denoiser for **[three-gpu-pathtracer](/tools/three-gpu-pathtracer/)** or WebGPU ray tracers.

## Key Capabilities & Technical Architecture

- **Three Specialized Denoisers:**
  - **REBLUR:** Recurrent blur spatio-temporal denoiser for diffuse/specular radiance (including `SH`/SG directional variants), diffuse/specular occlusion, and directional ambient occlusion.
  - **RELAX:** History-clamped A-trous wavelet denoiser tuned specifically for **[RTXDI](/tools/rtxdi/)** (ReSTIR) signals with optional `SH` mode.
  - **SIGMA:** Ultra-fast per-light shadow denoiser supporting directional (sun/moon), local (point/spot), and translucent/colored shadows.
- **Guide-Buffer Driven Stability:** Consumes standard per-pixel G-buffer guides—normal, roughness, linear `viewZ`, and 2D/3D motion vectors—plus per-ray hit distances to separate parallax-accurate specular reflections from diffuse surface motion.
- **Two Clean Engine Integration Paths:** Compile with `NRD_NRI=ON` to drop in NVIDIA's `NRDIntegration.h` layer over native D3D12/Vulkan/D3D11 handles (`ResourceSnapshot`, `NewFrame`, `SetCommonSettings`, `SetDenoiserSettings`, `Denoise`), or implement NRD's lightweight descriptor/dispatch API directly in your engine's render graph.
- **Transparency & Glass Companion Pattern:** While NRD targets opaque surfaces, the companion `NRD-Sample` demonstrates a "denoising-free" glass path combining **[SHaRC](/tools/rtxgi/)**, reprojection of the denoised opaque buffer, and dithering resolved by TAA/upscaling.

## Integration & Implementation Playbook

1. **Pack Exact Guide Buffers Using `NRD.hlsli`:** Most NRD visual bugs stem from mismatched G-buffer conventions (wrong motion-vector sign, unnormalized normals, or depth precision issues). Use NRD's official packing helpers (`NormalEncoding::R10_G10_B10_A2_UNORM`, linear `viewZ`, and YCoCg/packed radiance helpers) from `NRD.hlsli`.
2. **Match Denoiser to Signal:** Use **REBLUR** for general path-traced GI/reflections, **RELAX** when feeding ReSTIR DI/GI from RTXDI, and **SIGMA** for standalone ray-traced sun/point shadows where full radiance denoising is overkill.
3. **Split Diffuse & Specular + Track Hit Distance:** Never mix noisy diffuse and sharp specular radiance into one buffer before denoising. Feed accurate ray hit distances (or enable `HitDistanceReconstructionMode::AREA_3X3` when doing stochastic single-lobe tracing) so reflections reproject at their virtual reflected depth instead of smearing across flat mirrors.
4. **WebGPU Porting Takeaways:** When implementing a lean browser denoiser in WGSL, borrow NRD's key invariants: demodulate albedo *before* denoising and remodulate *after*, clamp temporal variance in YCoCg space to suppress ghosting, and scale spatial filter radius by roughness and normalized hit distance.

## Performance Budget, Trade-offs & Verification

- **Reference GPU Timings (RTX 4080 @ native 1440p, upstream benchmarks):**
  - `REBLUR_DIFFUSE_SPECULAR`: **2.55 ms** (3.40 ms in `SH` mode; +0–2% for `enableAntifirefly`).
  - `RELAX_DIFFUSE_SPECULAR`: **3.25 ms** (4.80 ms in `SH` mode; +7–10% for `enableAntifirefly`).
  - `SIGMA_SHADOW`: **0.40 ms** (`SIGMA_SHADOW_TRANSLUCENCY`: **0.45 ms**).
- **Non-Opaque Limitation:** NRD does not natively denoise participating media/volumetrics or multi-layer refractive glass; separate those into dedicated passes or use the SHaRC + dithered TAA approach.
- **Verification Checklist:**
  - Validate motion vectors, normals, and `viewZ` with NRD's built-in diagnostic validation mode before tweaking any filter parameters.
  - Inspect rotating glossy spheres, sliding doors, and thin foliage under camera motion to verify crisp contact shadows and zero reflection smearing.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVIDIA-RTX/NRD
- **Companion Sample:** https://github.com/NVIDIA-RTX/NRD-Sample
- **License:** Custom NVIDIA SDK / Source Code License (not a standard SPDX license). Review the upstream `LICENSE` file in `NVIDIA-RTX/NRD` carefully before commercial shipping or redistribution.
