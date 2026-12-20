---
title: NVIDIA RTX Path Tracing (RTXPT)
tagline: Pure real-time DX12 and Vulkan path tracing reference architecture uniting RTXDI, SHaRC radiance caching, SER, OMM, NRD, and DLSS-RR on glTF 2.0 scenes.
kind: library
category: rendering-lighting
platforms:
  - cpp
tags:
  - path-tracing
  - ray-tracing
  - rtx-kit
  - directx12
  - vulkan
  - gltf
  - sharc
  - restir
license: ""
repo_url: https://github.com/NVIDIA-RTX/RTXPT
demo_url: ""
image_url: https://raw.githubusercontent.com/NVIDIA-RTX/RTXPT/main/Docs/r-title.png
install_cmd: git clone --recursive https://github.com/NVIDIA-RTX/RTXPT.git
author:
  github: NVIDIA-RTX
  name: NVIDIA RTX
  url: https://github.com/NVIDIA-RTX
agent_prompt: |
  Use NVIDIA RTX Path Tracing (NVIDIA-RTX/RTXPT) either as a native C++/HLSL DX12/Vulkan path tracer baseline or as an architectural reference for WebGPU/Three.js path tracing pipelines.

  Repository: https://github.com/NVIDIA-RTX/RTXPT

  1. Read the README, Docs/Design.md, and upstream NVIDIA SDK LICENSE files before copying code or integrating into a commercial project.
  2. Identify our target platform: for native C++ DX12/Vulkan engines (CMake 4.1+, Donut framework, glTF 2.0 scenes), plan how to adopt or study RTXPT's unified mega-kernel, NEE-AT light tree, SHaRC radiance cache, RTXDI 3.0, OMM, NRD, or DLSS-RR passes. For Three.js/WebGPU renderers (like three-gpu-pathtracer), extract concrete algorithmic patterns—RayCones MIP selection, hash-based Owen scrambling, Russian roulette, path-space layer decomposition, and guide-buffer layouts—rather than compiling C++ SDKs.
  3. Ask me before installing CMake 4.1+, Agility SDK, Streamline/DLSS binaries, or cloning large submodules.
  4. Verify native builds with both reference photo-mode convergence and real-time 1spp/sub-1spp timing, or validate ported WebGPU shader passes against ground-truth multi-bounce energy conservation.
verify_note: Reviewed NVIDIA-RTX/RTXPT v1.9.0 README (Donut C++/HLSL, DX12/Vulkan, SHaRC, NEE-AT 2M lights, RTXDI 3.0, OMM, NRD, DLSS-RR); upstream NVIDIA SDK license applies.
capabilities:
  - lighting-post-processing
  - global-illumination
  - ray-tracing
  - reflections
  - procedural-cities
  - living-cities
  - destruction-fracture
  - environmental-interaction
search_terms:
  - photorealistic lighting
  - real-time rendering
  - global illumination
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - path tracing
  - ray tracing
  - rtx kit
technology:
  - C++
  - HLSL
  - Vulkan
  - DirectX 12
threejs_integration: reference
related:
  - bgfx
  - falcor
  - kajiya
  - wickedengine
---

> Open-source project by **[NVIDIA-RTX](https://github.com/NVIDIA-RTX)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

**NVIDIA RTX Path Tracing (RTXPT)** is NVIDIA's flagship pure path-tracing reference implementation—distilling the research path tracer from **[Falcor](/tools/falcor/)** into an approachable, production-minded C++/HLSL codebase built on the Donut framework with native **glTF 2.0** scene loading. Rather than tacking ray-traced reflections onto a rasterized G-buffer, RTXPT evaluates all light transport inside a single unified path-tracing shader, showcasing how every piece of the NVIDIA RTX Kit fits together at real-time frame rates.

Why Directed Games developers care—even if you ship in the browser:
- **Native DX12 / Vulkan engines:** RTXPT is the cleanest end-to-end blueprint for wiring **RTXDI 3.0** (ReSTIR DI/GI), **SHaRC** (Spatially Hashed Radiance Cache), **NEE-AT** (temporally adaptive light importance sampling up to 2 million lights), **Opacity Micro-Maps (OMM)**, **Shader Execution Reordering (SER)**, **NRD**, and **DLSS-RR** in one cohesive pipeline.
- **Three.js / WebGPU & `three-gpu-pathtracer` engineers:** Because RTXPT consumes standard glTF 2.0 scenes and documents its full architecture in `Docs/Design.md`, it is a goldmine for studying WebGPU-portable path-tracing techniques—such as **RayCones** for texture MIP selection, practical **hash-based Owen scrambling** for low-discrepancy sampling, **nested dielectrics with priority**, firefly clamping, and clean diffuse/specular/transmissive path-space decomposition.

## Key Capabilities & Technical Architecture

- **Pure Unified Path Tracer (DX12 & Vulkan):** Evaluates primary, diffuse, specular, volumetric, and nested-dielectric light transport in one unified shader with optional sub-1spp sub-sampling, GPU-side TLAS instance generation, and async compute overlap between DLSS-RR and the next frame's path tracing.
- **Scalable Many-Light & Indirect Transport:** Combines **NEE-AT** (handling up to 2M lights with emissive triangle LOD clustering), **[RTXDI](/tools/rtxdi/)** (ReSTIR DI & GI), and **[SHaRC](/tools/rtxgi/)** enabled by default so multi-bounce indirect lighting resolves cleanly at interactive budgets.
- **Production Ray-Tracing Optimizations:** Integrates **Shader Execution Reordering (SER)** for coherent shading threads, **Opacity Micro-Maps (OMM)** for fast alpha-tested foliage/fences, **Stochastic Texture Filtering (RTXTF)** (optional via `RTXPT_STOCHASTIC_TEXTURE_FILTERING_ENABLE`), and **RayCones** for crisp texture LODs.
- **Dual Real-Time & Ground-Truth Reference Modes:** Supports real-time denoising via **[NRD](/tools/nrd/)** (ReLAX/ReBLUR with up to 3-layer path-space decomposition) and DLSS-RR, plus an unbiased reference photo-mode screenshot path with OptiX denoising for A/B ground-truth validation.

## Integration & Implementation Playbook

1. **Study `Docs/Design.md` First:** Map out RTXPT's pass graph (GPU TLAS update → unified path trace + guide buffer export → SHaRC update/query → NRD or DLSS-RR → post-processing) before lifting individual modules into your engine.
2. **Adopt glTF 2.0 Assets as Shared Ground Truth:** Load the exact same `.glb`/`.gltf` levels you target in your game engine or **[three-gpu-pathtracer](/tools/three-gpu-pathtracer/)** into RTXPT's reference mode to generate unbiased lighting ground truth for material and lighting look-dev.
3. **Port Hardware-Agnostic Building Blocks to WebGPU:** While SER, OMM, and DLSS-RR are native RTX features, RTXPT's hash-based Owen-scrambled sampler, RayCone differential math, nested-dielectric stack, and Russian roulette heuristics translate cleanly into WGSL/GLSL compute path tracers.
4. **Native Integration Path:** Build with CMake 4.1+ on Windows (x64 or ARM64) or Linux Vulkan, and isolate only the submodules you need (e.g., Donut + SHaRC + NRD) rather than coupling your game loop to the entire sample harness.

## Performance Budget, Trade-offs & Verification

- **Hardware & Build Footprint:** RTXPT targets modern DXR/Vulkan Ray Tracing GPUs (with SER, OMM, and DLSS-RR peaking on RTX 40/50-series) and pulls multiple large SDK submodules (Streamline, NRD, RTXDI, OMM, Agility SDK).
- **Sub-1spp & Firefly Hygiene:** Real-time sub-sampling and aggressive firefly filtering trade slight energy bias for temporal stability; always compare real-time mode against RTXPT's unbiased reference mode so dark/rough materials do not lose bounce energy.
- **Verification Checklist:**
  - Validate zero energy loss or NaN fireflies across emissive meshes, alpha-tested foliage, and nested glass/liquid materials against reference mode.
  - Benchmark per-pass GPU timings (TLAS build, path trace, SHaRC update, denoiser) and confirm async compute overlap actually reduces total frame latency on target GPUs.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVIDIA-RTX/RTXPT
- **License:** Custom NVIDIA SDK / Source Code License across RTXPT and its bundled submodules (Streamline, DLSS, NRD, RTXDI, OMM). Review the upstream `LICENSE` files carefully before commercial shipping or redistribution.
