---
title: NVIDIA RTX Direct Illumination (RTXDI)
tagline: C++ and HLSL SDK implementing ReSTIR DI, ReSTIR GI, and ReSTIR PT spatiotemporal reservoir resampling for millions of dynamic lights in real time.
kind: library
category: rendering-lighting
platforms:
  - cpp
  - unreal
  - unity
tags:
  - restir
  - direct-illumination
  - path-tracing
  - ray-tracing
  - hlsl
  - rtx-kit
  - global-illumination
  - lighting
license: ""
repo_url: https://github.com/NVIDIA-RTX/RTXDI
demo_url: ""
image_url: https://raw.githubusercontent.com/NVIDIA-RTX/RTXDI/main/Doc/Images/ReSTIRPT_temporal_spatial_reuse.png
install_cmd: git clone --recursive https://github.com/NVIDIA-RTX/RTXDI.git
author:
  github: NVIDIA-RTX
  name: NVIDIA RTX
  url: https://github.com/NVIDIA-RTX
agent_prompt: |
  Evaluate NVIDIA RTX Direct Illumination (NVIDIA-RTX/RTXDI v3.2+) for integrating ReSTIR DI, ReSTIR GI, or ReSTIR PT into a native DX12/Vulkan/Unreal/Unity renderer—or studying reservoir resampling algorithms for WebGPU compute shaders.

  Repository: https://github.com/NVIDIA-RTX/RTXDI

  1. Read the repository README, Doc/RestirGI.md, Doc/RestirPT.md, and upstream NVIDIA SDK LICENSE files first—verify licensing terms before commercial use.
  2. Determine which resampling tier matches our renderer: ReSTIR DI (many dynamic analytic/emissive lights), ReSTIR GI (indirect diffuse bounce resampling), or ReSTIR PT (generalized multi-bounce path resampling introduced in v3.0).
  3. For native C++/HLSL engines, inspect `Libraries/Rtxdi` (host setup utilities + DI/GI/PT shader includes) and start from `Samples/MinimalSample` before adding denoisers like NRD ReLAX. For browser/WebGPU projects, extract the lightweight reservoir struct, Weighted Reservoir Sampling (WRS), and temporal/spatial reuse passes into WGSL compute shaders rather than compiling C++/Donut samples.
  4. Ask me before cloning large asset/NRD/DLSS submodules or modifying existing render passes, and verify energy conservation and unbiasedness (check MIS weights and boiling-filter / temporal history clamping) against a reference multi-sample render.
verify_note: Reviewed NVIDIA-RTX/RTXDI v3.2.0 README (ReSTIR DI, GI, and v3.0+ ReSTIR PT; integrable RTXDI-Library + MinimalSample/FullSample); upstream NVIDIA SDK license applies.
capabilities:
  - global-illumination
  - restir
  - many-lights
  - lighting-post-processing
search_terms:
  - ReSTIR direct illumination
  - thousands of dynamic lights
  - photorealistic city lighting
  - ray traced shadows
technology:
  - C++
  - HLSL
  - DirectX 12
  - Vulkan
threejs_integration: reference
feature_compat:
  restir-di: requires-port
related:
  - rtxgi
  - directed-lighting
  - threejs-skills
  - three-gpu-pathtracer
---

> Open-source project by **[NVIDIA-RTX](https://github.com/NVIDIA-RTX)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Shadowed dynamic lighting from thousands of emissive signs, torches, explosions, or neon cityscapes is normally impossible in real time without pre-baked lightmaps or harsh light-count caps. **NVIDIA RTX Direct Illumination (RTXDI)** solves this with production-hardened **ReSTIR (Reservoir-based Spatiotemporal Importance Resampling)**—starting with **ReSTIR DI** for millions of dynamic direct lights, expanding in v2.0 to **ReSTIR GI** for indirect diffuse bounces, and adding **ReSTIR PT** in v3.0+ for generalized multi-bounce path resampling.

For Directed Games studios and graphics programmers:
- **Native C++ / Unreal / Unity engines:** Embed the standalone `Libraries/Rtxdi` host + HLSL headers directly into your DX12 or Vulkan lighting pipeline to get shadowed area and emissive mesh lighting at ~1 visibility ray per pixel, ready to pair with **[NRD](/tools/nrd/)** (ReLAX) or DLSS-RR.
- **Three.js / WebGPU & WGSL developers:** ReSTIR DI's core algorithm—**Weighted Reservoir Sampling (WRS)**, initial candidate generation, temporal reprojection via motion vectors, and 1–2 spatial neighbor reuse passes—requires **zero Tensor Cores** and maps remarkably well to WebGPU compute shaders (paired with screen-space ray marching or BVH ray queries like **[three-mesh-bvh](/tools/three-mesh-bvh/)**). Studying `Samples/MinimalSample` and `Include/Rtxdi/DI/` is one of the fastest ways to write a bug-free, properly MIS-weighted WebGPU ReSTIR prototype.

## Key Capabilities & Technical Architecture

- **Complete ReSTIR Algorithm Suite (`DI`, `GI`, `PT`):**
  - *ReSTIR DI:* Samples thousands to millions of analytic lights, emissive triangles, and environment maps using pre-sampled light tiles and spatiotemporal reservoir reuse.
  - *ReSTIR GI:* Resamples indirect diffuse radiance samples across frames and neighboring pixels to accelerate 1-bounce global illumination.
  - *ReSTIR PT (v3.0+):* Applies Generalized Resampled Importance Sampling (GRIS) with Jacobian shift mappings across full multi-bounce light paths.
- **Clean Integrable Runtime (`Libraries/Rtxdi`):** Separates the core runtime library (`Include/Rtxdi/DI`, `GI`, `PT` shader headers and `Source` host parameter helpers) from the Donut-based sample apps so engines can integrate RTXDI without pulling in demo framework bloat.
- **Two Reference Samples:** `MinimalSample` demonstrates a stripped-down, denoiser-free ReSTIR DI integration ideal for learning the bare essentials, while `FullSample` shows production DI + GI + PT wired into Donut, NRD, and DLSS.

## Integration & Implementation Playbook

1. **Start with `MinimalSample` to Map Engine Interfaces:** RTXDI expects your shader layer to implement lightweight bridge callbacks (evaluating surface BRDF/PDF, reading G-buffer normals/depth/motion vectors, and tracing visibility rays) while RTXDI handles reservoir math, light tile building, and MIS weights.
2. **Prepare Clean G-Buffer & Motion Vectors:** Temporal reservoir reuse is only as stable as your motion vectors and disocclusion tests; ensure animated meshes, camera jitter, and roughness/normal similarity thresholds are rock solid before enabling spatial reuse.
3. **Pair with the Right Denoiser:** Raw ReSTIR DI output has characteristic low-frequency spatiotemporal correlation; NVIDIA specifically engineered **[NRD](/tools/nrd/) ReLAX** (A-trous denoiser) for RTXDI signals, whereas naive Gaussian blurs smear shadows and cause boiling.
4. **WebGPU / TSL Architectural Port:** For browser experiments, implement a compact 32-byte `Reservoir` struct in a WebGPU storage buffer (selected light index, weight sum `w_sum`, sample count `M`, final weight `W`), cap temporal history `M` (e.g., 20× initial candidates) to prevent stale ghosting, and add a visibility validation ray before temporal reuse.

## Performance Budget, Trade-offs & Verification

- **Memory Bandwidth vs. Ray Budget:** ReSTIR trades dozens of brute-force shadow rays for structured reservoir buffer reads/writes and 1–2 final visibility rays per pixel; keep reservoir structs tightly packed and aligned to 16/32 bytes to avoid VRAM bandwidth bottlenecks at 4K.
- **Bias & Ghosting Controls:** Biased spatial reuse (skipping pairwise visibility tests between neighbors) is faster but can darken crevices near thin geometry; unbiased MIS eliminates darkening at the cost of extra neighbor shadow rays. Tune temporal `M` clamping carefully for rapidly flashing lights.
- **Verification Checklist:**
  - Render a cornell-style or multi-emissive test scene and compare ReSTIR DI/GI/PT converged output against a brute-force reference integrator to verify zero brightness shift (MIS correctness).
  - Stress-test rapid camera strafing, animated doors, and toggling emissive lights to check for temporal ghosting or firefly boiling.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVIDIA-RTX/RTXDI
- **Core Runtime Submodule:** https://github.com/NVIDIA-RTX/RTXDI-Library
- **Developer Page:** https://developer.nvidia.com/rtxdi
- **License:** Custom NVIDIA SDK / Source Code License (not a standard SPDX license). Review the upstream `LICENSE` files in `NVIDIA-RTX/RTXDI` and `RTXDI-Library` before commercial shipping.
