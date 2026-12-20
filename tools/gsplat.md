---
title: gsplat
tagline: Apache-2.0 CUDA-accelerated 3D Gaussian Splatting and 3DGUT training library for PyTorch featuring MCMC densification, AccuTile, sparse rendering, and HiGS.
kind: library
category: rendering-lighting
platforms:
  - universal
tags:
  - gaussian-splatting
  - 3dgs
  - 3dgut
  - cuda
  - pytorch
  - 3d-reconstruction
  - apache-2
  - nerfstudio
license: Apache-2.0
repo_url: https://github.com/nerfstudio-project/gsplat
demo_url: https://docs.gsplat.studio/
image_url: https://repository-images.githubusercontent.com/683223775/8692bf1c-2f61-4d5a-b548-f68e71449d68
install_cmd: pip install gsplat
author:
  github: nerfstudio-project
  name: Nerfstudio
  url: https://github.com/nerfstudio-project
agent_prompt: |
  Set up gsplat (nerfstudio-project/gsplat) as our local CUDA/PyTorch 3D Gaussian Splatting (3DGS / 3DGUT) training and export pipeline for capturing real-world environments or props for this game.

  Repository: https://github.com/nerfstudio-project/gsplat
  Docs: https://docs.gsplat.studio/

  1. Inspect the repository README, Apache-2.0 LICENSE, and current PyTorch/CUDA version requirements (v1.6+ requires PyTorch 2.7+ with CUDA 12.8/13.2 support; check PyPI vs. main branch).
  2. Scope gsplat as our offline GPU training backend—configure MCMC densification (`inject_noise` + cap on total Gaussian budget so exported scenes stay lightweight for web/game runtimes), choose pinhole 3DGS or 3DGUT (for fisheye/FTheta/orthographic sensors), and optionally test sparse rasterization or experimental HiGS fp16 inference.
  3. Ask me before installing PyTorch/CUDA toolchains or compiling custom CUDA extensions.
  4. After training, export cleaned `.ply` splats, verify splat count, SH degree, and PSNR on held-out views, then route the `.ply` through SuperSplat (pruning + compression) for browser delivery in Three.js via Spark (or PlayCanvas / Brush).
verify_note: Reviewed nerfstudio-project/gsplat README (Apache-2.0; v1.5.3/v1.6.0-dev CUDA 3DGS & 3DGUT, MCMC densification, AccuTile, sparse 3DGS, multi-GPU, experimental HiGS fp16 inference).
capabilities:
  - lighting-post-processing
  - global-illumination
  - weather-precipitation
  - wind-simulation
  - gaussian-splatting
  - photorealistic-environments
  - destruction-fracture
  - environmental-interaction
search_terms:
  - photorealistic lighting
  - real-time rendering
  - realistic weather
  - dynamic weather
  - photorealistic 3D scenes
  - Gaussian splatting
  - destructible environments
  - real-time fracture
  - 3dgs
  - 3dgut
technology:
  - Python
threejs_integration: adaptation
related:
  - instant-ngp
  - spark
  - rtxns
  - 3dgrut
---

> Open-source project by **[nerfstudio-project](https://github.com/nerfstudio-project)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

While the original Inria 3D Gaussian Splatting codebase carries a non-commercial research license and high VRAM overhead, **gsplat** is the **Apache-2.0**, production-standard CUDA rasterization library for training 3D Gaussian Splatting (**3DGS**) and **3DGUT** scenes cleanly in PyTorch. Built by the Nerfstudio team (and explicitly recommended by NVIDIA's **[3DGRUT](/tools/3dgrut/)** team as the modular production Gaussian Splatting framework), gsplat trains faster, uses significantly less VRAM, and packs cutting-edge optimizations like **MCMC budgeted densification**, **AccuTile**, **sparse active-tile rendering**, **multi-GPU training**, and experimental **HiGS** FP16 inference.

Why gsplat is the cornerstone of a Directed Games browser or indie splatting pipeline:
- **Commercial-Safe Apache-2.0 Pipeline:** Train real-world scanned rooms, sculptures, cliffs, or stylized environments with zero non-commercial Inria licensing strings attached.
- **Hard Splat-Count Budgets via MCMC:** Unlike classic clone/split heuristics that unpredictably explode into 4M+ splats (crashing mobile browsers), gsplat's native CUDA **MCMC** strategy (`inject_noise` + relocation) lets you specify an exact budget (e.g., 150K–500K Gaussians) tailored directly to Three.js / WebGPU frame budgets.
- **Direct Feed Into Web Runtimes:** Pair `gsplat` (offline CUDA training) → **[SuperSplat](/tools/supersplat/)** (browser cleanup, cropping, and compressed `.sog`/`.splat` export) → **[Spark](/tools/spark/)** (Three.js rendering) or **[Brush](/tools/brush/)** (WebGPU) for an end-to-end open-source pipeline.

## Key Capabilities & Technical Architecture

- **Unified 3DGS & 3DGUT CUDA Kernels:** Supports classic pinhole 3DGS as well as **3DGUT** (Unscented Transform projection for fisheye, FTheta, orthographic, and LiDAR sensor models), delivering ~30% faster 3DGUT MCMC paths on modern GPUs alongside **AccuTile** conservative ellipse–tile intersection culling.
- **MCMC Densification & PPISP:** Native CUDA MCMC perturbation and relocation ops keep Gaussian counts strictly bounded while maximizing visual fidelity, paired with PPISP post-processing across both default and MCMC strategies.
- **Sparse & Multi-GPU Rasterization + Gaussian ID Queries:** Supports distributed multi-GPU dense 3DGS training, sparse active-tile forward/backward passes, and per-pixel **Gaussian ID / count / top-contributor** rasterization (handy for click-picking, semantic segmentation, or pruning invisible splats).
- **Split Spherical Harmonics & Experimental HiGS Inference:** Offers FP16 and arbitrary-channel spherical harmonics with fused view-direction kernels, plus an experimental **HiGS (Hierarchically Tiled Gaussian Splatting)** FP16 macro-tile inference path for ultra-low-latency rendering.

## Integration & Implementation Playbook

1. **Install Matched PyTorch & CUDA Toolchains:** Install via `pip install gsplat` for stable PyPI releases (or build from `main` for v1.6 features requiring PyTorch 2.7+ and CUDA 12.8/13.2). Use prebuilt AOT wheels where available to avoid long local NVCC compile times.
2. **Train Directly for Your Target Runtime Budget:** When targeting Three.js/WebGPU games, prefer MCMC densification capped to your browser splat budget (typically 100K–300K splats per scene or 20K–60K per prop) and consider SH degree 0 or 1 instead of degree 3—cutting download size by >60% with minimal visual loss on mostly diffuse environments.
3. **Clean & Compress Before Shipping to Browsers:** Export trained Gaussians to standard `.ply`, open them in **[SuperSplat](/tools/supersplat/)** to crop floating sky/background artifacts and quantize/compress, then load the optimized asset into Three.js with **[Spark](/tools/spark/)**.
4. **Leverage Gaussian ID Queries for Hybrid Physics & Editing:** Use gsplat's Gaussian ID/top-contributor rasterization offline to tag or segment individual props, extract bounding proxies, or align invisible collision meshes with captured environments.

## Performance Budget, Trade-offs & Verification

- **Offline Training vs. Browser Runtime:** `gsplat` is a Python + CUDA training/rendering library for NVIDIA GPUs—never ship `gsplat` directly to players' browsers. Always hand off exported splat files to dedicated WebGL/WebGPU renderers.
- **VRAM & SH Trade-offs:** Higher spherical-harmonics degrees (`sh_degree=3`) add 45 extra floats per Gaussian, dramatically bloating both training VRAM and web download sizes; benchmark `sh_degree=1` vs. `3` visually before paying that cost.
- **Verification Checklist:**
  - Evaluate held-out validation PSNR/SSIM and visually inspect grazing angles for "needle" floaters or background haze.
  - Confirm exported `.ply` coordinate handedness, camera up-axis, and final compressed file size (MB) inside SuperSplat and your target Three.js/WebGPU viewer.

## Source & Licensing

- **GitHub Repository:** https://github.com/nerfstudio-project/gsplat
- **Documentation:** https://docs.gsplat.studio/
- **License:** Apache-2.0
